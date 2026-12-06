"""Student Privacy Redactor for scanned pages.

For teachers. Personal project. Not affiliated with or endorsed by any school.
Copyright 2026 Andrew Irvine. Licensed under the Creative Commons
Attribution-NonCommercial-ShareAlike 4.0 International License (CC BY-NC-SA 4.0).

Covers student names on scanned or handwritten work (PDF files or photos) with
solid black boxes, and saves clean copies. Everything runs on this computer.
This program contains no code that uses the internet.

What it does, in order:
  1. Reads each page with the Tesseract text reader (words and where they sit).
  2. Finds the printed "Name" line. A page with that line starts a new student,
     so a stack of many students' work scanned into one PDF is split up.
  3. Always covers the name line on each student's first page.
  4. Compares every word it read with the class list, allowing for misread
     letters, and covers anything that looks like a listed name.
  5. Saves each student's pages as a new PDF made of pictures of the pages, so
     the covered names cannot be uncovered. The student's label (for example
     "Student 07") is written in the box where the name was.
  6. Writes a check list of everything it was unsure about.

Reading handwriting is not reliable. That is why step 3 never depends on it,
and why the check list matters. Always look through the results.

Big batches (a whole year group, hundreds of pages) are fine: pages are read a
few at a time so memory stays low, the progress bar counts pages, and Stop
ends the job cleanly.

Run with no arguments to open the window, or from a command line:
  python scan_redactor.py INPUT_FOLDER --class-list class.csv [--output FOLDER]
"""
from __future__ import annotations

import argparse
import csv
import io
import os
import queue
import re
import shutil
import statistics
import sys
import threading
import time
import unicodedata
from collections import Counter, deque
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

import pypdfium2 as pdfium
import pytesseract
from PIL import Image, ImageDraw, ImageFont, ImageOps
from rapidfuzz import fuzz

# Several pages are read at once, so each reader is told to use one processor core.
# Without this the readers fight over the cores and everything slows to a crawl.
os.environ.setdefault("OMP_THREAD_LIMIT", "1")

APP_NAME = "Student Privacy Redactor for scanned pages"
README_LINE = "For teachers. Personal project. Not affiliated with or endorsed by any school."

READ_WIDTH = 2200        # pixels across a page when reading it (about 260 dots per inch on letter paper)
SAVE_WIDTH = 1275        # pixels across a page in the saved PDF (150 dots per inch on letter paper)
TOP_OF_PAGE = 0.22       # the printed "Name" line is looked for in this top share of the page
FALLBACK_STRIP = 0.10    # with no "Name" line found, cover this top share of a student's first page

# How alike a read word and a listed name must be (0 to 100).
PAIR_SURE, PAIR_MAYBE = 86, 72        # two neighbouring words against "first last" or "last first"
ONE_SURE, ONE_MAYBE = 90, 80          # one word against one part of a name (5 letters or more)
OWNER_MIN, OWNER_GAP = 68, 8          # choosing whose paper it is from the name line
PRINTED_SHARE = 0.25                  # a word on this share of papers is printed text, not a name

NAME_LABELS = {"name", "names", "nane", "narne", "nama", "student", "studentname"}

# Everyday words. A read word that is one of these only counts when it matches a listed name exactly.
EVERYDAY = set("""
about above after again against all also always and another any are around because been before being below
between both but came can cannot come could did does done down during each early even every few find first
for found from gave give goes going gone good great had has have her here him his how however into its just
keep kind know known large last later least left less like little long look made make many may might more most
much must near need never next not now often once one only other our out over part place put rather right said
same saw say see seen shall she should show since small some soon still such take than that the their them then
there these they thing think this those though three through time too took toward two under until upon use used
very want was water way well went were what when where which while who why will with within without work would
write year yes yet you your
mass volume data table graph lab test trial result results answer question page date period class unit
""".split())


def plain(text: str) -> str:
    """Lower-case letters only, with accents removed, for comparing words."""
    text = unicodedata.normalize("NFKD", text)
    return re.sub(r"[^a-z]", "", "".join(c for c in text if not unicodedata.combining(c)).lower())


# ---------------------------------------------------------------- class list
@dataclass
class Student:
    label: str
    first: str
    last: str
    nickname: str = ""

    @property
    def firsts(self) -> set[str]:
        return {p for p in (plain(self.first), plain(self.nickname)) if p}

    @property
    def lasts(self) -> set[str]:
        parts = {plain(self.last)}
        parts |= {plain(p) for p in re.split(r"[-\s]+", self.last) if len(plain(p)) >= 3}
        return {p for p in parts if p}

    @property
    def full(self) -> str:
        return f"{self.first} {self.last}".strip()


COLUMN_NAMES = {
    "label": {"id", "studentid", "code", "label", "number", "studentnumber"},
    "first": {"first", "firstname", "given", "givenname"},
    "last": {"last", "lastname", "surname", "family", "familyname"},
    "name": {"name", "student", "fullname", "studentname"},
    "nickname": {"nickname", "alias", "preferred", "preferredname", "goesby"},
}


def split_full_name(text: str) -> tuple[str, str]:
    text = text.strip()
    if "," in text:                                   # "Last, First"
        last, first = (p.strip() for p in text.split(",", 1))
        return first, last
    words = text.split()
    if len(words) <= 1:
        return text, ""
    return " ".join(words[:-1]), words[-1]


def load_class_list(path: Path) -> list[Student]:
    """Reads a class list. Accepts a plain list of names (one per line), or a
    spreadsheet saved as CSV with columns such as first, last, id, nickname."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = [[c.strip() for c in row] for row in csv.reader(f)]
    rows = [r for r in rows if any(r)]
    if not rows:
        raise ValueError("The class list is empty.")
    header = [plain(c) for c in rows[0]]
    columns: dict[str, int] = {}
    for kind, names in COLUMN_NAMES.items():
        for i, h in enumerate(header):
            if h in names and kind not in columns:
                columns[kind] = i
    has_header = ("first" in columns and "last" in columns) or "name" in columns
    students: list[Student] = []
    for row in rows[1:] if has_header else rows:
        cell = lambda kind: row[columns[kind]] if kind in columns and columns[kind] < len(row) else ""
        if has_header:
            first, last = (cell("first"), cell("last")) if "first" in columns and "last" in columns \
                else split_full_name(cell("name"))
            label, nickname = cell("label"), cell("nickname")
        elif len(row) == 1:
            first, last = split_full_name(row[0])
            label = nickname = ""
        else:                                         # "Last, First" split into two cells by the comma
            last, first = row[0], row[1]
            label, nickname = "", (row[2] if len(row) > 2 else "")
        if not (first or last):
            continue
        students.append(Student(label, first, last, nickname))
    if not students:
        raise ValueError("No names were found in the class list.")
    width = max(2, len(str(len(students))))
    for n, s in enumerate(students, 1):
        if not s.label:
            s.label = f"Student {n:0{width}d}"
    return students


# ---------------------------------------------------------------- the text reader
def find_tesseract() -> str:
    here = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    places = [
        here / "Tesseract-OCR" / "tesseract.exe",
        Path(sys.executable).resolve().parent / "Tesseract-OCR" / "tesseract.exe",
        Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe"),
        Path(r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"),
    ]
    for p in places:
        if p.exists():
            return str(p)
    found = shutil.which("tesseract")
    if found:
        return found
    raise RuntimeError("The Tesseract text reader was not found. If you are running the Python file "
                       "yourself, install Tesseract first (see the README).")


@dataclass
class Word:
    text: str
    x0: float
    y0: float
    x1: float
    y1: float            # all four are shares of the page, 0 to 1, from the top-left corner
    line: str

    @property
    def box(self) -> tuple[float, float, float, float]:
        return (self.x0, self.y0, self.x1, self.y1)


def read_words(img: Image.Image) -> list[Word]:
    words: list[Word] = []
    W, H = img.size
    for mode in (3, 11):                  # 3 reads normal page layout; 11 hunts for scattered writing
        d = pytesseract.image_to_data(img, config=f"--psm {mode}", output_type=pytesseract.Output.DICT)
        for k, text in enumerate(d["text"]):
            if text.strip():
                x, y, w, h = d["left"][k], d["top"][k], d["width"][k], d["height"][k]
                words.append(Word(text.strip(), x / W, y / H, (x + w) / W, (y + h) / H,
                                  f"{mode}-{d['block_num'][k]}-{d['par_num'][k]}-{d['line_num'][k]}"))
    return words


def read_line(img: Image.Image, box: tuple[float, float, float, float]) -> list[str]:
    """Reads one small region several ways, for the handwritten name line."""
    W, H = img.size
    crop = img.crop((int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H)))
    if crop.width < 20 or crop.height < 10:
        return []
    crop = ImageOps.autocontrast(crop)
    return [pytesseract.image_to_string(crop, config=f"--psm {mode}") for mode in (6, 7, 11)]


# ---------------------------------------------------------------- opening files
PDF_TYPES, PHOTO_TYPES = {".pdf"}, {".jpg", ".jpeg", ".png"}


def open_pages(path: Path):
    """Yields (picture for reading, page width and height in points) for every page."""
    if path.suffix.lower() in PHOTO_TYPES:
        img = ImageOps.exif_transpose(Image.open(path)).convert("L")
        scale = READ_WIDTH / img.width
        if scale < 1:
            img = img.resize((READ_WIDTH, round(img.height * scale)))
        w_pt = 612.0 if img.width <= img.height else 792.0
        yield img, (w_pt, w_pt * img.height / img.width)
        return
    doc = pdfium.PdfDocument(str(path))
    try:
        for i in range(len(doc)):
            page = doc[i]
            w_pt, h_pt = page.get_size()
            img = page.render(scale=READ_WIDTH / w_pt, grayscale=True).to_pil().convert("L")
            page.close()
            yield img, (w_pt, h_pt)
    finally:
        doc.close()


def count_pages(path: Path) -> int:
    """How many pages a file has, without reading them. Used for the progress bar."""
    if path.suffix.lower() in PHOTO_TYPES:
        return 1
    try:
        doc = pdfium.PdfDocument(str(path))
        try:
            return len(doc)
        finally:
            doc.close()
    except Exception:
        return 1                                          # it will be reported when it is opened


# ---------------------------------------------------------------- one page, one paper, one find
@dataclass
class PageInfo:
    words: list[Word]
    label_box: tuple | None           # where the printed "Name" label sits, if it was found
    size_pt: tuple[float, float]
    picture: bytes                    # the page as a PNG, kept small, for the saved copy
    name_texts: list[str] = field(default_factory=list)
    name_box: tuple | None = None


@dataclass
class Find:
    page: int                         # page number inside the paper, from 0
    box: tuple
    text: str
    student: Student | None
    score: float
    sure: bool
    kind: str


@dataclass
class Paper:
    source: str                       # short tag such as "File 03", never the real file name
    first_page: int                   # page number in the source file, from 1
    pages: list[PageInfo]
    owner: Student | None = None
    owner_score: float = 0.0
    finds: list[Find] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    saved_as: str = ""


def name_region(label_box: tuple) -> tuple[float, float, float, float]:
    """The area to cover around a printed "Name" label: the label, the line to
    its right, and room above it for tall handwriting."""
    x0, y0, x1, y1 = label_box
    height = max(y1 - y0, 0.012)
    return (max(0.0, x0 - 0.01), max(0.0, y0 - 2.6 * height), min(1.0, x0 + 0.50), min(1.0, y1 + 1.2 * height))


def study_page(img: Image.Image, size_pt: tuple[float, float]) -> PageInfo:
    words = read_words(img)
    label = next((w for w in sorted(words, key=lambda w: (w.y0, w.x0))
                  if plain(w.text) in NAME_LABELS and w.y1 < TOP_OF_PAGE), None)
    small = img.resize((SAVE_WIDTH, round(img.height * SAVE_WIDTH / img.width))) if img.width > SAVE_WIDTH else img
    buf = io.BytesIO()
    small.save(buf, "PNG")
    info = PageInfo(words, label.box if label else None, size_pt, buf.getvalue())
    if label:
        info.name_box = name_region(label.box)
        info.name_texts = read_line(img, info.name_box)
        x0, y0, x1, y1 = label.box
        info.name_texts += read_line(img, (x1, max(0, y0 - 0.03), min(1, x0 + 0.5), min(1, y1 + 0.012)))
    return info


def split_into_papers(tag: str, pages: list[PageInfo], split: bool) -> list[Paper]:
    starts = [0]
    if split:
        starts += [i for i in range(1, len(pages)) if pages[i].label_box]
    papers = []
    for n, s in enumerate(starts):
        end = starts[n + 1] if n + 1 < len(starts) else len(pages)
        papers.append(Paper(tag, s + 1, pages[s:end]))
    return papers


# ---------------------------------------------------------------- matching names
def best(word: str, parts: set[str]) -> float:
    return max((fuzz.ratio(word, p) for p in parts), default=0.0)


def find_names(page_no: int, words: list[Word], students: list[Student], printed: set[str]) -> list[Find]:
    finds: list[Find] = []
    used: set[int] = set()
    w = [plain(x.text) for x in words]
    join = lambda i, j: (min(words[i].x0, words[j].x0), min(words[i].y0, words[j].y0),
                         max(words[i].x1, words[j].x1), max(words[i].y1, words[j].y1))
    neighbours = lambda i: i + 1 < len(words) and words[i].line == words[i + 1].line

    for i in range(len(words) - 1):                       # two words side by side
        a, b = w[i], w[i + 1]
        if not neighbours(i) or len(a) < 2 or len(b) < 2 or (a in printed and b in printed):
            continue
        top, who = 0.0, None
        for s in students:
            for x, y in ((a, b), (b, a)):
                sf, sl = best(x, s.firsts), best(y, s.lasts)
                if min(sf, sl) >= 60 and (sf + sl) / 2 > top:
                    top, who = (sf + sl) / 2, s
        if who and top >= PAIR_MAYBE:
            finds.append(Find(page_no, join(i, i + 1), f"{words[i].text} {words[i + 1].text}", who, top,
                              top >= PAIR_SURE, "two words"))
            used |= {i, i + 1}

    for i, a in enumerate(w):                             # single words
        if i in used or len(a) < 2 or a in printed:
            continue
        raw = words[i].text
        looks_like_name = raw[:1].isupper()
        everyday = a in EVERYDAY
        top, who, sure = 0.0, None, False
        for s in students:
            for part in s.firsts | s.lasts:
                score = fuzz.ratio(a, part)
                if len(part) <= 4 or everyday:            # short names and everyday words: exact only
                    ok, certain = score == 100 and (looks_like_name or len(part) > 3), False
                else:
                    ok, certain = score >= ONE_MAYBE, score >= ONE_SURE
                if ok and score > top:
                    top, who, sure = score, s, certain
        if who:
            finds.append(Find(page_no, words[i].box, raw, who, top, sure, "one word"))
    return finds


def overlap(a: tuple, b: tuple) -> float:
    """How much two boxes overlap, as a share of the smaller one (0 to 1)."""
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    if w <= 0 or h <= 0:
        return 0.0
    return (w * h) / max(1e-9, min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1])))


def choose_owner(paper: Paper, students: list[Student]) -> None:
    texts = list(paper.pages[0].name_texts)
    scores: list[tuple[float, Student]] = []
    for s in students:
        top = 0.0
        for text in texts:
            tokens = [plain(t) for t in re.split(r"[^A-Za-z'’-]+", text) if len(plain(t)) >= 2]
            if not tokens:
                continue
            sf = max(best(t, s.firsts) for t in tokens)
            sl = max(best(t, s.lasts) for t in tokens) if s.lasts else 0.0
            # Both names read: average them. Only one read clearly (a first name alone,
            # or "O. Lastname"): still a fair guess.
            if min(sf, sl) >= 55:
                top = max(top, (sf + sl) / 2)
            else:
                top = max(top, 72.0 if max(sf, sl) >= 90 else max(sf, sl) * 0.62)
        scores.append((top, s))
    scores.sort(key=lambda t: -t[0])
    if scores and scores[0][0] >= OWNER_MIN and (len(scores) == 1 or scores[0][0] - scores[1][0] >= OWNER_GAP):
        paper.owner, paper.owner_score = scores[0][1], scores[0][0]
        return
    paper.notes.append("Could not tell whose paper this is. Saved as 'unidentified'.")


# ---------------------------------------------------------------- saving clean copies
def font(size: int):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:                                     # older versions of the picture library
        return ImageFont.load_default()


def clean_pages(paper: Paper, cover_strip: bool, stamp: str) -> list[Image.Image]:
    out = []
    for n, page in enumerate(paper.pages):
        img = Image.open(io.BytesIO(page.picture)).convert("RGB")
        W, H = img.size
        draw = ImageDraw.Draw(img)
        pad_x, pad_y = 0.004, 0.003
        for f in paper.finds:
            if f.page == n:
                x0, y0, x1, y1 = f.box
                draw.rectangle((int((x0 - pad_x) * W), int((y0 - pad_y) * H),
                                int((x1 + pad_x) * W) + 1, int((y1 + pad_y) * H) + 1), fill="black")
        if n == 0:
            box = page.name_box or ((0.0, 0.0, 1.0, FALLBACK_STRIP) if cover_strip else None)
            if box:
                x0, y0, x1, y1 = (int(box[0] * W), int(box[1] * H), int(box[2] * W) + 1, int(box[3] * H) + 1)
                draw.rectangle((x0, y0, x1, y1), fill="black")
                size = max(14, min(int((y1 - y0) * 0.5), 40))
                draw.text((x0 + size // 2, y0 + (y1 - y0 - size) // 2), stamp, fill="white", font=font(size))
        out.append(img)
    return out


def save_pdf(pictures: list[Image.Image], sizes: list[tuple[float, float]], path: Path) -> None:
    """Saves pictures of pages as a PDF. The file holds only the pictures: no
    hidden text, no author, no file history."""
    parts: list[bytes] = []
    offsets: dict[int, int] = {}
    size = 0

    def put(b: bytes | str) -> None:
        nonlocal size
        b = b.encode("latin-1") if isinstance(b, str) else b
        parts.append(b)
        size += len(b)

    def obj(n: int, body: str) -> None:
        offsets[n] = size
        put(f"{n} 0 obj\n{body}\nendobj\n")

    put(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    count = len(pictures)
    kids = " ".join(f"{3 + i * 3} 0 R" for i in range(count))
    obj(1, "<< /Type /Catalog /Pages 2 0 R >>")
    obj(2, f"<< /Type /Pages /Count {count} /Kids [{kids}] >>")
    for i, (img, (w_pt, h_pt)) in enumerate(zip(pictures, sizes)):
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=82)
        jpg = buf.getvalue()
        page_no, img_no, con_no = 3 + i * 3, 4 + i * 3, 5 + i * 3
        obj(page_no, f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {w_pt:.2f} {h_pt:.2f}] "
                     f"/Resources << /XObject << /Im0 {img_no} 0 R >> >> /Contents {con_no} 0 R >>")
        offsets[img_no] = size
        put(f"{img_no} 0 obj\n<< /Type /XObject /Subtype /Image /Width {img.width} /Height {img.height} "
            f"/ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length {len(jpg)} >>\nstream\n")
        put(jpg)
        put("\nendstream\nendobj\n")
        content = f"q {w_pt:.2f} 0 0 {h_pt:.2f} 0 0 cm /Im0 Do Q"
        obj(con_no, f"<< /Length {len(content)} >>\nstream\n{content}\nendstream")
    total = 3 + count * 3
    xref = size
    put(f"xref\n0 {total}\n0000000000 65535 f \n" + "".join(f"{offsets[n]:010d} 00000 n \n" for n in range(1, total)))
    put(f"trailer\n<< /Size {total} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n")
    path.write_bytes(b"".join(parts))


def safe_file_name(text: str) -> str:
    text = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", text).strip(" .")
    return text or "student"


# ---------------------------------------------------------------- the whole job
@dataclass
class Settings:
    inputs: list[Path]
    class_list: Path
    output: Path
    split: bool = True                # one PDF can hold many students' work
    cover_strip: bool = True          # with no "Name" line found, cover the top strip of the first page
    workers: int = 0
    stop: threading.Event | None = None   # set this to end the job early


class Stopped(Exception):
    pass


def minutes_left(started: float, done: int, total: int) -> str:
    if done < 5 or done >= total:
        return ""
    left = (time.monotonic() - started) / done * (total - done)
    if left < 90:
        return " About a minute left."
    return f" About {round(left / 60)} minutes left."


def read_file(path: Path, pool: ThreadPoolExecutor, limit: int, page_done) -> list[PageInfo]:
    """Reads every page of one file. Only a few pages are waiting at any time,
    so a file of hundreds of pages does not fill up the computer's memory."""
    pages: list[PageInfo] = []
    waiting: deque = deque()
    try:
        for img, size in open_pages(path):
            waiting.append(pool.submit(study_page, img, size))
            while len(waiting) >= limit:
                pages.append(waiting.popleft().result())
                page_done()
        while waiting:
            pages.append(waiting.popleft().result())
            page_done()
    finally:
        for job in waiting:
            job.cancel()
    return pages


def list_inputs(folder_or_files: list[Path]) -> list[Path]:
    files: list[Path] = []
    for p in folder_or_files:
        if p.is_dir():
            files += sorted(q for q in p.iterdir() if q.suffix.lower() in PDF_TYPES | PHOTO_TYPES)
        elif p.suffix.lower() in PDF_TYPES | PHOTO_TYPES:
            files.append(p)
    return files


def run(settings: Settings, say=print, progress=lambda done, total: None) -> dict:
    pytesseract.pytesseract.tesseract_cmd = find_tesseract()
    students = load_class_list(settings.class_list)
    files = list_inputs(settings.inputs)
    if not files:
        raise ValueError("No PDF files or photos were found to work on.")
    out = settings.output
    out.mkdir(parents=True, exist_ok=True)
    private = out.parent / (out.name + " - PRIVATE check list (contains names)")
    private.mkdir(parents=True, exist_ok=True)
    workers = settings.workers or max(1, min(8, (os.cpu_count() or 2) - 1))

    def check_stop() -> None:
        if settings.stop is not None and settings.stop.is_set():
            raise Stopped("Stopped before the end. Some clean copies may be missing. Run it again to finish.")

    total_pages = sum(count_pages(p) for p in files)
    say(f"Class list: {len(students)} students. Files to do: {len(files)} ({total_pages} pages).")
    # The bar: reading pages is nearly all the work; saving is the last tenth.
    READ_SHARE = 0.9
    started = time.monotonic()
    pages_read = 0
    papers: list[Paper] = []
    sources: list[tuple[str, str, int]] = []
    problems: list[tuple[str, str]] = []
    width = max(2, len(str(len(files))))
    with ThreadPoolExecutor(workers) as pool:
        for n, path in enumerate(files, 1):
            tag = f"File {n:0{width}d}"

            def page_done() -> None:
                nonlocal pages_read
                pages_read += 1
                total = max(total_pages, pages_read)
                say(f"Reading page {pages_read} of {total} ({tag})." + minutes_left(started, pages_read, total))
                progress(READ_SHARE * pages_read, total)
                check_stop()

            check_stop()
            try:
                pages = read_file(path, pool, workers * 2, page_done)
            except Stopped:
                raise
            except Exception as e:                        # a damaged or locked file must not stop the rest
                problems.append((tag, f"Could not be opened ({type(e).__name__})."))
                sources.append((tag, path.name, 0))
                continue
            sources.append((tag, path.name, len(pages)))
            papers += split_into_papers(tag, pages, settings.split)

    # Words that show up on many papers are printed on the worksheet, not names.
    seen = Counter()
    for p in papers:
        seen.update({plain(w.text) for pg in p.pages for w in pg.words if len(plain(w.text)) >= 3})
    printed = {w for w, c in seen.items() if len(papers) >= 4 and c / len(papers) >= PRINTED_SHARE}
    listed = {part for s in students for part in s.firsts | s.lasts}
    printed -= {w for w in printed if w in listed and seen[w] / max(1, len(papers)) < 0.6}

    say(f"Looking for names and saving {len(papers)} clean copies...")
    taken: Counter = Counter()
    unknown = 0
    for done, paper in enumerate(papers, 1):
        check_stop()
        progress(READ_SHARE + (1 - READ_SHARE) * done / max(1, len(papers)), 1)
        for n, page in enumerate(paper.pages):
            kept: list[Find] = []
            for f in find_names(n, page.words, students, printed):
                # Each page is read twice, so the same word can turn up twice. Keep one.
                if not any(overlap(f.box, k.box) > 0.6 for k in kept):
                    kept.append(f)
            paper.finds += kept
        choose_owner(paper, students)
        if not paper.pages[0].label_box:
            paper.notes.append("No printed 'Name' line was found on the first page." +
                               (" The top strip of the page was covered instead." if settings.cover_strip else
                                " Nothing was covered there. Check the page."))
        if paper.owner:
            base = safe_file_name(paper.owner.label)
            stamp = paper.owner.label
        else:
            unknown += 1
            base, stamp = f"unidentified {unknown:02d}", "name removed"
        taken[base] += 1
        if taken[base] > 1:
            paper.notes.append("More than one paper was matched to this student. Please check.")
            base = f"{base} ({taken[base]})"
        # Every clean copy goes in the one folder, so a whole class is easy to look through.
        # The "who is who" list records which file and page each one came from.
        paper.saved_as = f"{base}.pdf"
        try:
            save_pdf(clean_pages(paper, settings.cover_strip, stamp), [p.size_pt for p in paper.pages],
                     out / paper.saved_as)
        except Exception as e:                            # one bad save must not stop the rest
            paper.notes.append(f"Could not be saved ({type(e).__name__}).")
            paper.saved_as = ""
    progress(1, 1)

    # The check list. It names students, so it is kept apart from the clean copies.
    with open(private / "check list.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["saved file", "source", "page in source", "what to check", "what was read", "matched student", "how alike (0-100)"])
        for tag, note in problems:
            w.writerow(["", tag, "", note, "", "", ""])
        for p in papers:
            for note in p.notes:
                w.writerow([p.saved_as, p.source, p.first_page, note, "", p.owner.full if p.owner else "", ""])
            for fd in p.finds:
                if not fd.sure:
                    w.writerow([p.saved_as, p.source, p.first_page + fd.page,
                                "Covered, but not certain it is a name. Check nothing useful was hidden.",
                                fd.text, fd.student.full if fd.student else "", round(fd.score)])
    with open(private / "who is who.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["saved file", "student", "label", "source", "first page in source", "pages", "names covered"])
        for p in papers:
            w.writerow([p.saved_as, p.owner.full if p.owner else "", p.owner.label if p.owner else "",
                        p.source, p.first_page, len(p.pages), len(p.finds)])
        w.writerow([])
        w.writerow(["source", "original file name", "pages"])
        for tag, name, count in sources:
            w.writerow([tag, name, count])

    summary = {
        "papers": len(papers), "identified": sum(1 for p in papers if p.owner),
        "unidentified": unknown, "covered": sum(len(p.finds) for p in papers),
        "to_check": sum(len(p.notes) + sum(1 for f in p.finds if not f.sure) for p in papers) + len(problems),
        "output": str(out), "private": str(private),
    }
    say(f"Done. {summary['papers']} papers saved, {summary['identified']} matched to a student, "
        f"{summary['unidentified']} not matched. {summary['to_check']} things to check.")
    return summary


# ---------------------------------------------------------------- the window
def open_window() -> None:
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    root = tk.Tk()
    root.title(APP_NAME)
    root.minsize(640, 520)
    pad = {"padx": 12, "pady": 6}
    messages: queue.Queue = queue.Queue()

    ttk.Label(root, text=APP_NAME, font=("Segoe UI", 15, "bold")).pack(anchor="w", padx=12, pady=(12, 0))
    ttk.Label(root, text=README_LINE, foreground="#555").pack(anchor="w", padx=12)
    ttk.Label(root, text="Everything stays on this computer. This program does not use the internet.",
              foreground="#1f6f5c").pack(anchor="w", padx=12, pady=(0, 8))

    chosen = {"input": tk.StringVar(), "list": tk.StringVar(), "output": tk.StringVar()}

    def row(number: str, title: str, hint: str, var: tk.StringVar, pick) -> None:
        box = ttk.LabelFrame(root, text=f" {number}. {title} ")
        box.pack(fill="x", **pad)
        ttk.Label(box, text=hint, foreground="#555", wraplength=590, justify="left").pack(anchor="w", padx=10, pady=(4, 0))
        line = ttk.Frame(box)
        line.pack(fill="x", padx=10, pady=8)
        ttk.Button(line, text="Choose...", command=pick).pack(side="left")
        ttk.Label(line, textvariable=var, foreground="#1d232a", wraplength=480, justify="left").pack(side="left", padx=10)

    def pick_input() -> None:
        d = filedialog.askdirectory(title="Folder with the scanned work")
        if d:
            chosen["input"].set(d)
            if not chosen["output"].get():
                chosen["output"].set(str(Path(d).parent / (Path(d).name + " - names covered")))

    def pick_list() -> None:
        f = filedialog.askopenfilename(title="Class list", filetypes=[("Class list", "*.csv *.txt"), ("All files", "*.*")])
        if f:
            chosen["list"].set(f)

    def pick_output() -> None:
        d = filedialog.askdirectory(title="Folder for the clean copies")
        if d:
            chosen["output"].set(d)

    row("1", "Scanned work", "A folder of PDF files or photos (JPG, PNG). One PDF may hold many students' work.",
        chosen["input"], pick_input)
    row("2", "Class list", "A list of student names, one per line, saved as .txt or .csv. "
        "Or a spreadsheet saved as CSV with columns such as first, last, id, nickname.", chosen["list"], pick_list)
    row("3", "Where to save the clean copies", "A new folder is best. A second folder beside it holds the check list, "
        "which contains names. Keep that one private.", chosen["output"], pick_output)

    split = tk.BooleanVar(value=True)
    strip = tk.BooleanVar(value=True)
    ttk.Checkbutton(root, text="Start a new student at every page that has a printed \"Name\" line",
                    variable=split).pack(anchor="w", padx=14)
    ttk.Checkbutton(root, text="If no \"Name\" line is found, cover the top strip of the first page",
                    variable=strip).pack(anchor="w", padx=14)

    bar = ttk.Progressbar(root, maximum=100)
    bar.pack(fill="x", padx=12, pady=(10, 2))
    status = tk.StringVar(value="Choose the three things above, then press Start.")
    ttk.Label(root, textvariable=status, wraplength=610, justify="left").pack(anchor="w", padx=12)

    buttons = ttk.Frame(root)
    buttons.pack(fill="x", padx=12, pady=12)
    start = ttk.Button(buttons, text="Start")
    start.pack(side="left")
    stopper = ttk.Button(buttons, text="Stop", state="disabled")
    stopper.pack(side="left", padx=(10, 0))
    opener = ttk.Button(buttons, text="Open the results folder", state="disabled")
    opener.pack(side="left", padx=10)
    stop_flag = threading.Event()

    def work(settings: Settings) -> None:
        try:
            summary = run(settings, say=lambda t: messages.put(("say", t)),
                          progress=lambda a, b: messages.put(("bar", 100 * a / b)))
            messages.put(("done", summary))
        except Stopped as e:
            messages.put(("stopped", str(e)))
        except Exception as e:
            messages.put(("error", str(e) or type(e).__name__))

    def begin() -> None:
        if not all(v.get() for v in chosen.values()):
            messagebox.showinfo(APP_NAME, "Please choose all three things first.")
            return
        start.config(state="disabled")
        stopper.config(state="normal")
        opener.config(state="disabled")
        bar["value"] = 0
        stop_flag.clear()
        settings = Settings([Path(chosen["input"].get())], Path(chosen["list"].get()), Path(chosen["output"].get()),
                            split.get(), strip.get(), stop=stop_flag)
        threading.Thread(target=work, args=(settings,), daemon=True).start()

    def stop_job() -> None:
        stop_flag.set()
        stopper.config(state="disabled")
        status.set("Stopping after the pages being read now...")

    def open_results() -> None:
        folder = chosen["output"].get()
        if hasattr(os, "startfile"):
            os.startfile(folder)                          # opens the folder in Windows

    def tick() -> None:
        try:
            while True:
                kind, value = messages.get_nowait()
                if kind == "say":
                    if not stop_flag.is_set():
                        status.set(value)
                elif kind == "bar":
                    bar["value"] = value
                elif kind == "done":
                    start.config(state="normal")
                    stopper.config(state="disabled")
                    opener.config(state="normal")
                    status.set(f"Done. {value['papers']} papers saved. {value['to_check']} things to check. "
                               "Look through the clean copies before you share them.")
                    messagebox.showinfo(APP_NAME, "Done.\n\nPlease look through the clean copies, and read the "
                                                  "check list in the PRIVATE folder beside them, before sharing anything.")
                elif kind == "stopped":
                    start.config(state="normal")
                    stopper.config(state="disabled")
                    opener.config(state="normal")
                    status.set(value)
                elif kind == "error":
                    start.config(state="normal")
                    stopper.config(state="disabled")
                    status.set("Stopped: " + value)
                    messagebox.showerror(APP_NAME, value)
        except queue.Empty:
            pass
        root.after(150, tick)

    start.config(command=begin)
    stopper.config(command=stop_job)
    opener.config(command=open_results)
    tick()
    root.mainloop()


def main(argv: list[str]) -> int:
    if not argv:
        open_window()
        return 0
    ap = argparse.ArgumentParser(description=APP_NAME)
    ap.add_argument("input", nargs="+", type=Path, help="folder of scans, or PDF and photo files")
    ap.add_argument("--class-list", required=True, type=Path, help="class list (.csv or .txt)")
    ap.add_argument("--output", type=Path, default=Path("names covered"), help="folder for the clean copies")
    ap.add_argument("--no-split", action="store_true", help="treat every file as one student's work")
    ap.add_argument("--no-strip", action="store_true", help="do not cover the top strip when no Name line is found")
    ap.add_argument("--workers", type=int, default=0)
    a = ap.parse_args(argv)
    run(Settings(a.input, a.class_list, a.output, not a.no_split, not a.no_strip, a.workers))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

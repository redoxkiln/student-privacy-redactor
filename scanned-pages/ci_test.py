"""Build check for the scanned-pages redactor, run with the real Tesseract text reader.

For teachers. Personal project. Not affiliated with or endorsed by any school.

Part 1 draws one made-up page (invented names only), runs scan_redactor.py on
it, and fails unless a clean copy is written and the private "who is who" list
matched the made-up student.

Part 2 does a whole class: one scanned stack of 60 made-up students, one page
each, run in one go. It fails unless 60 clean copies are written and nearly
every student is matched.

Part 3 checks the page map. It makes a PDF the way the Student Work Combiner
does, with a hidden list of who owns which pages, and runs it with no class
list. A page in the middle of one student's work has its own "Name:" line,
which must not start a new student. It also checks that chemical formulas are
never treated as names.

  python scanned-pages/ci_test.py WORK_FOLDER
"""

import csv
import json
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
STUDENT = "Zephyr Quillon"
PARTNER = "Tavish Brindle"
CLASS_SIZE = 60

# Made-up name pieces. Every first name and every last name in the class is different.
FIRST_START = ["Bra", "Cor", "Del", "Fen", "Gar", "Hol", "Jas", "Kel", "Lor", "Mav"]
FIRST_END = ["ix", "una", "ett", "omir", "yle", "ani"]
LAST_START = ["Thorn", "Wick", "Pell", "Durn", "Quist", "Rook", "Sallow", "Brack", "Venn", "Mott"]
LAST_END = ["ley", "ard", "ings", "ow", "ham", "er"]


def font(size: int) -> ImageFont.ImageFont:
    for name in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def made_up_class() -> list[str]:
    names = []
    for i in range(CLASS_SIZE):
        first = FIRST_START[i // 6] + FIRST_END[i % 6]
        last = LAST_START[i % 10] + LAST_END[i // 10]
        names.append(f"{first} {last}")
    assert len({n.split()[0] for n in names}) == len({n.split()[1] for n in names}) == CLASS_SIZE
    return names


def private_list(out: Path) -> Path:
    return out.parent / (out.name + " - PRIVATE check list (contains names)") / "who is who.csv"


def redact(scans: Path, class_list: Path | None, out: Path) -> None:
    subprocess.run([sys.executable, str(HERE / "scan_redactor.py"), str(scans), "--output", str(out)] +
                   (["--class-list", str(class_list)] if class_list else []), check=True)


def page_map(work: Path) -> int:
    sys.path.insert(0, str(HERE))
    import scan_redactor as sr

    for formula in ("MnO4-", "Fe2+", "H2SO4", "NaCl", "KMnO4", "5Fe2+"):
        if not sr.looks_like_chemistry(formula):
            print(f"FAIL: {formula} was not seen as chemistry.")
            return 1
    for name in ("Zephyr", "McCoy", "Quillon3", "Farrow-Vale"):
        if sr.looks_like_chemistry(name):
            print(f"FAIL: {name} was seen as chemistry.")
            return 1

    scans, out = work / "map scans", work / "map out"
    scans.mkdir(parents=True, exist_ok=True)
    third = "Ondine Farrow"
    owners = [(STUDENT, 2), (PARTNER, 1), (third, 1)]
    lines = [                                              # one list of lines for each page
        ["Copper plating lab report", f"By: {STUDENT}"],                                  # a title page, no Name line
        [f"Name: {STUDENT}", "The strip gained 12 mg."],                                  # a Name line on page 2
        ["Copper plating lab report", "MnO4- + 5Fe2+ + 8H+ makes Mn2+ + 5Fe3+ + 4H2O"],   # no name on it at all
        [f"{third}", f"I worked with {PARTNER} on the second trial."],
    ]
    pages = []
    for text in lines:
        page = Image.new("RGB", (1700, 2200), "white")
        draw = ImageDraw.Draw(page)
        for n, line in enumerate(text):
            draw.text((150, 300 + 130 * n), line, fill="black", font=font(52))
        pages.append(page)
    entries, start = [], 1
    for name, count in owners:
        first, last = name.split()
        entries.append({"n": name, "g": first, "l": last, "s": start, "c": count, "f": 1, "b": [200, 150]})
        start += count
    pages[0].save(scans / "combined.pdf", "PDF", resolution=200, save_all=True, append_images=pages[1:],
                  subject=sr.PAGE_MAP_MARK, keywords=json.dumps(entries))
    redact(scans, None, out)                               # no class list: the names come from the map

    pdfs = list(out.glob("*.pdf"))
    with open(private_list(out), newline="", encoding="utf-8-sig") as f:
        rows = {row[1]: row for row in csv.reader(f) if len(row) > 5}
    print(f"Page map: {len(pdfs)} clean copies for {len(owners)} students.")
    if len(pdfs) != len(owners):
        print("FAIL: the page map was not followed.")
        return 1
    for name, count in owners:
        if name not in rows or int(rows[name][5]) != count:
            print(f"FAIL: '{name}' should have {count} page(s).")
            return 1
    print("PASS (page map)")
    return 0


def whole_class(work: Path) -> int:
    scans, out = work / "class scans", work / "class out"
    scans.mkdir(parents=True, exist_ok=True)
    names = made_up_class()
    pages = []
    for n, name in enumerate(names, 1):
        page = Image.new("RGB", (1700, 2200), "white")
        draw = ImageDraw.Draw(page)
        draw.text((150, 150), f"Name: {name}", fill="black", font=font(64))
        draw.text((150, 400), "Practice worksheet: mixing colours", fill="black", font=font(44))
        draw.text((150, 520), f"Answer for question {n % 5 + 1}: the colour turned green.", fill="black", font=font(44))
        pages.append(page)
    pages[0].save(scans / "whole class stack.pdf", "PDF", resolution=200, save_all=True, append_images=pages[1:])
    class_list = work / "whole class list.txt"
    class_list.write_text("\n".join(names) + "\n", encoding="utf-8")

    started = time.monotonic()
    redact(scans, class_list, out)
    print(f"Whole class of {CLASS_SIZE} took {time.monotonic() - started:.0f} seconds.")

    pdfs = list(out.glob("*.pdf"))
    print(f"Clean copies written: {len(pdfs)}")
    with open(private_list(out), newline="", encoding="utf-8-sig") as f:
        matched = {row[1] for row in csv.reader(f) if len(row) > 1 and row[1] in names}
    print(f"Students matched: {len(matched)} of {CLASS_SIZE}")
    if len(pdfs) != CLASS_SIZE:
        print(f"FAIL: expected {CLASS_SIZE} clean copies.")
        return 1
    if len(matched) < CLASS_SIZE - 3:
        print("FAIL: too many students were not matched.")
        return 1
    print("PASS (whole class)")
    return page_map(work)


def main(work: Path) -> int:
    scans, out = work / "scans", work / "out"
    scans.mkdir(parents=True, exist_ok=True)

    # A letter-size white page at 200 dots per inch.
    page = Image.new("RGB", (1700, 2200), "white")
    draw = ImageDraw.Draw(page)
    draw.text((150, 150), f"Name: {STUDENT}", fill="black", font=font(64))
    draw.text((150, 400), "Practice worksheet: mixing colours", fill="black", font=font(44))
    draw.text((150, 520), f"I worked with {PARTNER} on this page.", fill="black", font=font(44))
    page.save(scans / "made-up page.pdf", "PDF", resolution=200)

    class_list = work / "class list.txt"
    class_list.write_text(f"{STUDENT}\n{PARTNER}\n", encoding="utf-8")

    redact(scans, class_list, out)

    pdfs = list(out.glob("*.pdf"))
    print(f"Clean copies written: {len(pdfs)}")
    if not pdfs:
        print("FAIL: no PDF was written to the output folder.")
        return 1

    who = private_list(out)
    if not who.exists():
        print("FAIL: the 'who is who.csv' list was not written.")
        return 1
    with open(who, newline="", encoding="utf-8-sig") as f:
        text = "\n".join(",".join(row) for row in csv.reader(f))
    print(text)
    if STUDENT not in text:
        print(f"FAIL: '{STUDENT}' was not matched in 'who is who.csv'.")
        return 1
    print("PASS (one page)")
    return whole_class(work)


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("ci-test")))

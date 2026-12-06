"""Build check for the scanned-pages redactor, run with the real Tesseract text reader.

For teachers. Personal project. Not affiliated with or endorsed by any school.

Part 1 draws one made-up page (invented names only), runs scan_redactor.py on
it, and fails unless a clean copy is written and the private "who is who" list
matched the made-up student.

Part 2 does a whole class: one scanned stack of 60 made-up students, one page
each, run in one go. It fails unless 60 clean copies are written and nearly
every student is matched.

  python scanned-pages/ci_test.py WORK_FOLDER
"""

import csv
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


def redact(scans: Path, class_list: Path, out: Path) -> None:
    subprocess.run([sys.executable, str(HERE / "scan_redactor.py"), str(scans),
                    "--class-list", str(class_list), "--output", str(out)], check=True)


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
    return 0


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

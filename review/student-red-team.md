# Student red-team review

Date: 2026-12-03. Reviewed: `redactor.html`, `pdf-redactor.html`, `scanned-pages/scan_redactor.py`,
`build/`, `README.md`, `LICENSE`, `NOTICE`.

The question: if a student found this repository, could they learn anything about a real
school, real people, or real tests, or gain any edge in a class?

| Check | Result |
|---|---|
| Names a school, staff member, student, course, room or schedule | None found. Scrub check passed, including the private terms list. |
| Test questions, answer keys, rubrics or point values | None. The tool contains no teaching or assessment content. |
| Hints about how any teacher writes tests | None. |
| Example data | All invented, with deliberately fanciful names. No phone number, no class period. |
| Student-facing use | None. It is a teacher tool. A student who used it would only hide names in their own text. |
| Could the tools leak what a teacher opens | No. Both web pages block all internet use and were tested making zero web requests. The Windows program has no code that uses the internet. |
| Anything copied from a real class | No. The scanned-pages tools were written from scratch. Test pages and class lists were invented. No real template layout, course label or file name is in the code. |
| Saved files | The clean PDFs are pictures only, with no hidden text and no author. Lists that contain real names are saved separately and marked PRIVATE. |

## Risks that remain, and how they are handled

- **A teacher trusts it too much.** The tool can miss a name that is not on the list. The page and
  the README both say to read the cleaned text before pasting it anywhere, and the tool suggests
  possible missed names.
- **Handwriting the reader cannot read.** The page reader misses some handwritten names. The
  printed "Name" line is covered without reading it, guesses are listed for the teacher, and
  the teacher can add boxes by hand.
- **Details that identify a student without a name** (for example, "the only student who uses a
  wheelchair"). No tool can catch these. The README says it is a helper, not a guarantee.

Verdict: nothing here gives students an edge or identifies a real school or person.

## Page map, second look and formulas (December 2026)

Read again as a student would, after these changes.

- Nothing here gives a student an edge on any assignment. No answers, grading details or
  test design. All test pages and names were invented.
- The page map comes from the folder names in the teacher's own download. A student cannot
  change it from inside their file, so a student can no longer split or merge papers by
  adding or leaving off a "Name:" line.
- A student could write a name so that it looks like a chemical formula, and it would not
  be covered. That only exposes their own name, and the teacher looks over every clean copy.
- The page map sits inside the combined PDF, which already shows every name on every page.
  It is private, and the README says so. The clean copies are pictures and carry no map.
- The second look can only add black boxes or list a page to check. It cannot uncover anything.
- Still true: handwriting and blurry photos are often missed. The README says this plainly
  and offers the "cover the top strip of every page" choice.

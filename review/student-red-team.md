# Student red-team review

Date: 2026-12-03. Reviewed: `redactor.html`, `README.md`, `LICENSE`, `NOTICE`.

The question: if a student found this repository, could they learn anything about a real
school, real people, or real tests, or gain any edge in a class?

| Check | Result |
|---|---|
| Names a school, staff member, student, course, room or schedule | None found. Scrub check passed, including the private terms list. |
| Test questions, answer keys, rubrics or point values | None. The tool contains no teaching or assessment content. |
| Hints about how any teacher writes tests | None. |
| Example data | All invented, with deliberately fanciful names. No phone number, no class period. |
| Student-facing use | None. It is a teacher tool. A student who used it would only hide names in their own text. |
| Could the tool leak what a teacher pastes in | No. The page blocks all internet use, saves nothing, and was tested making zero web requests. |

## Risks that remain, and how they are handled

- **A teacher trusts it too much.** The tool can miss a name that is not on the list. The page and
  the README both say to read the cleaned text before pasting it anywhere, and the tool suggests
  possible missed names.
- **Details that identify a student without a name** (for example, "the only student who uses a
  wheelchair"). No tool can catch these. The README says it is a helper, not a guarantee.

Verdict: nothing here gives students an edge or identifies a real school or person.

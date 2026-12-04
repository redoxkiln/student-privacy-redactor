# Scrub checklist

For teachers. Personal project. Not affiliated with or endorsed by any school.

This toolkit is public, so nothing in it may point back to a real school, its
people, its courses or its tests. The **scrub check** is the safety gate. Part of
it is automatic (a script that runs every time anything is saved to the
repository), and part of it is a human read-through that a script cannot do.

Plain-language glossary:

- **Repository (repo):** the project folder that GitHub keeps a full history of.
- **Commit:** saving a snapshot of the repo into that history. Git keeps every
  snapshot forever, so anything committed once is hard to truly remove.
- **Push:** sending commits up to GitHub.
- **Hook:** a small script git runs automatically before a commit or push.

---

## Part 1. One-time setup (on your personal computer)

1. **Create your private terms file.** It lives in a folder called
   `scrub-private` that sits *next to* the toolkit folder (not inside it), as a
   text file called `terms.txt`. For example:
   `Github/open-teaching-toolkit/` (the repo) and
   `Github/scrub-private/terms.txt` (your private list).
   Moving computers later means copying both folders together. Claude can place
   a blank copy of the template there for you.
2. **Fill it in yourself**, using `tools/scrub-terms.example.txt` as the guide.
   List every word that could identify your school: its name and nicknames, web
   and email domains, colleagues, rooms, course names and codes, the titles of
   labs you actually run, and learning-system course IDs.
   - Never paste this list into a chat, an email or the repo. It stays only on
     your computer. The script reads it there and never prints it in full.
   - More entries is safer than fewer.
3. **Switch the hooks on.** Claude runs one command in the repo:
   `git config core.hooksPath .githooks`
4. **Set the commit author.** Name `Andrew Irvine`, email = your GitHub
   *noreply* address (GitHub Settings, Emails, the address ending in
   `users.noreply.github.com`).
5. **Run the setup check:** `python tools/scrub.py doctor`. It must say
   `SETUP OK` before the first commit.

Commits must be made on the computer that holds the terms file. If the terms
file is missing or empty, the script blocks every commit on purpose.

---

## Part 2. Every commit (automatic)

The script `tools/scrub.py` runs by itself before every commit and before every
push. If it finds a problem it prints where, and nothing is saved.

| What it checks | How | Result |
|---|---|---|
| Your private terms (school, places, colleagues, students, rooms, courses, labs, learning-system IDs) | Every line of every file, every file and folder name, the commit message, and readable text hidden inside any binary file. Ignores capitals, accents and punctuation; also catches run-together forms in web addresses and file names. | Blocks |
| Email addresses | Anything except a GitHub noreply or `example.com` address | Blocks |
| School web domains | School-style domains such as `.edu` or `k12` | Blocks |
| A named school, academy or district | A capitalised name followed by "High School", "Academy", "School District" and similar | Blocks |
| Learning-system and shared-drive links | Course-platform links, shared drives, school forms and quiz sites | Blocks |
| Course or section IDs | Number IDs inside web links or `course_id=` style text | Blocks |
| Room numbers, class periods, schedules | "Room" or "Rm" plus a number, numbered periods or blocks, alternating-day labels, bell schedules | Blocks |
| Phone numbers, student ID numbers | Standard number formats | Blocks |
| Computer paths | Folder paths that include a computer user name, or a school OneDrive or shared-drive name | Blocks |
| Realistic person names | About 200 common first names. Examples must use placeholders such as "Student A" or "Lab Partner 2". | Blocks |
| Commit author | Must be `Andrew Irvine` with a GitHub noreply email | Blocks |
| Forbidden file types | Word, PDF, PowerPoint, Excel, CSV, Google shortcuts, zip files, video and more. Content must be rewritten in Markdown. Also catches a document renamed to look like something else. | Blocks |
| Hidden image metadata | PNG, JPEG and SVG images must carry no camera, author, location, editor or file-path data. `python tools/scrub.py strip <image>` removes it. | Blocks |
| System clutter | `.DS_Store`, `Thumbs.db`, `desktop.ini`, Office lock files | Blocks |
| The private terms file itself | Anything that looks like it | Blocks |
| README opening line | Every README must open with "For teachers. Personal project. Not affiliated with or endorsed by any school." | Blocks |
| Possible course codes | Letters followed by three or four digits | Listed for review |
| Assessment language | Answer keys, distractors, question banks, free response, point values, rubrics, class averages | Listed for review |

"Listed for review" items do not stop a commit. They are flags for Part 3.

If a built-in check flags something that is genuinely generic and safe, the
exact text can be added to `tools/scrub-allow.txt`, after you agree. Your
private terms can never be overridden this way.

---

## Part 3. Every commit (human read-through)

Claude does this before asking you to approve a commit, and lists the result.
You glance over it.

- [ ] Every example, lab, dataset and piece of "student work" is invented.
      Labs are ones you do **not** actually run.
- [ ] Nothing was copied from an original school file. Content was rewritten
      from scratch in Markdown.
- [ ] No real or realistic test questions, answer keys, or rubrics or point
      allocations for labs you teach.
- [ ] Nothing from colleagues' tests and nothing from secure exam materials.
- [ ] Nothing about how you write your own tests: no distractor patterns,
      topic weighting, question-bank structure or timing.
- [ ] Nothing is student-facing. Every tool and page is for teachers.
- [ ] Images: look at the picture itself. No logos, uniforms, signs, room
      numbers, screens, handwriting, faces or student work.
- [ ] Every "Listed for review" line from the script has been read and is safe.
- [ ] The commit message says only what changed, in generic terms.

---

## Part 4. Before anything goes public

1. Run `python tools/scrub.py history`. This scans **every commit ever made**,
   including old versions of files, all commit messages and all author
   details. It must pass.
2. Run the student red-team review (`review/student-red-team.md`): a separate
   session plays a chemistry student with the whole repo, trying to learn
   anything about your tests or a colleague's. Anything it finds is cut.
3. Claude shows you both results.
4. Optionally, ask a trusted reviewer to look over the repo.
5. Only after you say yes does the repo's visibility change to public.

---

## Part 5. If something slips through

- **Caught before committing:** fix the file and commit again. Nothing leaked.
- **Committed but not pushed:** Claude rewrites the local commit. Nothing left
  your computer.
- **Pushed to the private repo:** do not make it public. Claude either rewrites
  the history to remove it, or starts a fresh repo from a clean copy. Run the
  history scan again afterward.
- **Already public:** make the repo private straight away, then clean the
  history, then contact GitHub support to clear cached copies. Assume anything
  public for any length of time may have been copied.

---

## Limits (what the script cannot do)

- It only knows the private terms you give it. A missing term is a blind spot.
- It cannot read text that appears inside a picture.
- It cannot judge whether an example is "too realistic". That is Part 3.
- Hooks can be skipped with `--no-verify`. **Never use it.** The pre-push hook
  re-scans the whole history as a second gate.
- Edits made directly on the GitHub website skip the hooks. Make all changes on
  your computer.

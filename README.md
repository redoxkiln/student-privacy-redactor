For teachers. Personal project. Not affiliated with or endorsed by any school.

# Student Privacy Redactor

Tools for teachers that hide student names and other personal details before work is shared
with an AI tool. **Nothing leaves your computer.** There is no account, no upload and no
online service.

| What you have | Use this | How |
|---|---|---|
| Typed text: an email, notes, a Word file | `redactor.html` | Opens in your browser |
| Scanned or handwritten pages: PDFs or photos | `pdf-redactor.html` | Opens in your browser |
| Whole folders of scanned pages, on Windows | The Windows program (optional) | Install it once |

## Typed text: `redactor.html`

1. Download `redactor.html` (click the file above, then the download button).
2. Double-click the file. It opens in your web browser.
3. Type or paste your students' names, one per line.
4. Paste the text you want to clean, or open a .txt or Word (.docx) file.
5. Press **Clean the text**, read the result, then copy it.
6. Optional: paste the AI's reply into step 5 to swap the labels back to real names.

It replaces names with labels like **[Student 1]**. It also hides any other words you list,
email addresses, phone numbers, ID numbers, web links, street addresses and, if you turn it
on, dates. It lists capitalized words that might be names you forgot.

## Scanned or handwritten pages: `pdf-redactor.html`

1. Download `pdf-redactor.html` and double-click it. It is a large file because the page
   reader is built in.
2. Paste your class list, one student per line. Each student gets a label such as Student 07.
3. Open your PDFs or photos. One PDF can hold many students' work.
4. Press **Find names**. The tool:
   - finds the printed "Name" line on each page and covers it with a black box
   - starts a new student at every page that has a "Name" line
   - covers words that look like a name on your class list, even when misspelled
   - works out whose paper each one is, and writes the label in the box
5. Check every page. Drag to add a box, click a box to remove it. Guesses have an orange
   edge and are listed under "Things to check".
6. Save one PDF per student, or everything as one PDF.

The saved PDFs are pictures of the pages, so a covered name cannot be uncovered, selected
or copied out. They carry no author name or file history.

**Handwriting is hard to read, for people and for computers.** The page reader will miss
some handwritten names. That is why the "Name" line is always covered, why guesses are
listed for you, and why you should look at every page before sharing.

## The Windows program (optional)

Most teachers only need the two web pages above. The Windows program is for big batches.
It uses the same kind of page reader as `pdf-redactor.html`, so it is not more accurate.
It works through a whole folder in one go, without a browser tab open.

1. Open the **Releases** section on the right of this page and download
   `StudentPrivacyRedactorSetup.exe`.
2. Double-click it. Windows may show a blue "Windows protected your PC" box, because this
   is a free personal project without a paid publisher certificate. Click **More info**,
   then **Run anyway**.
3. Open **Student Privacy Redactor**. Choose the folder of scans, your class list, and
   where to save. Press **Start**.

A whole class at once is fine, for example 60 students' work as 60 separate scans or as
one long PDF. The bar shows which page it is on and about how long is left. Large batches
can take a while, because each page is read carefully. **Stop** ends the job early.

It saves one clean PDF per student, all in one folder. Beside that folder it makes a second folder marked
PRIVATE that holds a check list and a "who is who" list. Those two files contain real
names. Keep them private. There is no screen for fixing boxes by hand, so open the clean
PDFs and look through them. For any page that needs a fix, use `pdf-redactor.html`.

The program's code is one file, `scanned-pages/scan_redactor.py`. It contains nothing that
uses the internet.

## How you can check that nothing leaves your computer

- **Turn off Wi-Fi** and use any of the tools. They work exactly the same.
- **Press "Test the lock"** in either web page. It tries to reach a website and you will
  see the browser block it.
- **Read the code.** Near the top of each web page is a line marked "PRIVACY LOCK" that
  tells the browser to block all internet use. `pdf-redactor.html` also contains two
  well-known open-source libraries, PDF.js and Tesseract.js, copied in so that nothing
  is downloaded. The `build` folder shows exactly how that file is put together.

## Please keep in mind

- These tools are helpers, not a guarantee. **Always look over the result before you share it.**
- A name that is also a common word (like Will or Grace) is hidden whenever it starts with a
  capital letter. Hiding too much is safer than hiding too little.
- No tool can catch details that identify a student without naming them.
- Follow your school's and district's rules on student data.
- **AI never grades.** If an AI tool is used with student work, it only writes a report. A teacher
  reads and checks that report, and decides every grade and mark themselves. The report must be
  easy to read, laid out like a scoring guide: it follows the assignment's own numbering, says in
  plain words what looks right or wrong on each line with a short tag (for example **[U]** for a
  missing unit), and ends with a list of anything it is unsure of for the teacher to check. It
  never gives a score.
- The web pages work in current versions of Chrome, Edge, Firefox and Safari.

All names and details in the built-in examples are invented.

## License

Apache License 2.0. See `LICENSE` and `NOTICE`.

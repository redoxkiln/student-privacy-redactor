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
   - covers the line beside any "Name:", "Partner:" or "By:" label, on any page
   - covers words that look like a name on your class list, even when misspelled
   - looks harder for the name of the student whose paper it is
   - leaves chemical formulas such as MnO4- alone
   - works out whose paper each one is, and writes the label in the box
5. Check every page. Drag to add a box, click a box to remove it. Guesses have an orange
   edge and are listed under "Things to check".
6. Save one PDF per student, or everything as one PDF.

The saved PDFs are pictures of the pages, so a covered name cannot be uncovered, selected
or copied out. They carry no author name or file history.

**Handwriting is hard to read, for people and for computers.** The page reader will miss
some handwritten names. That is why the "Name" line is always covered, why guesses are
listed for you, and why you should look at every page before sharing.

## A whole class of files from your learning platform

If you download a whole class's submissions at once, you get a zip file with one folder per
student. Turn it into one PDF first with the
[Student Work Combiner](https://github.com/redoxkiln/open-teaching-toolkit/tree/main/teacher-tools),
a one-file tool that also runs on your own computer. Then open that PDF in `pdf-redactor.html`
or the Windows program.

The combined PDF carries a hidden **page map**: a list of who owns which pages, taken from
the folder names. Both redactors follow that map exactly. So:

- every student gets one clean PDF, even when a title page has no name on it, or a page in
  the middle has its own "Name:" line
- no paper ends up "unidentified"
- you do not need a class list, because the names come from the map. Adding one is still
  useful for nicknames.
- the name the combiner stamps in the corner of each page is covered, and the student's
  label and page count are written there (for example "Student 07 p2/5")
- if a student's folder held more than one file, the check list says so, in case one of
  them is someone else's work

## The Windows program (optional)

Most teachers only need the two web pages above. The Windows program is for big batches.
It uses the same kind of page reader as `pdf-redactor.html`, so it is not more accurate.
It works through a whole folder in one go, without a browser tab open.

1. Open the **Releases** section on the right of this page and download
   `StudentPrivacyRedactorSetup.exe`.
2. Double-click the downloaded file. Windows will probably show a blue box. See
   "The blue Windows box" just below for what to click.
3. Open **Student Privacy Redactor**. Choose the folder of scans, your class list, and
   where to save. Press **Start**.

### The blue Windows box

When you open the installer, Windows will probably show a blue box that says
**"Windows protected your PC"**. This is expected. Here is what to do:

1. In the blue box, find the small underlined words **More info**, under the first
   paragraph. Click them.
2. The box now shows the program's name and a new button, **Run anyway**. Click it.
3. The installer opens. Click **Next** until it finishes.

If you only see a **Don't run** button, you have not clicked **More info** yet.

**Why does Windows show this?** Windows shows the blue box for any program whose maker has
not bought a yearly certificate from a certificate company. This is a free personal
project, so it has none. The box means "Windows does not know this publisher". It does
not mean anything harmful was found.

**How do I know it is safe?** You do not have to take my word for it:

- **Everything is in the open.** The program's code is on this page for anyone to read. It
  is one file, `scanned-pages/scan_redactor.py`.
- **GitHub builds the installer, not me.** GitHub puts the installer together from the code
  on this page, following the steps in `.github/workflows/windows-installer.yml`. Nothing
  is added by hand. You can see each build under the **Actions** tab.
- **Your antivirus still checks it.** Clicking **Run anyway** does not switch off Windows
  Security or any other antivirus. To check it yourself first, right-click the downloaded
  file and choose **Scan with Microsoft Defender**.
- **It does not use the internet.** After it is installed you can turn off Wi-Fi and it
  works the same.
- **Only download it from this page.** A copy from anywhere else may not be the same file.

If you would rather not install anything, or your school computer does not allow it, use
`pdf-redactor.html` instead. It does the same job in your browser with nothing to install.

### Using it

A whole class at once is fine, for example 60 students' work as 60 separate scans or as
one long PDF. The bar shows which page it is on and about how long is left. Large batches
can take a while, because each page is read carefully. **Stop** ends the job early.

After covering names, it reads each clean page a second time. Any listed name it can still
read is covered then. Words that are only a little like a listed name are not covered. They
go on the check list as **POSSIBLE MISSED NAME**, with the page, so you know where to look.
This second reading makes the job take about half as long again. You can turn it off.

Two things it cannot do: read most handwriting, and read names inside a blurry photo. If
your students write their names by hand at the top of each page, tick **Cover the top strip
of every page**.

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

Software (code and apps) is under the PolyForm Noncommercial License 1.0.0. Written materials (guides, worksheets, prompts, docs) are under CC BY-NC-SA 4.0. See LICENSE, LICENSE-CC-BY-NC-SA-4.0.txt and NOTICE at the top of the repository. Teachers, schools (public or private), districts, nonprofits and students may use, share and adapt all of it for free, with credit to Andrew Irvine. No selling and no paywalls. If you have a use that doesn't fit, open an issue and ask. This covers only Andrew Irvine's own work: bundled third-party libraries keep their own licenses (see NOTICE). Versions published before December 6, 2026 were under Apache 2.0, and copies obtained then keep those terms.

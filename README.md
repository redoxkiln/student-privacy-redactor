For teachers. Personal project. Not affiliated with or endorsed by any school.

# Student Privacy Redactor

A one-file tool for teachers. Paste in student writing, an email or notes, and it replaces
student names and other personal details with labels like **[Student 1]**. Then you can paste
the cleaned text into an AI tool without sharing who your students are.

**Nothing leaves your computer.** The tool is a single web page that runs in your browser with
no internet connection. A built-in lock stops the browser from sending or loading anything
online, and the page saves nothing.

## How to use it

1. Download `redactor.html` (click the file above, then the download button).
2. Double-click the file. It opens in your web browser.
3. Type or paste your students' names, one per line.
4. Paste the text you want to clean, or open a .txt or Word (.docx) file.
5. Press **Clean the text**, read the result, then copy it.
6. Optional: paste the AI's reply into step 5 to swap the labels back to real names.

## What it hides

- Student names: full names, first names, last names and nicknames you list
- Any other words you list, such as a school, town or teacher's name
- Email addresses, phone numbers, ID numbers (5 or more digits), web links and street addresses
- Dates, if you turn that on

It also lists capitalized words that might be names you forgot, so you can hide them with one click.

## How you can check that nothing leaves your computer

- **Turn off Wi-Fi** and use the tool. It works exactly the same.
- **Press "Test the lock"** in the tool. It tries to reach a website and you will see the browser block it.
- **Read the file.** Open `redactor.html` in Notepad. Near the top is the line marked
  "PRIVACY LOCK". There is no outside code. The only web address in the file is the one
  "Test the lock" tries to reach, and the browser blocks it.

## Please keep in mind

- This is a helper, not a guarantee. **Always read the cleaned text before you paste it anywhere.**
- A name that is also a common word (like Will or Grace) is hidden whenever it starts with a capital
  letter, even when it is not a name. Hiding too much is safer than hiding too little.
- Follow your school's and district's rules on student data.
- Works in current versions of Chrome, Edge, Firefox and Safari.

All names and details in the built-in example are invented.

## License

Apache License 2.0. See `LICENSE` and `NOTICE`.

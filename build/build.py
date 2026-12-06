"""Builds pdf-redactor.html, the one-file tool for scanned pages.

It copies the open-source libraries (PDF.js and Tesseract.js) into the page
template, so that the finished file needs nothing from the internet.

Only needed if you want to rebuild the file yourself:
    npm install        (in this folder; fetches the libraries listed in package.json)
    python build.py
"""
import re
nm='node_modules/'
def js(path):
    s=open(nm+path,encoding='utf-8').read()
    assert '</script' not in s.lower(), path
    s=re.sub(r'\n//# sourceMappingURL=.*','',s)
    return s.replace('<!--','<\\!--')
SYMBOLS='!#$%()*+,;=?[]^_'
def symbols(data):
    # The language data is stored as punctuation marks only (two marks per byte).
    # With no letters or digits in it, it cannot spell a name or a number by chance.
    table=[SYMBOLS[b>>4]+SYMBOLS[b&15] for b in range(256)]
    return ''.join(table[b] for b in data)
def fixw(s):
    # One-word fix to the library so language data can be handed over directly instead of downloaded.
    a='return"string"==typeof t?t:t.data})).join("+")'
    assert s.count(a)==1
    return s.replace(a,'return"string"==typeof t?t:t.code})).join("+")')
t=open('pdf-redactor.template.html',encoding='utf-8').read()
subs={'/*PDFJS_MAIN*/':js('pdfjs-dist/build/pdf.min.js'),
'/*PDFJS_WORKER*/':js('pdfjs-dist/build/pdf.worker.min.js'),
'/*TESS_MAIN*/':js('tesseract.js/dist/tesseract.min.js'),
'/*TESS_WORKER*/':fixw(js('tesseract.js/dist/worker.min.js')),
'/*TESS_CORE*/':js('tesseract.js-core/tesseract-core-simd-lstm.wasm.js'),
'/*TESS_LANG*/':symbols(open(nm+'@tesseract.js-data/eng/4.0.0_best_int/eng.traineddata.gz','rb').read())}
for k,v in subs.items():
    assert t.count(k)==1,k
    t=t.replace(k,v)
open('../pdf-redactor.html','w',encoding='utf-8').write(t)
print(len(t))

# CWIE judging app

One offline HTML file for a committee member: original submissions next to
the scoring panel, the official criteria, and Excel export of the score form.

The repository is public. **Never commit** the data file, source PDFs, the
built HTML or exported scores: they hold students' personal data.

```
npm i exceljs@4
python3 build.py data.json path/to/pdfs out.html node_modules/exceljs/dist/exceljs.min.js
```

`data.json`: `{criteriaFile, formFile, formXlsxFile, projects:[{short, title, titleEn,
students, program, company, period, files:{th,en},
eligibility:[[condition, evidence, status]], notes:[6 x {found:[], check:[]}]}]}`

`formXlsxFile` is the university's blank score form; the app fills scores into
C6:H8 and the name, signature and date into C12:C14 of that workbook.

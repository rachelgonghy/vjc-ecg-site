#!/usr/bin/env python3
"""Adds a survey year from MOE's per-university GES PDFs to ges/ges.csv, for years data.gov.sg has not added yet.
Usage (repo root):  python3 ges/add-moe-pdfs.py 2025 NUS.pdf NTU.pdf SMU.pdf SIT.pdf SUSS.pdf SUTD.pdf
(needs: pip install pdfplumber). Rows already in ges.csv for that year are replaced, so it can be run again.
The PDFs list 'Secured Employment', 'Currently Employed' and 'In Full-Time Permanent Employment'. 'Currently
Employed' has the same definition as the old 'overall employment rate' (full-time, part-time, temporary or
freelance work), so it goes in employment_rate_overall. When data.gov.sg adds the year, download its CSV instead."""
import csv, re, sys, pdfplumber
year, pdfs = sys.argv[1], sys.argv[2:]
UNI = {'NUS': 'National University of Singapore', 'NTU': 'Nanyang Technological University',
       'SMU': 'Singapore Management University', 'SIT': 'Singapore Institute of Technology',
       'SUSS': 'Singapore University of Social Sciences', 'SUTD': 'Singapore University of Technology and Design'}
HEADER = re.compile(r'^(Employment|Permanent|had/were|Salary|In Full-Time|Degree|Response Rate|Basic Monthly|Gross Monthly)', re.I)
VAL = re.compile(r'^(N\.A\.|\$[\d,]+|[\d.]+%)$')
def clean(name):
    name = re.sub(r'\s+', ' ', name.replace('\n', ' ')).strip()
    return re.sub(r'(?<=[A-Za-z)\*])\s?\d{1,2}$', '', name).strip()      # footnote numbers such as 'Laws7'
def num(v):
    if v == 'N.A.': return 'na'
    return v.replace('$', '').replace(',', '').replace('%', '')
out = []
for path in pdfs:
    with pdfplumber.open(path) as pdf:
        first = pdf.pages[0].extract_text() or ''
        short = next(k for k in UNI if re.search(r'\b%s: %s GES' % (k, year), first))
        school, last_degree = '', ''
        for page in pdf.pages:
            for table in page.extract_tables():
                for row in table:
                    cells = [c for c in row if c not in (None, '')]
                    if not cells: continue
                    vals = [c.strip() for c in cells[1:] if VAL.match(c.strip())]
                    if len(vals) == 10 and row[0]:
                        deg = clean(row[0])
                        if re.match(r'^Cum Laude and above', deg):   # SMU lists these under the degree above
                            deg = last_degree + ' - ' + deg
                        else:
                            last_degree = deg
                        resp, secured, current, ft, bmean, bmed, gmean, gmed, p25, p75 = vals
                        out.append([year, UNI[short], school, deg, num(current), num(ft), num(bmean), num(bmed), num(gmean), num(gmed), num(p25), num(p75)])
                    elif len(cells) == 1 and not VAL.match(cells[0].strip()) and not row[0]:
                        s = clean(cells[0])
                        if HEADER.match(s): continue                       # table heading repeated on a new page
                        school = '' if s.startswith('Bachelor of') else s  # SUTD groups by degree type, not school
        print(short, sum(1 for r in out if r[1] == UNI[short]), 'degrees')
rows = list(csv.reader(open('ges/ges.csv', encoding='utf-8-sig')))
head, body = rows[0], [r for r in rows[1:] if r[0] != year]
body += out
body.sort(key=lambda r: int(r[0]))
w = csv.writer(open('ges/ges.csv', 'w', encoding='utf-8', newline=''), lineterminator='\n')
w.writerow(head); w.writerows(body)
print('ges/ges.csv now has', len(body), 'rows;', len(out), 'for', year)

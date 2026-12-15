#!/usr/bin/env python3
"""Builds graduate-employment-survey.html from the Graduate Employment Survey data on data.gov.sg.
Each year, when MOE adds the new survey:
  1. Download the CSV from https://data.gov.sg/datasets/d_3c55210de27fcccda2ed0c63fdd2b352/view
     and save it over ges/ges.csv   (or run with --download to fetch it)
  2. From the repo root run:  python3 ges/build.py
The page template is ges/template.html; ges/ges.json is the same data for the ECG Chatbot; the data goes in where it says /*GES_DATA*/."""
import csv, json, re, sys, urllib.request
DS = 'd_3c55210de27fcccda2ed0c63fdd2b352'
if '--download' in sys.argv:
    r = json.load(urllib.request.urlopen(f'https://api-open.data.gov.sg/v1/public/api/datasets/{DS}/poll-download'))
    urllib.request.urlretrieve(r['data']['url'], 'ges/ges.csv')
rows = list(csv.DictReader(open('ges/ges.csv', encoding='utf-8-sig')))
SHORT = {'National University of Singapore': 'NUS', 'Nanyang Technological University': 'NTU',
         'Singapore Management University': 'SMU', 'Singapore Institute of Technology': 'SIT',
         'Singapore University of Technology and Design': 'SUTD', 'Singapore University of Social Sciences': 'SUSS'}
NUM = ['employment_rate_overall', 'employment_rate_ft_perm', 'basic_monthly_median',
       'gross_monthly_mean', 'gross_monthly_median', 'gross_mthly_25_percentile', 'gross_mthly_75_percentile']
def num(v):
    try: return float(v) if '.' in v else int(v)
    except ValueError: return None
schools, out = [], []
for r in rows:
    s = re.sub(r'\s*[\*\^#]+$', '', r['school'].strip())
    if s.upper() in ('N.A.', 'NA'): s = ''
    if s not in schools: schools.append(s)
    deg = r['degree'].strip()
    mark = re.search(r'[\*\^#]+$', deg)
    out.append([int(r['year']), SHORT.get(r['university'].strip(), r['university'].strip()), schools.index(s),
                re.sub(r'\s*[\*\^#]+$', '', deg), 1 if mark else 0] + [num(r[k]) for k in NUM])
data = json.dumps({'schools': schools, 'unis': SHORT, 'rows': out}, ensure_ascii=False, separators=(',', ':'))
open('ges/ges.json', 'w', encoding='utf-8').write(data)   # read by the ECG Chatbot
t = open('ges/template.html', encoding='utf-8').read()
open('graduate-employment-survey.html', 'w', encoding='utf-8').write(t.replace('/*GES_DATA*/', data.replace('</', '<\\/')))
print('built graduate-employment-survey.html:', len(out), 'rows,', min(o[0] for o in out), '-', max(o[0] for o in out))

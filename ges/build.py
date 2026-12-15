#!/usr/bin/env python3
"""Builds graduate-employment-survey.html from the Graduate Employment Survey data on data.gov.sg.
Each year, when MOE adds the new survey:
  1. Download the CSV from https://data.gov.sg/datasets/d_3c55210de27fcccda2ed0c63fdd2b352/view
     and save it over ges/ges.csv   (or run with --download to fetch it)
  2. From the repo root run:  python3 ges/build.py
The page template is ges/template.html; ges/ges.json is the same data for the ECG Chatbot; the data goes in where it says /*GES_DATA*/."""
import csv, html, json, re, sys, urllib.request
DS = 'd_3c55210de27fcccda2ed0c63fdd2b352'
if '--download' in sys.argv:
    r = json.load(urllib.request.urlopen(f'https://api-open.data.gov.sg/v1/public/api/datasets/{DS}/poll-download'))
    old = list(csv.reader(open('ges/ges.csv', encoding='utf-8-sig')))
    urllib.request.urlretrieve(r['data']['url'], 'ges/ges.csv')
    new = list(csv.reader(open('ges/ges.csv', encoding='utf-8-sig')))
    have = {row[0] for row in new[1:]}
    keep = [row for row in old[1:] if row[0] not in have]   # years added from MOE's PDFs that data.gov.sg does not have yet
    if keep:
        csv.writer(open('ges/ges.csv', 'a', encoding='utf-8', newline=''), lineterminator='\n').writerows(keep)
        print('kept', len(keep), 'rows for', sorted({row[0] for row in keep}), 'that data.gov.sg does not have yet')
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

# Build the survey into the Local Universities page (between GES-EMBED markers, so running this again updates it)
page = open('graduate-employment-survey.html', encoding='utf-8').read().replace('<html lang="en">', '<html lang="en" class="embed">', 1)
section = ('<!--GES-EMBED--><section aria-labelledby="ges-h" style="display:flex;flex-direction:column;gap:12px;margin-top:8px">'
  '<div style="display:flex;flex-direction:column;gap:6px">'
  '<h2 id="ges-h" style="font-family:\'Source Serif 4\',Georgia,serif;font-size:1.375rem;font-weight:700;margin:0;color:#241A15">Graduate Employment Survey</h2>'
  '<p style="font-family:\'Work Sans\',sans-serif;font-size:15px;line-height:1.55;color:#4A3A31;margin:0">How did fresh graduates of each degree at NUS, NTU, SMU, SIT, SUTD and SUSS do? '
  'See how many found jobs and what they were paid about six months after graduating. Tap a degree to see how it has changed over the years.</p></div>'
  '<iframe title="Graduate Employment Survey explorer" srcdoc="' + html.escape(page, quote=True) + '" '
  'style="width:100%;height:1600px;border:0;display:block;background:transparent"></iframe></section><!--/GES-EMBED-->')
LU = 'local-universities.html'
s2 = open(LU, encoding='utf-8').read()
m = re.search(r'(<script type="__bundler/template">)(.*?)(</script>)', s2, re.S)
t = json.loads(m.group(2))
if '<!--GES-EMBED-->' in t:
    t = re.sub(r'<!--GES-EMBED-->.*?<!--/GES-EMBED-->', lambda _: section, t, flags=re.S)
else:  # first run: put it where the course sharings section ends
    end = '</section>\n\n    <div style="display:flex;gap:16px;align-items:flex-start;flex-wrap:wrap;padding:20px 22px;margin:8px 0 24px;background:#FBEACB'
    assert t.count(end) == 1, 'could not find the place for the survey in ' + LU
    t = t.replace(end, '</section>\n\n    ' + section + '\n\n    ' + end[len('</section>\n\n    '):], 1)
enc = json.dumps(t, ensure_ascii=False).replace('</', '<\\u002F')
open(LU, 'w', encoding='utf-8').write(s2[:m.start(2)] + enc + s2[m.end(2):])
print('built the survey into', LU)

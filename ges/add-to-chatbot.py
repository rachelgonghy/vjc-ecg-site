#!/usr/bin/env python3
"""Adds the Graduate Employment Survey to the ECG Chatbot page.
Usage (from the repo root):  python3 ges/add-to-chatbot.py CHATBOT.html OUT.html
CHATBOT.html is the chatbot page as served on vjc-ecg-chatbot.pages.dev. The script adds the survey page to the
knowledge base and, when a student asks about jobs or pay, gives the model the survey figures (read live from
ges/ges.json on GitHub, so rebuilding the survey page also updates the chatbot) with links it must cite."""
import json, re, sys
src, out = sys.argv[1], sys.argv[2]
PAGE = 'https://sites.google.com/vjc.edu.sg/ecgvjc/university-applications/local-universities'  # the survey is built into this page
s = open(src, encoding='utf-8').read()
m = re.search(r'(<script type="__bundler/template">)(.*?)(</script>)', s, re.S)
t = json.loads(m.group(2))
if 'gesBlock' in t: sys.exit('already added')
def sub(old, new):
    global t
    assert t.count(old) == 1, 'not found once: ' + old[:60]
    t = t.replace(old, new)
# 1. knowledge base: list the page under Local Universities
local = '  - Local Universities: https://sites.google.com/vjc.edu.sg/ecgvjc/university-applications/local-universities\n'
sub(local, local.rstrip('\n') + ' (also has the Graduate Employment Survey explorer: employment rates and starting pay of fresh graduates for every degree at NUS, NTU, SMU, SIT, SUTD and SUSS, from 2013 to the latest survey)\n')
# 2. direct, specific answers with a single link (applies to every answer)
sub('const SYSTEM_PROMPT = `', 'const SYSTEM_PROMPT = `DIRECT ANSWERS: Answer the question in your first sentence, using the specific facts in the data (names, dates, figures, programmes, degrees) instead of telling the student to go and look at a page. When a student asks for ideas or options, name the specific ones that fit their situation (actual programmes, scholarships, degrees, opportunities or figures) with a short reason for each, not general advice. Include at most ONE link in an answer: the single most relevant page. Never send the student to several pages.\n\n')
sub('Keep answers short: 2-4 sentences, then the links.', 'Keep answers short: 2-4 sentences, then the one link.')
# 3. survey figures for questions about jobs and pay
JS = r"""
// Graduate Employment Survey (MOE, via data.gov.sg). Data: ges/ges.json in the vjc-ecg-site GitHub repo.
// the site's own copy first (same place as this page, so school networks that block GitHub's raw files still get it), then GitHub
const GES_DATA_URLS = ['https://rachelgonghy.github.io/vjc-ecg-site/ges/ges.json', 'https://raw.githubusercontent.com/rachelgonghy/vjc-ecg-site/main/ges/ges.json'];
const GES_PAGE = '__PAGE__';
const GES_SOURCE = 'https://data.gov.sg/datasets/d_3c55210de27fcccda2ed0c63fdd2b352/view';
const GES_LOCAL = 'https://sites.google.com/vjc.edu.sg/ecgvjc/university-applications/local-universities';
const GES_TOPIC = /(salar|\bpay\b|\bpaid\b|earn|income|wage|employ|\bjobs?\b|prospect|\bges\b|graduate employment|starting)/i;
const GES_STOP = new Set('how much what which who does did do the and for of in at is are a an to graduates graduate grads grad earn earns earning salary salaries pay paid employment employed employability job jobs rate rates starting start average median mean after degree degrees course courses university universities uni unis with from that this they get got best highest lowest top more most than year years survey ges prospects prospect income wage wages can will would about any me my i you your is it be compare vs versus between local singapore fresh like want good idea ideas interested interest study studying studies options option recommend suggest should could field fields subject subjects'.split(' '));
const GES_UNIS = ['nus', 'ntu', 'smu', 'sit', 'sutd', 'suss'];
let _gesPromise = null;
async function fetchGES() {
  for (const url of GES_DATA_URLS) {
    try { const r = await fetch(url, { cache: 'no-cache' }); if (r.ok) { const d = await r.json(); if (d && Array.isArray(d.rows)) return d; } } catch (e) {}
  }
  return null;
}
function loadGES() {
  if (!_gesPromise) _gesPromise = fetchGES().then(d => { if (!d) _gesPromise = null; return d; });   // try again next question if it failed
  return _gesPromise;
}
async function gesBlock(question) {
  const q = String(question || '').toLowerCase();
  if (!GES_TOPIC.test(q)) return '';
  const head = 'GRADUATE EMPLOYMENT SURVEY (Ministry of Education; fresh graduates surveyed about six months after their final exams).\n' +
    'Use the latest survey year listed below unless the student names another year or asks about trends. When you use these figures: answer straight away with the actual numbers (for example "NUS Computer Science graduates in the 2024 survey had a median gross pay of $6,500 a month, and 89.1% were employed"); name the survey and year in your sentence (e.g. "MOE Graduate Employment Survey 2024"); if several listed degrees match (for example at different universities), give each one briefly; give figures exactly as listed and never estimate, average or invent one (say so if a degree is not listed); ' +
    'when comparing, or when the student asks for ideas or options (e.g. "I like biology, what can I study?"), recommend 2-4 specific degrees from the figures below that fit their interest, each with its university, median pay and employment rate, and a few words on why it fits; do not give general advice or point to other pages instead. Give ONE link only, at the end: [Graduate Employment Survey on Local Universities](' + GES_PAGE + '). ' +
    'Where it helps, remind them that pay is only one thing to weigh when choosing a course.\n';
  const d = await loadGES();
  if (!d || !Array.isArray(d.rows)) return head + 'The survey figures could not be loaded just now, so do not quote any numbers: send the student to the Graduate Employment Survey page.';
  const rows = d.rows.map(r => ({ year: r[0], uni: r[1], school: d.schools[r[2]] || '', degree: r[3], emp: r[5], ft: r[6], pay: r[9], p25: r[10], p75: r[11] }));
  const years = [...new Set(rows.map(r => r.year))].sort((a, b) => b - a);
  const asked = (q.match(/\b20\d\d\b/g) || []).map(Number).filter(y => years.includes(y));
  const year = asked.length ? asked[0] : years[0];
  const unis = GES_UNIS.filter(u => new RegExp('\\b' + u + '\\b').test(q)).map(u => u.toUpperCase());
  // match on word stems so 'biology' finds 'Biological Sciences' and 'engineer' finds 'Engineering'
  const words = q.split(/[^a-z0-9]+/).filter(w => w.length > 2 && !GES_STOP.has(w) && !GES_UNIS.includes(w) && !/^20\d\d$/.test(w)).map(w => w.length > 6 ? w.slice(0, 6) : w.length > 4 ? w.slice(0, w.length - 1) : w);
  const v = (x, f) => x == null ? 'na' : f(x);
  const money = x => '$' + x.toLocaleString('en-SG');
  const line = r => [r.year, r.uni, r.degree, r.school || '-', v(r.emp, x => x + '%'), v(r.ft, x => x + '%'), v(r.pay, money), (r.p25 == null || r.p75 == null) ? 'na' : money(r.p25) + '-' + money(r.p75)].join(' | ');
  let out = head + 'Columns: year | university | degree | school | employed overall | employed full-time permanent | median gross monthly pay | 25th-75th percentile gross monthly pay. Surveys available: ' + years[years.length - 1] + ' to ' + years[0] + '.\n';
  // degrees the question names: their figures for every year, so trends can be described
  const key = r => r.uni + '|' + r.degree.toLowerCase();
  const hits = new Map();
  if (words.length) for (const r of rows) {
    if (unis.length && !unis.includes(r.uni)) continue;
    const deg = r.degree.toLowerCase(), sch = r.school.toLowerCase();
    const score = words.reduce((n, w) => n + (deg.includes(w) ? 3 : sch.includes(w) ? 1 : 0), 0);   // the degree's own name counts most
    if (score) hits.set(key(r), Math.max(score, hits.get(key(r)) || 0));
  }
  const best = Math.max(0, ...hits.values());
  const top = [...hits.entries()].filter(e => e[1] >= best - 1 && e[1] >= 3).sort((a, b) => b[1] - a[1]).slice(0, 12).map(e => e[0]);
  if (top.length) {
    const now = rows.filter(r => r.year === year && top.includes(key(r)));
    if (now.length) out += '\nDegrees matching the question, ' + year + ' survey (USE THESE FIRST; mention every one):\n' + now.map(line).join('\n') + '\n';
    const before = rows.filter(r => r.year < year && top.includes(key(r)));
    if (before.length) out += '\nEarlier years of matching degrees (only for questions about trends or if a degree has no ' + year + ' figures; always say the year):\n' +
      before.sort((a, b) => a.uni.localeCompare(b.uni) || a.degree.localeCompare(b.degree) || a.year - b.year).map(line).join('\n') + '\n';
  }
  out += '\nAll degrees' + (unis.length ? ' at ' + unis.join(', ') : '') + ', ' + year + ' survey:\n';
  out += rows.filter(r => r.year === year && (!unis.length || unis.includes(r.uni))).map(line).join('\n');
  return out;
}

const CHAT_ENDPOINT"""
sub('\nconst CHAT_ENDPOINT', JS.replace('__PAGE__', PAGE))
sub("    return live ? SYSTEM_PROMPT", "    let ges = '';\n    try { ges = await gesBlock(question); } catch (e) {}\n    const base = live ? SYSTEM_PROMPT")
sub("+ live : SYSTEM_PROMPT;\n", "+ live : SYSTEM_PROMPT;\n    return ges ? base + '\\n\\n' + ges : base;\n")
enc = json.dumps(t, ensure_ascii=False).replace('</', '<\\u002F')
open(out, 'w', encoding='utf-8').write(s[:m.start(2)] + enc + s[m.end(2):])
print('wrote', out)

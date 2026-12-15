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
const GES_TOPIC = /(salar|\bpays?\b|\bpaying\b|\bpaid\b|earn|income|wage|employ|\bjobs?\b|prospect|\bges\b|graduate employment|starting)/i;
const GES_STOP = new Set('how much what which who does did do the and for of in at is are a an to graduates graduate grads grad earn earns earning salary salaries pay paid employment employed employability job jobs rate rates starting start average median mean after degree degrees course courses university universities uni unis with from that this they get got best highest lowest top more most than year years survey ges prospects prospect income wage wages can will would about any me my i you your is it be compare vs versus between local singapore fresh like want good idea ideas interested interest study studying studies options option recommend suggest should could field fields subject subjects have has had give show list tell know there their them these those were was been being much many which what when where who whom why does how get gets'.split(' '));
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

// Survey questions with a clear answer (figures for named degrees, rankings, trends) are answered here,
// straight from the data, without the AI: instant, exact and free. Open questions ("any ideas?") still go to the AI.
const GES_OPEN = /\b(ideas?|should i|recommend|suggest|what can i|which course|interested|i like|i love|i enjoy|passion|options?|advice|help me choose)\b/i;
const GES_RANK = /\b(highest|top|best|most|lowest|least|worst)\b/i;
const GES_TREND = /\b(trend|changed?|changes|over the years|past years|history|increas\w*|decreas\w*|grow\w*|fall\w*|risen|rise)\b/i;
async function gesDirect(question) {
  const q = String(question || '').toLowerCase();
  if (!GES_TOPIC.test(q) || GES_OPEN.test(q)) return null;
  const d = await loadGES();
  if (!d || !Array.isArray(d.rows)) return null;
  const rows = d.rows.map(r => ({ year: r[0], uni: r[1], school: d.schools[r[2]] || '', degree: r[3], emp: r[5], ft: r[6], pay: r[9], p25: r[10], p75: r[11] }));
  const years = [...new Set(rows.map(r => r.year))].sort((a, b) => b - a);
  const asked = (q.match(/\b20\d\d\b/g) || []).map(Number).filter(y => years.includes(y));
  const year = asked.length ? asked[0] : years[0];
  const unis = GES_UNIS.filter(u => new RegExp('\\b' + u + '\\b').test(q)).map(u => u.toUpperCase());
  const words = q.split(/[^a-z0-9]+/).filter(w => w.length > 2 && !GES_STOP.has(w) && !GES_UNIS.includes(w) && !/^20\d\d$/.test(w))
    .filter(w => !/^(highest|lowest|top|best|most|least|worst|trend|changed?|changes|history|over|past|increas\w*|decreas\w*|grow\w*|fall\w*|risen|rise|high|low|pays?|paying|much|rates?|employment|employed)$/.test(w));
  const fullWords = words.slice();
  words.forEach((w, i) => { words[i] = w.length > 6 ? w.slice(0, 6) : w.length > 4 ? w.slice(0, w.length - 1) : w; });
  const key = r => r.uni + '|' + r.degree.toLowerCase();
  const hits = new Map();
  if (words.length) for (const r of rows) {
    if (unis.length && !unis.includes(r.uni)) continue;
    const deg = r.degree.toLowerCase(), sch = r.school.toLowerCase(), degWords = deg.split(/[^a-z]+/);
    const score = words.reduce((n, w, i) => n + (deg.includes(w) ? 3 + (degWords.includes(fullWords[i]) ? 1 : 0) : sch.includes(w) ? 1 : 0), 0);
    if (score) hits.set(key(r), Math.max(score, hits.get(key(r)) || 0));
  }
  const best = Math.max(0, ...hits.values());
  const top = [...hits.entries()].filter(e => e[1] === best && e[1] >= 3).map(e => e[0]);
  if (words.length && !top.length) return null;            // asked about something the survey does not list: let the AI explain
  const money = x => '$' + x.toLocaleString('en-SG');
  const name = r => r.uni + ' ' + r.degree;
  const fig = r => r.pay == null
    ? (r.emp == null ? 'no figures published (too few graduates answered)' : r.emp + '% employed, ' + (r.ft == null ? '' : r.ft + '% in full-time permanent jobs; ') + 'no pay figures published (too few graduates in full-time jobs answered)')
    : 'median gross pay ' + money(r.pay) + ' a month' + (r.p25 != null && r.p75 != null ? ' (middle half: ' + money(r.p25) + ' to ' + money(r.p75) + ')' : '') + ', ' + r.emp + '% employed, ' + r.ft + '% in full-time permanent jobs';
  const short = r => {
    const inner = r.degree.match(/\(([^)]+)\)/);
    let n = inner && !/^hons$/i.test(inner[1]) ? inner[1] : r.degree.replace(/^Bachelor of \w+( with Honours)?( in)? ?/i, '').replace(/ and Bachelor of .*$/i, '');
    if (/^Bachelor of Medicine/i.test(r.degree)) n = 'Medicine';
    n = n.replace(/\s*-\s*Cum Laude.*$/i, '').trim() || r.degree;
    return r.uni + ' ' + (n === r.degree ? n : n.replace(/^(Science|Arts|Engineering)$/i, r.degree));
  };
  const link = '\n\n[Graduate Employment Survey on Local Universities](' + GES_PAGE + ')';
  let text, sugs;
  if (GES_TREND.test(q) && top.length) {
    const picks = top.slice(0, 3);
    text = 'From the MOE Graduate Employment Survey, median gross monthly pay and employment rate by year:\n' + picks.map(k => {
      const h = rows.filter(r => key(r) === k && r.pay != null).sort((a, b) => a.year - b.year);
      if (!h.length) return '';
      return '\n' + name(h[0]) + ':\n' + h.map(r => r.year + ': ' + money(r.pay) + ', ' + r.emp + '% employed').join('\n');
    }).join('\n') + '\n\nIf a degree was renamed, earlier years may be listed under its old name.';
    const r0 = rows.find(r => key(r) === picks[0]);
    sugs = ['What do ' + short(r0) + ' graduates earn now?', 'Which ' + r0.uni + ' degrees pay the most?', 'Which degrees have the highest employment rate?'];
  } else if (GES_RANK.test(q)) {
    const byEmp = /employ|jobs?\b/.test(q) && !/pay|paid|salar|earn|income|wage/.test(q);
    const low = /\b(lowest|least|worst)\b/.test(q);
    let pool = rows.filter(r => r.year === year && (!unis.length || unis.includes(r.uni)) && (!top.length || top.includes(key(r))) && r[byEmp ? 'emp' : 'pay'] != null);
    pool.sort((a, b) => (low ? 1 : -1) * ((byEmp ? a.emp - b.emp : a.pay - b.pay) || (byEmp ? a.pay - b.pay : a.emp - b.emp)));
    pool = pool.slice(0, 5);
    if (!pool.length) return null;
    text = (low ? 'Lowest' : 'Highest') + ' ' + (byEmp ? 'employment rates' : 'median starting pay') + (unis.length ? ' at ' + unis.join(' and ') : '') + ' in the MOE Graduate Employment Survey ' + year + ':\n' +
      pool.map((r, i) => (i + 1) + '. ' + name(r) + ': ' + fig(r)).join('\n');
    sugs = ['How has ' + short(pool[0]) + ' pay changed over the years?', (unis.length ? 'Which ' + unis[0] + ' degrees have the highest employment rate?' : 'Which NUS degrees pay the most?'), (/lowest|least|worst/.test(q) ? 'Which degrees have the highest starting pay?' : 'Which degrees have the lowest starting pay?')];
  } else if (top.length) {
    const now = rows.filter(r => r.year === year && top.includes(key(r)));
    if (!now.length) return null;
    text = 'From the MOE Graduate Employment Survey ' + year + ' (fresh graduates, about six months after their final exams):\n' + now.slice(0, 8).map(r => name(r) + ': ' + fig(r) + '.').join('\n');
    sugs = ['How has ' + short(now[0]) + ' pay changed over the years?', 'Which ' + now[0].uni + ' degrees pay the most?', 'How do I book a session with Ms Rachel?'];
  } else return null;
  return text + link + '\nSUGGESTIONS: ' + sugs.join(' | ');
}

const CHAT_ENDPOINT"""
sub('\nconst CHAT_ENDPOINT', JS.replace('__PAGE__', PAGE))

sub("  async ask(history) {\n", "  async ask(history) {\n    try { const direct = await gesDirect((history.filter(m => m.role === 'user').slice(-1)[0] || {}).content); if (direct) return direct; } catch (e) {}\n")
sub("    return live ? SYSTEM_PROMPT", "    let ges = '';\n    try { ges = await gesBlock(question); } catch (e) {}\n    const base = live ? SYSTEM_PROMPT")
sub("+ live : SYSTEM_PROMPT;\n", "+ live : SYSTEM_PROMPT;\n    return ges ? base + '\\n\\n' + ges : base;\n")

# 5. send only the site pages that match the question (faster, cheaper, more focused answers)
sub('const LIVE_TOTAL = 90000;', 'const LIVE_TOTAL = 40000;')
sub('const LIVE_PER_SOURCE = 30000;', 'const LIVE_PER_SOURCE = 15000;')
sub("if (!out) out = p.text.slice(0, LIVE_TOTAL); continue; }", "if (!out) { out = p.text.slice(0, LIVE_TOTAL); used = out.length; } continue; }")

# 6. show what it is doing, then stream the answer word by word
sub('''<sc-if value="{{ slow }}" hint-placeholder-val="{{ false }}">
            <div style="align-self:flex-start; font-size:13px; color:var(--color-text-muted,#7A6A5E); padding:0 4px;">Still looking that up…</div>''', '''<sc-if value="{{ hasStatus }}" hint-placeholder-val="{{ false }}">
            <div style="align-self:flex-start; max-width:85%; background:var(--color-bg,#FBF7EF); border:1px solid var(--color-border,#E7DBBE); border-radius:14px 14px 14px 4px; padding:10px 14px; font-size:13px; color:var(--color-text-muted,#7A6A5E);">
              <div style="display:flex; align-items:center; gap:8px; font-weight:700; color:var(--color-brand-primary,#8C151B); margin-bottom:6px;"><span style="width:8px;height:8px;border-radius:50%;background:var(--color-brand-primary,#8C151B);animation:ecgPulse 1.1s infinite;"></span>ECG Assistant is working</div>
              <sc-for list="{{ steps }}" as="st" hint-placeholder-count="2">
                <div style="display:flex; gap:8px; line-height:1.55;">
                  <span style="width:14px; flex:none; text-align:center;"><sc-if value="{{ st.done }}" hint-placeholder-val="{{ true }}"><span style="color:#2E7D4F; font-weight:700;">✓</span></sc-if><sc-if value="{{ st.active }}" hint-placeholder-val="{{ false }}"><span style="color:var(--color-brand-primary,#8C151B); animation:ecgPulse 1.1s infinite;">●</span></sc-if></span>
                  <span>{{ st.text }}</span>
                </div>
              </sc-for>
            </div>''')
sub("      slow: Boolean(this.state.loading && this.state.slow),", "      slow: false,\n      hasStatus: Boolean(this.state.loading && (this.state.steps || []).length && !this.state.streamText),\n      steps: (this.state.steps || []).map(x => ({ text: x.text, done: x.done, active: !x.done })),")
sub("      loading: this.state.loading,\n", "      loading: Boolean(this.state.loading && !this.state.streamText && !(this.state.steps || []).length),\n")
sub("const messages = this.state.messages.map((m, i) => {", "const messages = (this.state.streamText ? [...this.state.messages, { role: 'assistant', text: this.state.streamText }] : this.state.messages).map((m, i) => {")
sub("loading: true, slow: false }));", "loading: true, slow: false, steps: [{ text: 'Reading your question', done: false }], streamText: '' }));")
sub("this._slowTimer = setTimeout(() => { if (this.state.loading) this.setState({ slow: true }); }, 4000);", "this._slowTimer = setTimeout(() => { if (this.state.loading && !this.state.streamText) this.setState(s => ({ steps: (s.steps || []).map((x, i, a) => i === a.length - 1 && !x.done ? { ...x, text: x.text + ' (detailed answers can take up to 20 seconds)' } : x) })); }, 14000);")
sub("loading: false, lastFailedQuestion: null }));", "loading: false, lastFailedQuestion: null, steps: [], streamText: '' }));")
sub("loading: false, lastFailedQuestion: q }));", "loading: false, lastFailedQuestion: q, steps: [], streamText: '' }));")
sub("""    try { live = pickLive(await this._livePromise, question); } catch (e) {}""", """    this.step('Opening the ECG site pages');
    try { live = pickLive(await this._livePromise, question); } catch (e) {}
    const found = [...live.matchAll(/^### (.+?) \\(page:/gm)].map(m => m[1].replace(/ \\(.*\\)$/, '')).filter((n, i, a) => a.indexOf(n) === i).slice(0, 3);""")
sub("""    try { ges = await gesBlock(question); } catch (e) {}""", """    try { ges = await gesBlock(question); } catch (e) {}
    if (ges) found.unshift('Graduate Employment Survey');
    if (found.length) this.step('Checking ' + found.join(', '));
    this.step('Writing your answer');""")
sub("messages: history }),\n          signal", "messages: history, stream: true }),\n          signal")
sub("      const raw = await res.text();", """      if (res.ok && /event-stream/.test(res.headers.get('content-type') || '')) {
        const streamed = await this.readStream(res);
        if (streamed.trim()) return streamed;
        throw new Error('empty answer');
      }
      const raw = await res.text();""")
sub("  async send(text) {", """  step(text) {
    this.setState(s => ({ steps: [...(s.steps || []).map(x => ({ ...x, done: true })), { text, done: false }] }));
  }

  async readStream(res) {
    const reader = res.body.getReader();
    const dec = new TextDecoder();
    let buf = '', text = '';
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      buf += dec.decode(value, { stream: true });
      let i;
      while ((i = buf.indexOf('\\n')) >= 0) {
        const line = buf.slice(0, i).trim();
        buf = buf.slice(i + 1);
        if (!line.startsWith('data:')) continue;
        const data = line.slice(5).trim();
        if (!data || data === '[DONE]') continue;
        try {
          const j = JSON.parse(data);
          const piece = typeof j.response === 'string' ? j.response : (j.choices && j.choices[0] && j.choices[0].delta && j.choices[0].delta.content) || '';
          if (piece) {
            text += piece;
            this.setState({ streamText: text.split(/\\n?SUGGESTIONS:/)[0] });
            this.scrollToBottom();
          }
        } catch (e) {}
      }
    }
    return text;
  }

  async send(text) {""")
sub("""  let out = '', used = 0;
  for (const { p } of scored) {""", """  let out = '', used = 0;
  const best = scored.length ? scored[0].score : 0;
  for (const { p, score } of scored) {
    if (out && score < Math.max(2, best / 3)) break;""")

enc = json.dumps(t, ensure_ascii=False).replace('</', '<\\u002F')
open(out, 'w', encoding='utf-8').write(s[:m.start(2)] + enc + s[m.end(2):])
print('wrote', out)

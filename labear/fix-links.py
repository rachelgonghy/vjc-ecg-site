#!/usr/bin/env python3
"""Points every built-in ECG Google Sites link at its current address, in all pages.
Pages are bundles: links live in the JSON 'template' and in gzip+base64 'manifest' entries
(including the backup sitemap list in the link-sync script), so both are rewritten.
Edit RENAMES when a Google Sites page address changes, then run from the repo root:
    python3 labear/fix-links.py
Also update the 'ECG Sitemap (Linked to Website)' sheet: live pages take their links from it."""
import base64, glob, gzip, json, re
SITE = 'sites.google.com/vjc.edu.sg/ecgvjc/'
RENAMES = {'scholarships-and-interviews': 'scholarships-interviews'}  # old section path -> new
tpat = re.compile(r'(<script type="__bundler/template">)(.*?)(</script>)', re.S)
mpat = re.compile(r'(<script type="__bundler/manifest">)(.*?)(</script>)', re.S)
def rewrite(text):
    for old, new in RENAMES.items():
        text = text.replace(SITE + old, SITE + new)          # full addresses
        if '__ecgSiteLinks' in text:                          # backup list + alias table in the link-sync script
            text = text.replace("'" + old, "'" + new)
            alias = "'%s': '%s'," % (old, new)
            if alias not in text:
                text = text.replace("var ALIAS = {", "var ALIAS = {\n    " + alias, 1)
    return text
total = 0
for f in sorted(glob.glob('*.html')):
    s = open(f, encoding='utf-8').read(); orig = s
    m = tpat.search(s)
    if m:
        t = json.loads(m.group(2)); t2 = rewrite(t)
        if t2 != t: s = s[:m.start(2)] + json.dumps(t2, ensure_ascii=False).replace('</', '<\\u002F') + s[m.end(2):]
    m = mpat.search(s)
    if m:
        man = json.loads(m.group(2)); changed = False
        for v in man.values():
            raw = base64.b64decode(v['data']); d = gzip.decompress(raw) if v.get('compressed') else raw
            try: x = d.decode('utf-8')
            except UnicodeDecodeError: continue
            y = rewrite(x)
            if y != x:
                b = y.encode('utf-8'); b = gzip.compress(b, mtime=0) if v.get('compressed') else b
                v['data'] = base64.b64encode(b).decode('ascii'); changed = True
        if changed: s = s[:m.start(2)] + json.dumps(man, separators=(',', ':')).replace('</', '<\\u002F') + s[m.end(2):]
    if s != orig: open(f, 'w', encoding='utf-8').write(s); total += 1
print('updated links in', total, 'pages')

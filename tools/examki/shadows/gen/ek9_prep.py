import os
_REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
_OUT = os.path.join(_REPO, 'data', 'examki', 'shadows')
import re, json, sys
SKIPPAT = re.compile(r"DO NOT WRITE|D O N O T|PMT|Turn over|^\s*\*?P\d{5}|Question \d+ continued|^\s*_{5,}|^\s*\d{1,2}\s*$|TOTAL FOR|^\s*[■□▪]+\s*$|DO NOT|Leave\s*$|blank\s*$|Pearson Education|^\s*Q:")
def clean(txt):
    out = []
    for l in txt.split('\n'):
        if not l.strip() or SKIPPAT.search(l): continue
        out.append(re.sub(r'\s{3,}', '   ', l.rstrip()))
    return '\n'.join(out)
def units(pid):
    d = json.load(open(os.path.join(_REPO, 'data', 'packs', 'maths', f'{pid}.json')))
    return '\n'.join(f"{q['question_id'][len(pid)+1:]} parts={q['provenance'].get('original_parts')} marks={q['marks']} :: {q['preview_text']}" for q in d['questions'])
def er(txt):
    keep = []
    for para in re.split(r'\n\s*\n', txt):
        p = ' '.join(para.split())
        if re.search(r'^(Question|Q)\s*\d', p) or re.search(r'common|error|mistake|many candidates|often|failed to|forgot|incorrect|lost', p, re.I):
            keep.append(p[:400])
    return '\n'.join(keep)
if __name__ == '__main__':
    pid, q, ms, e = sys.argv[1:5]
    s = "=== UNITS\n" + units(pid) + "\n=== QUESTION PAPER\n" + clean(open(q).read())
    s += "\n=== MARK SCHEME\n" + clean(open(ms).read())
    if e != '-': s += "\n=== EXAMINER REPORT (filtered)\n" + er(open(e).read())
    open(f'/tmp/ek/txt/{pid}.txt', 'w').write(s); print(pid, len(s))

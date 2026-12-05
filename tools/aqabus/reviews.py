#!/usr/bin/env python3
"""AQA GCSE Business 8132 model review: draft line sheets, then compile them.

  reviews.py draft RESEARCH     -> RESEARCH/review-src/<PAPER>.txt (keyword draft, for the reviewer to correct)
  reviews.py compile RESEARCH   -> RESEARCH/reviews/<PAPER>.json

One line per publishable unit (# starts a comment):

    label | primary codes [; prerequisite codes] | e/m/h | summary | difficulty basis

Codes are leaf ids without the AQA_GCSE_BUS_ prefix (REAL_3.1.4, HR_3.4.3, FIN_3.6.3 ...). Rules checked
here: Paper 1 assesses 3.1 to 3.4 and Paper 2 assesses 3.1, 3.2, 3.5 and 3.6 (specification), so a primary
code outside its paper's sections is refused. The draft's codes come from keywords in the question wording
only; every line was then read and corrected by the reviewer (a model, never a teacher).
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
REPO = HERE.parents[1]
PREFIX = 'AQA_GCSE_BUS_'
DIFF = {'e': 'easy', 'm': 'medium', 'h': 'hard'}
ROUTE = {'P1': ('REAL_', 'INFL_', 'OPS_', 'HR_', 'FIN_3.6.3'),   # costs and calculations appear on both papers
         'P2': ('REAL_', 'INFL_', 'MKT_', 'FIN_')}
ROUTES = {'P1': ('P1', None, 'Paper 1: operations and HRM'), 'P2': ('P2', None, 'Paper 2: marketing and finance')}
NOT_IMPORTED = {}
KEYWORDS = [   # first match wins, so narrower wording comes first
    ('FIN_3.6.2', r'cash ?flow|net cash|opening balance|closing balance|cash inflow|cash outflow'),
    ('FIN_3.6.4', r'income statement|statement of financial position|profit margin|average rate of return|\bARR\b|ratio|performance of'),
    ('FIN_3.6.3', r'break[- ]?even|gross profit|net profit|revenue|fixed cost|variable cost|total cost|interest|calculate|profit'),
    ('FIN_3.6.1', r'source of finance|sources of finance|loan|overdraft|share capital|retained profit|crowd|venture capital|finance'),
    ('MKT_3.5.2', r'segment'),
    ('MKT_3.5.3', r'market research|primary research|secondary research|questionnaire|survey|focus group|sample'),
    ('MKT_3.5.4', r'price|pricing|promotion|advertis|product life ?cycle|extension strateg|boston|place|distribution|channel|marketing mix|brand|e-commerce|social media'),
    ('MKT_3.5.1', r'customer needs|customer wants|market share|marketing'),
    ('HR_3.4.4', r'training|induction|performance appraisal|appraisal'),
    ('HR_3.4.3', r'motivat|financial (?:method|incentive)|non-financial|commission|bonus|piece rate|job rotation|job enrichment|retention|labour turnover'),
    ('HR_3.4.2', r'recruit|selection|interview|job description|person specification|contract|part-time|full-time|zero hour|applicant'),
    ('HR_3.4.1', r'organisational structure|span of control|chain of command|hierarch|delayer|centrali|decentrali|communication|flat|tall|management style|delegat'),
    ('OPS_3.3.4', r'customer service|after-sales|customer satisfaction|product knowledge'),
    ('OPS_3.3.3', r'quality'),
    ('OPS_3.3.2', r'procure|supplier|stock|inventor|just in time|\bJIT\b|logistic|supply chain'),
    ('OPS_3.3.1', r'production|job production|flow production|batch|lean|automat|technology in production|productivity|efficien'),
    ('INFL_3.2.5', r'legislation|law|minimum wage|health and safety|discriminat|consumer law|employment law'),
    ('INFL_3.2.4', r'global|export|import|exchange rate|multinational|overseas|international'),
    ('INFL_3.2.3', r'interest rate|unemployment|economic|recession|inflation|consumer spending'),
    ('INFL_3.2.2', r'ethic|environment|sustainab|fair trade|pollution'),
    ('INFL_3.2.6', r'competit'),
    ('INFL_3.2.1', r'technolog|digital|online|website'),
    ('REAL_3.1.7', r'expan|growth|merger|takeover|franchis|economies of scale|diseconomies|organic'),
    ('REAL_3.1.6', r'business plan'),
    ('REAL_3.1.5', r'locat'),
    ('REAL_3.1.4', r'stakeholder|shareholder'),
    ('REAL_3.1.3', r'aim|objective'),
    ('REAL_3.1.2', r'sole trader|partnership|private limited|public limited|\bltd\b|\bplc\b|limited liability|ownership|not-for-profit|unlimited'),
    ('REAL_3.1.1', r'entrepreneur|enterprise|factors of production|risk|reward|goods|service|need|want'),
]
COMMAND = re.compile(r'\b(Evaluate|Justify|Recommend|Analyse|Explain|Calculate|Identify|State|Define|Describe|Which|What|Using|Complete|Draw|Give|Discuss|Assess)\b')


def route_of(paper, unit):
    return ROUTES['P' + paper['assessment_paper']]


def leaf_id(code):
    return PREFIX + code


def papers():
    inv = json.loads((REPO / 'data/imports/aqabus/inventory/8132-inventory.json').read_text())
    return {p['paper_id']: p for p in inv['papers'] if p['paper_id'] not in NOT_IMPORTED}


def prompt_of(text):
    """The question wording: the sentences after the last case paragraph, before the tariff."""
    lines = [re.sub(r'^\d \d(?: \. \d+)?\s*', '', l).strip() for l in text.split('[')[0].strip().split('\n')]
    lines = [l for l in lines if l]
    start = max(0, len(lines) - 3)
    for k in range(len(lines) - 1, -1, -1):
        if COMMAND.search(lines[k]) and (k == 0 or lines[k - 1].rstrip().endswith(('.', '?', ':')) or COMMAND.match(lines[k])):
            start = k
            break
    while start > 0 and re.match(r'(Give reasons|Give your answer|State the|Show (?:all )?(?:your )?workings|You should|Use evidence|Use your answer|In your answer)', lines[start]):
        start -= 1   # "Give reasons for your answer." belongs with the sentence before it
        while start > 0 and not lines[start - 1].rstrip().endswith(('.', '?', ':')):
            start -= 1
    return ' '.join(lines[start:])[:240]


def draft(research):
    from resolve import resolve
    out_dir = research / 'review-src'
    out_dir.mkdir(parents=True, exist_ok=True)
    for pid, paper in papers().items():
        cand = json.loads((research / 'candidates' / f'{pid}.json').read_text())
        res = resolve(cand, None, {})
        allowed = ROUTE['P' + paper['assessment_paper']]
        lines = [f"# {pid} · {paper['max_marks']} marks"]
        for u in cand['units']:
            if res[u['label']]['removed'] or res[u['label']]['text_removed']:
                continue
            prompt = prompt_of(u['text'])
            code = next((c for c, rx in KEYWORDS if c.startswith(allowed) and re.search(rx, prompt, re.I)), None)
            if not code:
                code = next((c for c, rx in KEYWORDS if c.startswith(allowed) and re.search(rx, u['text'], re.I)), '??')
            m = u['marks']
            cmd = (COMMAND.search(prompt) or [None, 'Which'])[0] if COMMAND.search(prompt) else 'Question'
            d = 'e' if m <= 2 else ('m' if m <= 6 else 'h')
            basis = f'{m} mark{"s" if m > 1 else ""}; command "{cmd}"' + ('; multiple choice' if m == 1 and re.search(r'\nA ', u['text']) else '')
            lines.append(f"{u['label']} | {code} | {d} | {prompt.replace('|', '/')} | {basis}")
        (out_dir / f'{pid}.txt').write_text('\n'.join(lines) + '\n')
        print(pid, len(lines) - 1)


def compile_(research):
    spec = json.loads((REPO / 'data/specs/AQA_GCSE_BUS_8132.json').read_text())
    leaves = {p['id'] for s in spec['sections'] for t in s['topics'] for p in t['points']}
    for pid, paper in papers().items():
        cand = json.loads((research / 'candidates' / f'{pid}.json').read_text())
        allowed = ROUTE['P' + paper['assessment_paper']]
        units = []
        for line in (research / 'review-src' / f'{pid}.txt').read_text().splitlines():
            if not line.strip() or line.startswith('#'):
                continue
            label, codes, d, summary, basis = [x.strip() for x in line.split('|')]
            prim, _, pre = codes.partition(';')
            prim = [c.strip() for c in prim.split(',') if c.strip()]
            pre = [c.strip() for c in pre.split(',') if c.strip()]
            for c in prim + pre:
                if leaf_id(c) not in leaves:
                    raise SystemExit(f'{pid} {label}: unknown code {c}')
            for c in prim:
                if not c.startswith(allowed):
                    raise SystemExit(f'{pid} {label}: {c} is not assessed on this paper')
            units.append({'label': label, 'sections': prim, 'prerequisites': pre, 'difficulty': DIFF[d],
                          'summary': summary, 'difficulty_basis': basis})
        out = {'paper_id': pid, 'reviewer_type': 'model', 'source_sha256': cand['source_sha256'], 'units': units}
        (research / 'reviews').mkdir(parents=True, exist_ok=True)
        (research / 'reviews' / f'{pid}.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
        print(pid, len(units))


if __name__ == '__main__':
    {'draft': draft, 'compile': compile_}[sys.argv[1]](Path(sys.argv[2]).resolve())

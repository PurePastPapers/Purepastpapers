"""Edexcel GCSE RS A (1RA0) and B (1RB0): each paper option is printed as numbered
questions, one per specification section, so question N of an option is section N.
Sections per option come from the specification and the paper headings."""
import re

REL = {'A': ('Catholic Christianity', 'Catholic', 'Catholic'), 'B': ('Christianity', 'Christian', 'Christian'),
       'C': ('Islam', 'Muslim', 'Muslim'), 'D': ('Buddhism', 'Buddhist', 'Buddhist'), 'E': ('Hinduism', 'Hindu', 'Hindu'),
       'F': ('Judaism', 'Jewish', 'Jewish'), 'G': ('Sikhism', 'Sikh', 'Sikh')}


def build(papers, comps):
    """papers: {paper digit: (paper title, [section title templates with {adj}/{rel}])};
    comps: {component code: optional override list of section titles}."""
    out = []
    for comp, override in comps.items():
        paper = comp[0]
        ptitle, secs = papers[paper]
        rel, adj, _ = REL.get(comp[1], ('', '', ''))
        titles = override or [t.format(rel=rel, adj=adj) for t in secs]
        out.append({'code': comp, 'title': f"{ptitle} · {rel or ''}".rstrip(' ·'), 'components': [comp],
                    'topics': [{'code': comp, 'title': f"{ptitle}{' · ' + rel if rel else ''}",
                                'points': [(f'Q{i + 1}', t, r'(?!x)x') for i, t in enumerate(titles)]}]})
    return out


def fixed(q):
    m = re.match(r'0*(\d+)', str(q.get('question_number') or ''))
    if not m:
        m = re.search(r'_Q0*(\d+)', q['question_id'])
    return f"{q.get('component')}_Q{int(m.group(1))}" if m else None

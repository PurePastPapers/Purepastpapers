"""Resolve source-referenced prompts and earlier scored answers for OCR sciences."""
import re

PART = re.compile(r'\([a-z0-9]+\)')
EXPLICIT = re.compile(
    r'\b(?:part\s+|(?:in|from|to)\s+(?:your\s+)?(?:answer\s+(?:to|from|in)\s+)?|'
    r'(?:calculated|obtained|found|estimated|determined|plotted|deduced|drawn|stated|described|identified|shown)\s+(?:in\s+)?)'
    r'((?:\([a-z]+\)\s*){1,3})(\d(?!\d))?', re.I)
ANSWER = re.compile(
    r'\b(?:your\s+(?:answer|result|value|line of best fit|graph|table|calculation|figure|estimate|equation|plot|curve)|'
    r'you\s+(?:calculated|determined|found|obtained|estimated|plotted|drew|have drawn)|'
    r'(?:the|a)\s+(?:equation|value|result|answer|gradient|intercept)\s+(?:in|from|of)|(?:line|point)s?\s+you\s+(?:plotted|drew))\b', re.I)
STIMULUS = re.compile(r'\b(?:fig(?:ure)?\.?|table)\s+(\d+(?:\.\d+)*[a-z]?)\b', re.I)


def dependencies(units, overrides=None):
    result = {}
    overrides = overrides or {}
    for i, unit in enumerate(units):
        label, question = unit['label'], unit['question']
        if label in overrides:
            names = overrides[label]
            earlier = {u['label'] for u in units[:i] if u['question'] == question}
            if not set(names) <= earlier:
                raise ValueError(f'{label}: dependency override must name earlier scored units of the same question')
            if names:
                result[label] = names
            continue
        own = PART.findall(label)
        earlier = [u['label'] for u in units[:i] if u['question'] == question]
        if not earlier or not own:
            continue
        text = ' '.join(unit['text'].split())
        text = re.sub(r'\.{3,}|…{3,}', ' ', text)
        hits = set()
        if ANSWER.search(text) or re.search(r'\b(?:use|using|compare|comment|explain|hence)\b', text, re.I):
            for match in EXPLICIT.finditer(text):
                parts = PART.findall(match[1].lower())
                if match[2]:
                    parts.append(f'({match[2]})')
                if parts[0][1:-1] in ('i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix') and len(own) > 1:
                    parts.insert(0, own[0])
                base = question + ''.join(parts)
                if base in earlier:
                    hits.add(base)
        if hits:
            result[label] = [name for name in earlier if name in hits]
    return result


def earlier_figures(units, context):
    """Keep printed figures that part-specific instructions reference in other units."""
    result = {}
    index = {}
    for u in units:
        q = u['question']
        names = {m[1].lower() for m in STIMULUS.finditer(u['text'])}
        own_intros = {m[1].lower() for key in u['context'] for m in STIMULUS.finditer(context[key]['text'])}
        refs = sorted({index[(q, name)] for name in names - own_intros if (q, name) in index})
        if refs:
            result[u['label']] = refs
        for line in u['text'].splitlines():
            match = re.fullmatch(r'\s*(?:Fig(?:ure)?\.?|Table)\s+(\d+(?:\.\d+)*[a-z]?)\s*(?:\(not to scale\))?\s*', line, re.I)
            if match:
                index[(q, match[1].lower())] = u['label']
    return result

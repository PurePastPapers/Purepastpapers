"""Helpers for banks whose topics are fixed by paper position (no keywords)."""
NEVER = r'(?!x)x'

def sec(code, title, comps, pts, rx=None):
    """pts: [(code, title)] or [(code, title, regex)]"""
    return {'code': code, 'title': title, 'components': comps,
            'topics': [{'code': code, 'title': title, 'points': [(p[0], p[1], p[2] if len(p) > 2 else NEVER) for p in pts]}]}

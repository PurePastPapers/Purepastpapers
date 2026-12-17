"""Plain-text maths -> exam-style HTML for the ExamKI shadow questions.

The shadows store maths as Unicode text ("(3x² + 12x)/(x + 2)²", "∫ from 1 to e of x^4 ln x dx",
"lim(δx → 0) Σ from x = 1.5 to 7.5 of (3/x) δx"). This module parses that text and renders it the
way Pearson prints it: stacked fractions, radicals with a bar, integrals and sums with limits,
italic variables, upright function names and units, bold vectors.

Only tags that js/core/dom.js sanitizeHtml keeps are produced (span, sup, sub, b, i, p, div,
table...), with classes styled in css/exam-type.css.

Pure functions, no I/O. `inline(text, ctx)` renders one line; `blocks.py` handles layout.
"""

from __future__ import annotations

import html as _html
import re

SUPERSCRIPTS = set('⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ⁿⁱ˙')
SUBSCRIPTS = set('₀₁₂₃₄₅₆₇₈₉₊₋ₙᵣₐₑₓₜₖₘₚₛ')
GREEK = set('αβγδεζηθικλμνξοπρστυφχψωΓΔΘΛΞΠΣΦΨΩ')
UPRIGHT_GREEK = set('πΣΠΔΓΩ')
PRIMES = set("′″'")
FUNCTIONS = {
    'sin', 'cos', 'tan', 'sec', 'cosec', 'cot', 'arcsin', 'arccos', 'arctan', 'sinh', 'cosh', 'tanh',
    'ln', 'log', 'exp', 'lim', 'max', 'min', 'Var', 'arsinh', 'arcosh', 'artanh', 'cosech', 'sech', 'coth',
}
OPERATOR_CHARS = set('+−-×÷=<>≤≥≠≈±∓,;:·∙→←↔⇒⇔∈∉⊂∪∩|!?&∝∞°%£$')
UNIT_WORDS = {
    'mm', 'cm', 'm', 'km', 'g', 'kg', 'mg', 't', 's', 'h', 'min', 'mins', 'hr', 'hrs', 'hour', 'hours', 'day', 'days',
    'week', 'weeks', 'year', 'years', 'N', 'J', 'kJ', 'W', 'kW', 'Pa', 'l', 'L', 'ml', 'litre', 'litres', 'p', 'mph',
    'miles', 'mile', 'm²', 'm³', 'cm²', 'cm³', 'mm²', 'mm³', 'km²', 's²', 'h²', 'people', 'person', 'tonnes', 'gallon',
    'gallons', 'second', 'seconds', 'minute', 'minutes', 'month', 'months', 'kWh', 'euros', '£', 'pence', 'dollars',
    'units', 'unit', 'packs', 'pack', 'boxes', 'box', 'bags', 'bag', 'tins', 'tin',
}
# Short English words never treated as products of variables.
ENGLISH = set('''a an am as at be by do go he if in is it me my no of on or so to up us we an and are the for
was but not you all any can had her him his how its may new now old one our out see two way who did get has let
put say she too use per off own via etc yes eg ie oe cao cso awrt ft isw sc ao ms
then than that this they them what when with from into only also each such both find show give work
using write total state hence where which there their these those other value values point points line lines
curve curves graph table answer number numbers given least most more less some your same exact exactly
mark marks part parts first second third side sides angle angles area length
'''.split())
UPPER_STOP = {'NOT', 'AND', 'OR', 'UK', 'USA', 'TV', 'DVD', 'GCSE', 'BMI', 'LDS', 'OK', 'PE', 'ID', 'CEO', 'MP',
              'FM', 'AM', 'PM', 'PIN', 'GB', 'MB', 'KB', 'CD', 'DNA', 'BBC', 'NHS', 'PC', 'SUV', 'EU', 'HCF', 'LCM',
              'ICT', 'IT', 'ICE', 'GPS', 'ATM', 'RPM', 'VAT', 'OE', 'II', 'III', 'IV', 'VI', 'CAO', 'CSO', 'AWRT',
              'FT', 'ISW', 'SC', 'MS', 'QWC', 'PS'}
ARTICLE_NEXT = {'is', 'are', 'and', 'or', 'lies', 'has', 'have', 'was', 'were', 'to', 'be', 'can', 'must',
                'satisfies', 'does', 'will', 'then', 'gives', 'where', 'such', 'as', 'in', 'on', 'at', 'for',
                'b', 'c', 'n', 'k', 'x', 'y'}
ROMAN = {'i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x'}
MATCH = {'(': ')', '[': ']', '{': '}'}


class Ctx:
    """Per-question rendering hints."""

    def __init__(self, vectors=False, ijk=False):
        self.vectors = vectors      # lowercase a, b, c... are vectors (bold)
        self.ijk = ijk              # i, j, k are unit vectors (bold)


def esc(text: str) -> str:
    return _html.escape(text, quote=False)


# ───────────────────────────── tokenising ─────────────────────────────

class Node:
    __slots__ = ('kind', 'text', 'kids', 'a', 'b', 'open', 'close')

    def __init__(self, kind, text='', kids=None, a=None, b=None, open_='', close=''):
        self.kind = kind
        self.text = text
        self.kids = kids
        self.a = a
        self.b = b
        self.open = open_
        self.close = close

    def __repr__(self):
        return f'{self.kind}({self.text!r}{", " + repr(self.kids) if self.kids is not None else ""})'


def _match(s, i):
    """Index of the bracket closing s[i], or -1."""
    open_, close = s[i], MATCH[s[i]]
    depth = 0
    for j in range(i, len(s)):
        if s[j] == open_:
            depth += 1
        elif s[j] == close:
            depth -= 1
            if depth == 0:
                return j
    return -1


_INT_FROM = re.compile(r'∫\s*from\s+(.+?)\s+to\s+(.+?)\s+of\s+')
_INT_SUB = re.compile(r'∫_(\(.+?\)|[^\s^]+)\^(\(.+?\)|\S+?)(?=\s|\()')
_SUM_FROM = re.compile(r'Σ\s*from\s+(.+?)\s+to\s+(.+?)\s+of\s+')
_SUM_PAREN = re.compile(r'Σ\s*\(\s*([^()]+?)\s+to\s+([^()]+?)\s*\)\s*')
_LIM = re.compile(r'lim\s*\(((?:[^()]|\([^()]*\))*)\)\s*')
_LIM_SUB = re.compile(r'lim_(\((?:[^()]|\([^()]*\))*\)|\S+)\s*')


def tokenize(s: str) -> list:
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '∫':
            m = _INT_FROM.match(s, i) or _INT_SUB.match(s, i)
            if m:
                lo, hi = m.group(1), m.group(2)
                lo = lo[1:-1] if lo.startswith('(') and lo.endswith(')') else lo
                hi = hi[1:-1] if hi.startswith('(') and hi.endswith(')') else hi
                out.append(Node('int', a=tokenize(lo), b=tokenize(hi)))
                i = m.end()
                if _INT_SUB.match(s, m.start()) and not s[i:i + 1].isspace():
                    out.append(Node('space', ' '))
                continue
            out.append(Node('bigop', '∫'))
            i += 1
            continue
        if c == 'Σ':
            m = _SUM_FROM.match(s, i) or _SUM_PAREN.match(s, i)
            if m:
                out.append(Node('sum', a=tokenize(m.group(1)), b=tokenize(m.group(2))))
                i = m.end()
                continue
        if s.startswith('lim', i) and (i == 0 or not s[i - 1].isalpha()):
            m = _LIM.match(s, i) or _LIM_SUB.match(s, i)
            if m and not s[i + 3:i + 4].isalpha():
                sub = m.group(1)
                sub = sub[1:-1] if sub.startswith('(') and sub.endswith(')') else sub
                out.append(Node('lim', a=tokenize(sub)))
                i = m.end()
                continue
        if c in MATCH:
            j = _match(s, i)
            if j > 0:
                out.append(Node('group', kids=tokenize(s[i + 1:j]), open_=c, close=MATCH[c]))
                i = j + 1
                continue
            out.append(Node('op', c))
            i += 1
            continue
        if c == '^':
            i += 1
            if i < n and s[i] in MATCH:
                j = _match(s, i)
                if j > 0:
                    out.append(Node('sup', kids=tokenize(s[i + 1:j])))
                    i = j + 1
                    continue
            m = re.compile(r'[−\-+]?(?:\d+(?:\.\d+)?[A-Za-z]*|[A-Za-zα-ω][A-Za-z0-9]*|[½¼¾⅓⅔]|…)').match(s, i)
            if m:
                out.append(Node('sup', kids=tokenize(m.group(0))))
                i = m.end()
                continue
            out.append(Node('op', '^'))
            continue
        if c == '_' and i + 1 < n and s[i + 1] != '_' and (i == 0 or s[i - 1] != '_'):
            i += 1
            if s[i] in MATCH:
                j = _match(s, i)
                if j > 0:
                    out.append(Node('sub', kids=tokenize(s[i + 1:j])))
                    i = j + 1
                    continue
            m = re.compile(r'[A-Za-z0-9]+').match(s, i)
            if m:
                out.append(Node('sub', kids=tokenize(m.group(0))))
                i = m.end()
                continue
            out.append(Node('op', '_'))
            continue
        if c == '_':
            j = i
            while j < n and s[j] == '_':
                j += 1
            out.append(Node('blank', s[i:j]))
            i = j
            continue
        if c in '√∛∜':
            i += 1
            kind = {'√': 'sqrt', '∛': 'cbrt', '∜': 'qrt'}[c]
            if i < n and s[i] in '([{':
                j = _match(s, i)
                if j > 0:
                    out.append(Node(kind, kids=tokenize(s[i + 1:j])))
                    i = j + 1
                    continue
            m = re.compile(r'\d+(?:\.\d+)?|[A-Za-zα-ω]').match(s, i)
            if m:
                out.append(Node(kind, kids=tokenize(m.group(0))))
                i = m.end()
                continue
            out.append(Node('op', c))
            continue
        if c.isspace():
            j = i
            while j < n and s[j].isspace():
                j += 1
            out.append(Node('space', s[i:j]))
            i = j
            continue
        if c in '0123456789' or (c == '.' and i + 1 < n and s[i + 1] in '0123456789' and (i == 0 or s[i - 1] not in '0123456789')):
            m = re.compile(r'[0-9]*\.?[0-9]+(?:\.[0-9]+)?').match(s, i)
            out.append(Node('num', m.group(0)))
            i = m.end()
            continue
        if c.isascii() and c.isalpha():
            m = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)*").match(s, i)
            word = m.group(0)
            i = m.end()
            out.append(Node('word', word))
            continue
        if c in GREEK:
            out.append(Node('greek', c))
            i += 1
            continue
        if c in SUPERSCRIPTS:
            j = i
            while j < n and s[j] in SUPERSCRIPTS:
                j += 1
            out.append(Node('usup', s[i:j]))
            i = j
            continue
        if c in SUBSCRIPTS:
            j = i
            while j < n and s[j] in SUBSCRIPTS:
                j += 1
            out.append(Node('usub', s[i:j]))
            i = j
            continue
        if c in "'’":
            before = s[i - 1] if i > 0 else ' '
            after = s[i + 1] if i + 1 < n else ' '
            prev_word = re.search(r'([A-Za-z]+|\))$', s[:i])
            if before.isspace() or before in '([{“"':
                out.append(Node('op', '‘'))
            elif prev_word and (prev_word.group(1) == ')' or len(prev_word.group(1)) == 1) and not after.isalpha() and c == "'":
                out.append(Node('prime', '′'))
            else:
                out.append(Node('op', '’'))
            i += 1
            continue
        if c in PRIMES:
            out.append(Node('prime', c))
            i += 1
            continue
        if c == '"':
            before = s[i - 1] if i > 0 else ' '
            out.append(Node('op', '“' if before.isspace() or before in '([{' else '”'))
            i += 1
            continue
        if c == '/':
            out.append(Node('slash', '/'))
            i += 1
            continue
        if c == '→':
            out.append(Node('arrow', c))
            i += 1
            continue
        out.append(Node('op', c))
        i += 1
    return _postprocess(out)


ATTACH = {'usup', 'usub', 'prime', 'sup', 'sub'}
ATOMIC = {'num', 'word', 'greek', 'group', 'sqrt', 'cbrt', 'qrt', 'frac', 'vec'} | ATTACH


def _postprocess(seq):
    # Vectors written AB→ (one or more capitals followed by an arrow).
    out = []
    for node in seq:
        if node.kind == 'arrow' and out and out[-1].kind == 'word' and out[-1].text.isupper() and len(out[-1].text) <= 3:
            word = out.pop()
            out.append(Node('vec', word.text))
            continue
        out.append(node)
    return _fractions(out)


def _is_unit(word_nodes):
    text = ''.join(n.text for n in word_nodes)
    return text in UNIT_WORDS


def _fractions(seq):
    """Turn ATOM/ATOM (no spaces round the slash) into frac nodes."""
    changed = True
    while changed:
        changed = False
        for k, node in enumerate(seq):
            if node.kind != 'slash':
                continue
            if k == 0 or k == len(seq) - 1:
                continue
            if seq[k - 1].kind == 'space' or seq[k + 1].kind == 'space':
                continue
            # left atom
            lo = k - 1
            while lo >= 0 and seq[lo].kind in ATOMIC:
                if seq[lo].kind in ('word',) and lo < k - 1 and seq[lo + 1].kind == 'word':
                    break
                lo -= 1
            lo += 1
            # right atom
            hi = k + 1
            while hi < len(seq) and seq[hi].kind in ATOMIC:
                hi += 1
            left, right = seq[lo:k], seq[k + 1:hi]
            if not left or not right:
                continue
            # number then letters on the right ("1/2x"): only the number is the denominator.
            if right[0].kind == 'num' and len(right) > 1 and right[1].kind in ('word', 'greek', 'group', 'sqrt'):
                right = right[:1]
                hi = k + 2
            ltext = ''.join(n.text for n in left if n.kind == 'word')
            rtext = ''.join(n.text for n in right if n.kind == 'word')
            all_words = all(n.kind in ('word', 'usup') for n in left) and all(n.kind in ('word', 'usup') for n in right)
            if all_words:
                lw = ''.join(n.text for n in left)
                rw = ''.join(n.text for n in right)
                if (lw in UNIT_WORDS and rw in UNIT_WORDS) or (len(ltext) > 1 and not re.fullmatch(r'd[A-Za-z]', ltext) and ltext not in FUNCTIONS) \
                        or (len(rtext) > 1 and not re.fullmatch(r'd[A-Za-z]', rtext) and rtext not in FUNCTIONS):
                    continue
            if all(n.kind == 'num' for n in left) and all(n.kind == 'num' for n in right) and k + 2 < len(seq) and seq[k + 2].kind == 'slash':
                continue  # a date such as 12/05/2024
            num = _strip(left)
            den = _strip(right)
            seq = seq[:lo] + [Node('frac', a=num, b=den)] + seq[hi:]
            changed = True
            break
    return seq


def _strip(nodes):
    if len(nodes) == 1 and nodes[0].kind == 'group' and nodes[0].open == '(':
        return nodes[0].kids
    return nodes


# ───────────────────────────── rendering ─────────────────────────────

def _prev(seq, k, skip_space=True):
    j = k - 1
    while j >= 0 and skip_space and seq[j].kind == 'space':
        j -= 1
    return seq[j] if j >= 0 else None


def _next(seq, k, skip_space=True):
    j = k + 1
    while j < len(seq) and skip_space and seq[j].kind == 'space':
        j += 1
    return seq[j] if j < len(seq) else None


def _is_mathy(node):
    if node is None:
        return False
    if node.kind in ('num', 'group', 'frac', 'sqrt', 'sup', 'usup', 'usub', 'greek', 'int', 'sum', 'lim'):
        return True
    return node.kind == 'op' and node.text in '+−-×÷=<>≤≥≠≈±()'


def italic(text):
    return f'<i>{esc(text)}</i>'


def _word(seq, k, ctx: Ctx, in_math=False):
    node = seq[k]
    w = node.text
    if "'" in w or '’' in w:
        return esc(w.replace("'", '’'))
    prev, nxt = _prev(seq, k), _next(seq, k)
    prev_adj = seq[k - 1] if k > 0 else None
    next_adj = seq[k + 1] if k + 1 < len(seq) else None
    spaced_before = prev_adj is not None and prev_adj.kind == 'space'
    if w in FUNCTIONS:
        return f'<span class="xm-fn">{esc(w)}</span>'
    if len(w) == 2 and w[1] == 'e' and w[0] in 'ABCDKMNPkmn' and next_adj is not None and next_adj.kind in ('sup', 'usup'):
        # "Ae^(−kt)": the constant is italic, e is upright
        return italic(w[0]) + 'e'
    if ctx.vectors and len(w) == 2 and w[0] in 'klmnt' and w[1] in 'abcd':
        # "kb": a scalar times a vector
        return italic(w[0]) + f'<b class="xm-vecb">{esc(w[1])}</b>'
    if ctx.ijk and w in ('i', 'j'):
        # "i and j are unit vectors", "in terms of i and j"
        return f'<b class="xm-vecb">{esc(w)}</b>'
    if w == 'N' and prev is not None and prev.kind == 'word' and len(prev.text) == 1 and prev.text.isupper() and spaced_before \
            and (nxt is None or (nxt.kind == 'op' and nxt.text != '=') or (nxt.kind == 'word' and nxt.text.islower() and len(nxt.text) > 1)):
        # "a force of F N", "tension T N": newtons after the force's letter
        return esc(w)
    if w in UNIT_WORDS and not in_math:
        # "s⁻¹", "m s⁻²", "km h⁻¹": a unit with a negative power, and the unit just before one
        if next_adj is not None and next_adj.kind == 'usup' and next_adj.text.startswith('⁻'):
            return esc(w)
        if spaced_before is not None and k + 3 < len(seq) and seq[k + 1].kind == 'space' and seq[k + 2].kind == 'word' \
                and seq[k + 2].text in UNIT_WORDS and seq[k + 3].kind == 'usup' and seq[k + 3].text.startswith('⁻'):
            return esc(w)
        # "(20i − 10j) m": a unit after a bracketed vector or quantity
        if prev is not None and prev.kind == 'group' and spaced_before and len(w) <= 2 and (nxt is None or nxt.kind != 'group'):
            return esc(w)
    if len(w) == 1:
        # units after a number: "5 m", "20 N"
        if prev is not None and prev.kind == 'num' and spaced_before and not in_math and w in UNIT_WORDS:
            return esc(w)
        if w == 'm' and next_adj is not None and next_adj.kind == 'usup' and next_adj.text in ('²', '³') and (prev is None or prev.kind == 'num'):
            return esc(w)
        if w in 'aA' and not in_math and (w == 'a' or prev is None or (prev.kind == 'op' and prev.text in '.:;!?')):
            # article or variable?
            if nxt is not None and nxt.kind == 'word' and spaced_before is not None and nxt.text.islower() and len(nxt.text) > 1 \
                    and nxt.text not in ARTICLE_NEXT and (k + 1 < len(seq) and seq[k + 1].kind == 'space'):
                return esc(w)
        if w == 'I' and nxt is not None and nxt.kind == 'word' and nxt.text.islower():
            return esc(w)
        if w in 'fgh' and next_adj is not None and (next_adj.kind == 'group' and next_adj.open == '(' or next_adj.kind in ('usup', 'prime')):
            return esc(w)
        if w == 'e' and next_adj is not None and next_adj.kind in ('sup', 'usup'):
            return esc(w)
        if w in 'PE' and next_adj is not None and next_adj.kind == 'group' and _is_probability(next_adj):
            return esc(w)
        if ctx.ijk and w in 'ijk' and (prev is None or prev.kind in ('num', 'op', 'space', 'group', 'frac') or prev.text in '+−-(') \
                and (prev is not None and (prev.kind in ('num', 'frac') or (prev.kind == 'op' and prev.text in '+−-=(')) or _neighbour_ijk(seq, k)):
            return f'<b class="xm-vecb">{esc(w)}</b>'
        if ctx.vectors and w in 'abcdpqrsuvw' and w.islower():
            return f'<b class="xm-vecb">{esc(w)}</b>'
        return italic(w)
    # multi-letter words
    if re.fullmatch(r'd[A-Za-z]', w) and (in_math or _is_mathy(prev) or (prev is not None and prev.kind in ('word', 'greek')) or nxt is None or _is_mathy(nxt)):
        return f'd{italic(w[1])}'
    if w.isupper() and len(w) <= 5 and w not in UPPER_STOP:
        # geometry labels such as AB, PQRS, OA
        if prev is not None and prev.kind == 'num' and spaced_before and w in UNIT_WORDS:
            return esc(w)
        return italic(w)
    if w in UNIT_WORDS:
        return esc(w)
    if w.islower() and len(w) <= 4 and w not in ENGLISH:
        adj_math = (prev_adj is not None and prev_adj.kind in ('num', 'group', 'sup', 'usup', 'frac', 'greek', 'sqrt')) or \
                   (next_adj is not None and next_adj.kind in ('group', 'sup', 'usup', 'usub', 'frac', 'sqrt'))
        flank = _is_mathy(prev) and _is_mathy(nxt)
        if in_math or adj_math or flank:
            return ''.join(italic(ch) for ch in w)
    return esc(w)


def _neighbour_ijk(seq, k):
    for d in (-4, -3, -2, 2, 3, 4):
        j = k + d
        if 0 <= j < len(seq) and seq[j].kind == 'word' and seq[j].text in ('i', 'j', 'k') and j != k:
            return True
    return False


def _is_probability(group):
    inner = ''.join(n.text for n in _flatten(group.kids))
    if re.search(r'[=<>≤≥|∩∪′]', inner):
        return True
    return bool(re.fullmatch(r"[A-Z][′']?", inner.strip()))


def _flatten(seq):
    for n in seq:
        yield n
        if n.kids:
            yield from _flatten(n.kids)


def render(seq, ctx: Ctx, in_math=False) -> str:
    out = []
    for k, node in enumerate(seq):
        kind = node.kind
        if kind == 'space':
            nxt_node = seq[k + 1] if k + 1 < len(seq) else None
            prv_node = seq[k - 1] if k > 0 else None
            if len(node.text) == 1 and prv_node is not None and prv_node.kind == 'num' and '.' not in prv_node.text and nxt_node is not None \
                    and nxt_node.kind == 'frac' and all(n.kind == 'num' for n in nxt_node.a + nxt_node.b) \
                    and (k < 2 or seq[k - 2].kind in ('space', 'op')):
                continue  # mixed number 4⅚
            out.append('<span class="xm-gap"></span>' if len(node.text) >= 3 else ' ')
        elif kind == 'num':
            out.append(esc(node.text))
        elif kind == 'word':
            out.append(_word(seq, k, ctx, in_math))
        elif kind == 'greek':
            ch = node.text
            out.append(esc(ch) if ch in UPRIGHT_GREEK else italic(ch))
        elif kind == 'group':
            inner = render(node.kids, ctx, in_math)
            label = ''.join(n.text for n in node.kids)
            before = seq[k - 1] if k > 0 else None
            if node.open == '(' and len(node.kids) == 1 and node.kids[0].kind == 'word' and (before is None or before.kind in ('space', 'op')) \
                    and (label in ('i', 'ii', 'iii', 'iv', 'vi', 'vii', 'viii') or re.fullmatch(r'[a-h]', label)) \
                    and not (k + 1 < len(seq) and seq[k + 1].kind in ('word', 'group', 'num')):
                inner = esc(label)
            if node.open in '([' and any(n.kind in ('frac', 'int', 'sum') for n in node.kids):
                out.append(f'<span class="xm-paren">{esc(node.open)}</span>{inner}<span class="xm-paren">{esc(node.close)}</span>')
                continue
            # (1/3)x → ⅓x as Pearson prints it
            if node.open == '(' and len(node.kids) == 1 and node.kids[0].kind == 'frac' and k + 1 < len(seq) \
                    and seq[k + 1].kind in ('word', 'greek', 'group', 'sqrt') and all(n.kind == 'num' for n in node.kids[0].a + node.kids[0].b):
                out.append(inner)
            else:
                out.append(f'{esc(node.open)}{inner}{esc(node.close)}')
        elif kind == 'sup':
            out.append(f'<sup>{render(node.kids, ctx, True)}</sup>')
        elif kind == 'sub':
            out.append(f'<sub>{render(node.kids, ctx, True)}</sub>')
        elif kind == 'usup':
            out.append(f'<sup>{esc(_unsup(node.text))}</sup>')
        elif kind == 'usub':
            out.append(f'<sub>{_unsub_html(node.text, ctx)}</sub>')
        elif kind == 'prime':
            out.append('′' if node.text == "'" else esc(node.text))
        elif kind == 'frac':
            out.append(f'<span class="frac"><span class="frac__n">{render(node.a, ctx, True)}</span>'
                       f'<span class="frac__d">{render(node.b, ctx, True)}</span></span>')
        elif kind in ('sqrt', 'cbrt', 'qrt'):
            index = {'sqrt': '', 'cbrt': '<span class="xm-rindex">3</span>', 'qrt': '<span class="xm-rindex">4</span>'}[kind]
            out.append(f'<span class="xm-root">{index}<span class="xm-rsign">√</span><span class="xm-rad">{render(node.kids, ctx, True)}</span></span>')
        elif kind == 'vec':
            out.append(f'<span class="xm-vec">{italic(node.text)}</span>')
        elif kind == 'int':
            out.append(f'<span class="xm-big"><span class="xm-bigsym xm-int">∫</span><span class="xm-lims">'
                       f'<span class="xm-hi">{render(node.b, ctx, True)}</span><span class="xm-lo">{render(node.a, ctx, True)}</span></span></span>')
        elif kind == 'sum':
            out.append(f'<span class="xm-under"><span class="xm-over">{render(node.b, ctx, True)}</span>'
                       f'<span class="xm-bigsym">Σ</span><span class="xm-below">{render(node.a, ctx, True)}</span></span>')
        elif kind == 'lim':
            out.append(f'<span class="xm-under"><span class="xm-fn">lim</span><span class="xm-below">{render(node.a, ctx, True)}</span></span>')
        elif kind == 'bigop':
            out.append(f'<span class="xm-bigsym xm-int xm-int--plain">{esc(node.text)}</span>')
        elif kind == 'blank':
            out.append('<span class="xq-dots"></span>')
        elif kind == 'slash':
            out.append('/')
        elif kind == 'arrow':
            out.append('→')
        else:
            text = node.text
            if text == '-' and (k + 1 < len(seq) and seq[k + 1].kind in ('num', 'word', 'group')) and (k == 0 or seq[k - 1].kind in ('space', 'op')):
                text = '−'
            if text == '*':
                text = '*'
            out.append(esc(text))
    return ''.join(out)


_SUP_MAP = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ⁿⁱ', '0123456789+−ni')
_SUB_MAP = str.maketrans('₀₁₂₃₄₅₆₇₈₉₊₋ₙᵣₐₑₓₜₖₘₚₛ', '0123456789+−nraextkmps')


def _unsup(text):
    return text.translate(_SUP_MAP)


def _unsub_html(text, ctx):
    plain = text.translate(_SUB_MAP)
    return ''.join(italic(ch) if ch.isalpha() else esc(ch) for ch in plain)


def inline(text: str, ctx: Ctx | None = None) -> str:
    ctx = ctx or Ctx()
    text = _latex(text)
    return render(tokenize(text), ctx)


_LATEX_WORDS = {
    'times': '×', 'div': '÷', 'pi': 'π', 'theta': 'θ', 'alpha': 'α', 'beta': 'β', 'lambda': 'λ', 'mu': 'μ',
    'le': '≤', 'leq': '≤', 'ge': '≥', 'geq': '≥', 'ne': '≠', 'neq': '≠', 'pm': '±', 'equiv': '≡',
    'int': '∫', 'sum': 'Σ', 'infty': '∞', 'cdot': '·', 'circ': '°', 'approx': '≈', 'to': '→',
    'left': '', 'right': '', 'displaystyle': '',
}


def _latex(text: str) -> str:
    """The few shadows written with LaTeX ($\\frac{a}{b}$, \\int_0^1, \\mathrm{d}x)."""
    if '$' not in text and '\\' not in text:
        return text
    text = re.sub(r'\\(?:mathrm|text|mathit|operatorname)\{\s*([^{}]*?)\s*\}', r'\1', text)
    text = re.sub(r'\\[dt]?frac\{([^{}]+)\}\{([^{}]+)\}', lambda m: f'({m.group(1)})/({m.group(2)})', text)
    text = re.sub(r'\\sqrt\{([^{}]+)\}', r'√(\1)', text)
    text = re.sub(r'([_^])\{([^{}]+)\}', lambda m: m.group(1) + (m.group(2) if len(m.group(2)) == 1 else f'({m.group(2)})'), text)
    text = re.sub(r'\\[,;:! ]', ' ', text)

    def word(m):
        name = m.group(1)
        if name in FUNCTIONS:
            return name
        return _LATEX_WORDS.get(name, m.group(0))
    text = re.sub(r'\\([A-Za-z]+)', word, text)
    text = text.replace('^°', '°').replace('$', '')
    text = re.sub(r'\((\d+)\)/\((\d+)\)', r'\1/\2', text)
    return text


ENGLISH_WORD = re.compile(r'[A-Za-z]{3,}')


def is_display(line: str) -> bool:
    """A line that is all maths (printed centred on exam papers)."""
    s = line.strip()
    if not s or len(s) > 140:
        return False
    if s.startswith('•'):
        return False
    words = [w for w in ENGLISH_WORD.findall(s) if w not in FUNCTIONS and w not in ('from', 'to', 'of', 'dx', 'dy', 'dt')]
    has_math = bool(re.search(r'[=<>≤≥≠∫Σ√]|[²³⁴]|\^', s))
    if re.fullmatch(r'[−\-]?[\d.,/]+(?:\s{2,}[−\-]?[\d.,/]+)+', s):
        return True
    if re.search(r'\S\s{3,}\S', s) and not words:
        return True
    if not has_math:
        return False
    if not words:
        return True
    # "f(x) = ...     where k is a constant": maths then a gap then a short clause
    head = re.split(r'\s{3,}', s)[0]
    return len(head) < len(s) and not [w for w in ENGLISH_WORD.findall(head) if w not in FUNCTIONS]

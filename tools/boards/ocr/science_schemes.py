"""Read OCR Biology A and Physics A marking rows from their ruled source tables."""
import re
from collections import defaultdict

import fitz

ROMAN = r'i|ii|iii|iv|v|vi|vii|viii|ix|x'
TOKEN = re.compile(rf'\d{{1,2}}(?:[a-z](?:{ROMAN})?)?|(?:{ROMAN})[1-9]?|[a-z]')


def words_for(page):
    words = page.get_text('words')
    if page.rotation:
        matrix = page.rotation_matrix
        return [(*(fitz.Rect(w[:4]) * matrix), *w[4:]) for w in words]
    return words


def rules(page):
    spans = defaultdict(list)
    for drawing in page.get_drawings():
        for item in drawing['items']:
            if item[0] == 're':
                rect = item[1] * page.rotation_matrix if page.rotation else item[1]
                if rect.height < 2 and rect.width > 8:
                    spans[round(rect.y0 * 2) / 2].append((rect.x0, rect.x1))
            elif item[0] == 'l':
                a, b = item[1:3]
                if page.rotation:
                    a, b = a * page.rotation_matrix, b * page.rotation_matrix
                if abs(a.y-b.y) < .4 and abs(a.x-b.x) > 8:
                    spans[round(a.y * 2) / 2].append(tuple(sorted((a.x, b.x))))
    results = []
    for y, intervals in sorted(spans.items()):
        if sum(b - a for a, b in set(intervals)) > .49 * page.rect.width:
            if results and y - results[-1][0] < 2:
                continue
            results.append((y, sorted(set(intervals))))
    return results


def vertical_rules(page, top, bottom):
    positions = set()
    for drawing in page.get_drawings():
        for item in drawing['items']:
            if item[0] == 're':
                box = item[1] * page.rotation_matrix if page.rotation else item[1]
                if box.width < 1.5 and box.height > 5 and box.y0 <= top + 8 and box.y1 >= top + 4:
                    positions.add(round(box.x0, 1))
            elif item[0] == 'l':
                points = [q * page.rotation_matrix for q in item[1:3]] if page.rotation else item[1:3]
                first, last = sorted(points, key=lambda point: point.y)
                if abs(first.x-last.x) < 1 and last.y-first.y > 5 and first.y <= top+8 and last.y >= top+4:
                    positions.add(round(first.x, 1))
    return sorted(positions)


def table_rows(page, previous):
    words = words_for(page)
    lines = rules(page)
    for question in sorted(words, key=lambda w: w[1]):
        if not (question[0] < 180 and question[4].lower() in ('question', 'questions', 'q')):
            continue
        headers = {w[4].lower().rstrip('.'): w for w in words
                   if abs(w[1] - question[1]) < 6 and w[0] > question[0]}
        if 'answer' not in headers or 'guidance' not in headers:
            continue
        answer = headers['answer']
        marks = headers.get('marks') or headers.get('mark') or headers.get('ao')
        before = [line for line in lines if line[0] < question[1] + 1.5]
        after = [line for line in lines if line[0] > question[1] + 2]
        if not before or not after:
            continue
        top, segments = before[-1]
        start = min(a for a, _ in segments)
        end = max(b for _, b in segments)
        columns = sorted({max(a for a, _ in segments if a < start+2), *[a for a, _ in segments], end})
        if len(columns) < 4:
            columns = vertical_rules(page, top, after[0][0])
        cut = max((x for x in columns if x < answer[0]), default=None)
        answer_end = min((x for x in columns if x > answer[2]), default=None)
        if cut is None or answer_end is None or cut <= start+8:
            continue
        mark_left = max((x for x in columns if marks and x < marks[0]), default=answer_end)
        mark_right = min((x for x in columns if x > mark_left+1), default=headers['guidance'][0]-12)
        if marks and mark_left > answer_end + 3 and marks[4].lower() == 'ao':
            mark_left, mark_right = answer_end, mark_left
        previous = (start, end, cut, answer_end, mark_left, mark_right)
        lines = after
        break
    else:
        if not previous or not lines or lines[0][0] > 135:
            return [], previous
        # Continuation pages can print the table without repeating the column headings.
        start, end, cut, answer_end, mark_left, mark_right = previous
        first_segments = lines[0][1]
        if abs(min(a for a, _ in first_segments)-start) > 32 or abs(max(b for _, b in first_segments)-end) > 32:
            return [], previous
        # Cell edges on a new continuation page can move slightly.
        new_columns = sorted(a for a, _ in first_segments)
        if len(new_columns) > 3:
            cuts = [min(new_columns, key=lambda x: abs(x-value)) for value in (cut, answer_end, mark_left)]
            if all(abs(actual-expected) < 18 for actual, expected in zip(cuts, (cut, answer_end, mark_left))):
                cut, answer_end, mark_left = cuts
                mark_right = min((x for x in new_columns if x > mark_left+3), default=mark_right)
    results = []
    for (top, _), (bottom, _) in zip(lines, lines[1:]):
        if bottom - top < 4:
            continue
        inside = [w for w in words if top+.2 < (w[1]+w[3])/2 < bottom+.2 and start-2 < w[0] < end]
        if not inside:
            continue
        label_words = [w for w in inside if w[0] < cut - .75 and w[2] <= cut + 3]
        label_words.sort(key=lambda w: (w[0], w[1]))
        tokens = [w[4] for w in label_words]
        clean = []
        first_top = min((w[1] for w in label_words), default=0)
        for w in label_words:
            term = re.sub(r'[()* .]', '', w[4]).lower()
            if w[1] > first_top + 5 and clean and term.isdecimal():
                continue
            if not term or not TOKEN.fullmatch(term) or w[4].endswith('.') and clean:
                continue
            if term.isdecimal() and any(old.isdecimal() and old == term for old in clean):
                continue
            clean.append(term)
        answers = [w for w in inside if cut - 1 <= w[0] < answer_end]
        marks_text = [w[4] for w in inside if mark_left - 1 <= w[0] < mark_right]
        if not answers and not marks_text or len(answers) == 1 and answers[0][4].lower() == 'total':
            continue
        width, height = page.rect.width, page.rect.height
        results.append({'tokens': clean, 'original_label': tokens,
                        'region': {'page': page.number + 1,
                                   'bbox': [round(max(0, start-2)/width, 7), round(max(0, top-.7)/height, 7),
                                            round(min(width, end+2)/width, 7), round(min(height, bottom+.7)/height, 7)]},
                        'answer': ' '.join(w[4] for w in sorted(answers, key=lambda w: (round(w[1]), w[0]))),
                        'marks': ' '.join(marks_text)})
    return results, previous


def scheme_rows(path):
    out, last = [], None
    with fitz.open(path) as document:
        for page in document:
            if page.rect.width > page.rect.height:
                rows, last = table_rows(page, last)
                out.extend(rows)
    return out


def label_key(label):
    number = label.split('(')[0]
    return (number, *re.findall(r'\(([^)]+)\)', label))


def printed(key):
    return key[0] + ''.join(f'({item})' for item in key[1:])


def matches(tokens, key):
    if not tokens:
        return False
    # Rows can omit the current question and parent part, or use a compact label.
    if len(tokens) == 1 and tokens[0] == ''.join(key):
        return True
    # OCR sometimes prints '(ii)2' with no intervening space.
    out = []
    for token in tokens:
        match = re.fullmatch(rf'({ROMAN})(\d)', token)
        out.extend(match.groups() if match else [token])
    if out[0] == key[0]:
        out.pop(0)
        if not out:
            return len(key) == 1
    elif out[0].isdigit() and out[0] != key[-1]:
        return False
    # A number can be included with the last letter while OCR omits higher labels.
    return bool(out) and all(token in key[1:] for token in out) and out[-1] == key[-1]


def align_rows(rows, units, *, overrides=None):
    """Attach rows to independently extracted ordered question labels."""
    overrides = overrides or {}
    ordered = [(u['label'], label_key(u['label'])) for u in units]
    marks = {u['label']: u['marks'] for u in units}
    assigned = defaultdict(list)
    current = None
    i = 0
    unassigned = []
    for row in rows:
        tokens = row['tokens']
        if (tokens == ['0'] and current and marks.get(current, 0) >= 5
                and re.search(r'\b(?:level\s*[123]|[123]\s*\([135]\s*[-–]\s*[246] marks)', row['answer'], re.I)):
            # The zero-mark descriptor can occupy space used for the label
            # column on a new rubric page. Its rubric belongs to the open unit.
            tokens = []
        candidates = []
        untrusted = ' '.join(row['original_label'])
        if any(w in untrusted.lower() for w in ('question', 'total', 'guidance')):
            continue
        for j in range(i, min(i+6, len(ordered))):
            label, key = ordered[j]
            if matches(tokens, key):
                candidates.append((j, label, 'unit'))
            if len(key) > 2 and key[-1].isdigit() and matches(tokens, key[:-1]):
                candidates.append((j, printed(key[:-1]), 'parent'))
        row_pos = (row['region']['page'], round(row['region']['bbox'][1], 4))
        if row_pos in overrides:
            label = overrides[row_pos]
            if label is None:
                continue
            index = next((j for j, (name, _) in enumerate(ordered) if name == label), None)
            if index is not None:
                i = index + 1
            current = label
        elif candidates:
            # A grouped OCR row sometimes explicitly repeats the label of an already
            # assigned unit. Prefer continuation unless the next unit is exact.
            index, label, scope = candidates[0]
            if current and matches(tokens, label_key(current)) and (index > i or scope == 'parent'):
                pass
            else:
                current = label
                i = index + 1 if scope == 'unit' else index
        elif not (current and (not tokens or matches(tokens, label_key(current)))):
            # A number followed by numeric sublabels may instead be a shared parent.
            unassigned.append(row)
            continue
        if current:
            if marks.get(current) == 1 and current.isdecimal() and len(assigned[current]):
                unassigned.append(row)
            else:
                assigned[current].append(row)
    result = {}
    for label, key in ordered:
        group, scope = assigned.get(label), 'unit'
        if not group and len(key) > 2 and key[-1].isdigit():
            group = assigned.get(printed(key[:-1]))
            scope = 'parent'
        if group:
            result[label] = {'regions': [r['region'] for r in group], 'scope': scope,
                             'rows': [{k: r[k] for k in ('original_label', 'answer', 'marks')} for r in group]}
    return result, unassigned


def multiple_choice_rows(path, count):
    """Use the printed number and answer to crop each answer line independently."""
    if not count:
        return {}
    result = {}
    with fitz.open(path) as doc:
        header = None
        for page in doc:
            if page.rect.width < page.rect.height:
                continue
            words = words_for(page)
            for word in words:
                if word[4].lower() == 'question' and word[0] < 150:
                    answer = next((w for w in words if w[4].lower() == 'answer' and abs(w[1]-word[1]) < 6 and w[0]>word[0]), None)
                    mark = next((w for w in words if w[4].lower().rstrip('.') in ('mark', 'marks') and abs(w[1]-word[1]) < 6), None)
                    if answer and mark:
                        header = (word, answer, mark)
                        break
            if not header:
                continue
            word, answer, mark = header
            candidates = []
            for num in words:
                if not (word[1] + 9 < num[1] < page.rect.height - 32 and num[0] < min(140, word[0]+62)
                        and num[4].isdigit() and 1 <= int(num[4]) <= count):
                    continue
                row = [w for w in words if abs(w[1]-num[1]) < 5 and w[0] >= num[2]]
                key = next((w for w in sorted(row, key=lambda w: w[0]) if 90 <= w[0] <= mark[0] and re.fullmatch(r'[A-E][✓]?', w[4])), None)
                tariff = next((w for w in row if abs(w[0]-mark[0]) < 48 and w[4] == '1'), None)
                if key and tariff:
                    candidates.append((num, key, tariff, row))
            if candidates:
                for i, (num, key, tariff, row) in enumerate(sorted(candidates, key=lambda item: item[0][1])):
                    label = num[4]
                    if label in result:
                        continue
                    apparent_rows = [candidate[0] for candidate in candidates if candidate[0] != num]
                    above = [w for w in apparent_rows if w[1] < num[1]]
                    below = [w for w in apparent_rows if w[1] > num[1]]
                    top, bottom = min(num[1], key[1], tariff[1])-1.25, max(num[3], key[3], tariff[3])+1.25
                    if above:
                        top = max(top, (max(w[1] for w in above)+num[1])/2+1)
                    if below:
                        nxt = min(w[1] for w in below)
                        bottom = min(bottom, nxt-.65)
                    height, width = page.rect.height, page.rect.width
                    if bottom <= top:
                        continue
                    # Crop only the official 1-mark answer line, including any printed AO/guidance columns.
                    clip = {'page': page.number+1, 'bbox': [round(max(0,num[0]-7)/width,7), round(top/height,7),
                            round(min(width,max(w[2] for w in [num,*row])+5)/width,7), round(bottom/height,7)]}
                    result[label] = {'scope': 'unit', 'regions': [clip], 'rows': [{'answer': key[4][0], 'marks': '1'}],
                                     'locator': 'printed_multiple_choice_key'}
            if len(result) == count:
                break
    return result

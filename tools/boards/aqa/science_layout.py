"""Extract source regions for structured AQA A-level science question papers."""
from collections import Counter, defaultdict
from dataclasses import dataclass
import re

import fitz

LABEL = re.compile(r'^(\d)\s*(\d)(?:\s*\.\s*(\d{1,2}))?$')
MARK = re.compile(r'^\[(\d{1,2})\s+marks?\]$', re.I)
COVER = re.compile(r'(?:maximum mark|(?:number of )?marks available) for this paper is\s+(\d+)', re.I)
TIME = re.compile(r'Time allowed:\s*(?:(\d+)\s*hours?)?(?:\s*(\d+)\s*minutes?)?', re.I)
STOP = re.compile(r'^(?:END OF QUESTIONS|Additional page|Copyright information)\b', re.I)
FURNITURE = re.compile(
    r'^(?:Answer all questions(?: in the spaces provided)?\.?|\(Do not write.*|Do not write.*|outside the\s*|box|'
    r'Turn over.*|Question \d+ continues.*|Section [AB]\b.*|There are no questions.*|'
    r'ANSWER IN THE SPACES PROVIDED|BLANK PAGE|Only one answer per question is allowed\.?|'
    r'For each question,? completely fill in the circle alongside the appropriate answer\.?|'
    r'IB/[A-Z]/.*|\*\w+\*|END OF SECTION [A-D]|TOTAL FOR PAPER)$', re.I
)
REMOVED = re.compile(r'not reproduced here|cannot be reproduced|copyright restrictions|'
                     r'(?:(?:item|figure|image|table|photograph)\s+\d*\s*)has been removed', re.I)
FIGURE = re.compile(r'\b(Figure|Table|Diagram|Graph)\s+(\d{1,2}[a-z]?)\b', re.I)
CAPTION = re.compile(r'^(Figure|Table|Diagram|Graph)\s+(\d{1,2}[a-z]?)\s*[:.]?$', re.I)
MCQ = re.compile(r'\b(?:Tick .*one box|Shade .*one (?:box|circle)|only one answer|which (?:one|option) of)\b', re.I)
POST_TASK = re.compile(r'^(?:Investigation \d|Trial \d)|\b(?:description|reason|explanation|prediction|difference|similarit|role|'
                       r'type|result|volume|mass|distance|length|answer|equation|conclusion|change|variable|tube)\b', re.I)
INTRO = re.compile(r'^(?:(?:Figure|Table|Diagram|Graph)\s+\d+.*\b(?:show|give|illustrate|compare)|'
                   r'(?:A |An |The |Two |Some ).*(?:student|investigat|scientist|experiment|table|graph))', re.I)
DEPENDENCY = re.compile(r"\b(?:(?:use|using|from|based on) (?:the value in )?your (?:answer|result|calculation)|"
                        r"your (?:answer|result|value|calculation) (?:to|from|in)|"
                        r"(?:the value|result) you (?:calculated|obtained|determined)|"
                        r"your (?:graph|curve|line|diagram|equation) (?:in|from) (?:Question|part)|"
                        r"(?:on|from|using|use) your (?:graph|curve|line|diagram|equation)\b|"
                        r"(?:value|answer|result) (?:you )?(?:calculated|obtained|determined) in (?:Question|part)|"
                        r"\bhence[, ]+(?:calculate|determine|show|find|deduce|explain))", re.I)
NUM_REF = re.compile(r'\b(?:question|part)\s*(\d{1,2}(?:\.\d{1,2})?)\b', re.I)
COMMAND = re.compile(r"^(?:Use|Using|Identify|Calculate|Determine|Explain|Describe|Give|Name|State|Draw|Plot|Predict|Suggest|Estimate|Compare|Complete|Evaluate|Justify|What|Which|How|Why|Show)\b", re.I)
VERSION = 'aqa-structured-science-v2'


@dataclass(frozen=True)
class Line:
    page: int
    box: fitz.Rect
    text: str
    font: str
    size: float

    @property
    def position(self):
        return self.page, self.box.y0


def lines(page, *, split_marking_labels=False, split_question_digits=False):
    """The AQA label and prompt are separate fragments. Keep their own geometry."""
    for block in page.get_text('dict', flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)['blocks']:
        for row in block['lines']:
            spans = row['spans']
            first = spans[0]
            if not split_marking_labels and not first['text'].strip():
                first = next((span for span in spans if span['text'].strip()), first)
            box = fitz.Rect(row['bbox'])
            if (split_marking_labels and len(spans) > 1
                    and first['bbox'][0] < page.rect.width * .18 and 'Bold' in first['font']
                    and re.fullmatch(r'\d{1,2}\.\d{1,2}', first['text'].strip())
                    and spans[1]['bbox'][0] - first['bbox'][2] > 4):
                # A tightly set marking table can share the label's baseline with an equation.
                yield Line(page.number, fitz.Rect(first['bbox']), first['text'].strip(), first['font'], first['size'])
                spans = spans[1:]
                first = spans[0]
                box.x0 = first['bbox'][0]
            if (split_question_digits and len(spans) > 1 and first['bbox'][0] < page.rect.width * .24
                    and 'Bold' in first['font'] and 'Bold' not in spans[1]['font']
                    and re.fullmatch(r'\d{1,2}', first['text'].strip())
                    and spans[1]['bbox'][0] - first['bbox'][2] > 4):
                yield Line(page.number, fitz.Rect(first['bbox']), first['text'].strip(), first['font'], first['size'])
                spans = spans[1:]
                first = spans[0]
                box.x0 = first['bbox'][0]
            elif (split_question_digits and len(spans) > 1 and first['bbox'][0] < page.rect.width * .24
                    and 'Bold' in first['font'] and re.fullmatch(r'\d', first['text'].strip())):
                # 2025 layout: the boxed label's second digit (and ". 2") shares a line with spacer spans,
                # a stray "_" glyph or the prompt itself ("1 . 1 Explain..."). Peel the label off.
                n, label = 1, first['text'].strip()
                while n < len(spans):
                    t = spans[n]['text']
                    if not t.strip() or (('Bold' in spans[n]['font'] or not re.search(r'\w', t))
                                         and re.fullmatch(r'\d{1,2}(?:\.\d{0,2})?', label + t.replace(' ', ''))):
                        label += t.replace(' ', '')
                        n += 1
                        continue
                    break
                while label.endswith('.') and n:
                    label = label[:-1]
                    n -= 1
                rest = [s for s in spans[n:] if s['text'].strip() not in ('', '_')]
                if re.fullmatch(r'\d(?:\.\d{1,2})?', label) and (len(label) > 1 or not rest or rest[0]['bbox'][0] - first['bbox'][2] > 4):
                    lbox = fitz.Rect(first['bbox'])
                    for s in spans[1:n]:
                        if s['text'].strip():
                            lbox |= fitz.Rect(s['bbox'])
                    yield Line(page.number, lbox, label, first['font'], first['size'])
                    if not rest:
                        continue
                    spans, first = rest, rest[0]
                    box.x0 = first['bbox'][0]
            text = ' '.join(''.join(span['text'] for span in spans).split())
            text = re.sub(r'[\ue000-\uf8ff]', '', text).strip()
            if text:
                yield Line(page.number, box, text, first['font'], first['size'])


def table_rectangles(page):
    """Vector rectangles and images preserve content without a usable text layer."""
    return [fitz.Rect(d['rect']) for d in page.get_drawings()] + [
        fitz.Rect(i['bbox']) for i in page.get_image_info()
    ]


def page_edges(page, shapes):
    frame = sorted((r for r in shapes if r.width > page.rect.width * .78 and r.height < 2
                    and 42 < r.y0 < 63), key=lambda r: r.width, reverse=True)
    if frame:
        return fitz.Rect(frame[0].x0 + 2, frame[0].y1 + 5, frame[0].x1 - 1, page.rect.height - 77)
    return fitz.Rect(35, 55, page.rect.width - 55, page.rect.height - 77)


def canonical_label(value):
    compact = re.sub(r'\s+', '', value)
    first, _, last = compact.partition('.')
    return f'{int(first):02}' + (f'.{int(last)}' if last else '')


def source_region(doc, page, rect):
    page_rect = doc[page].rect
    width, height = page_rect.width, page_rect.height
    rect = rect & page_rect
    return {'page': page+1, 'bbox': [round(value / (width if i % 2 == 0 else height), 6)
                                       for i, value in enumerate(rect)]}


def source_regions(doc, specs, rows, *, use_graphics=True):
    """Take a full-width band over each page that contributes actual source content."""
    grouped = defaultdict(list)
    for line in rows:
        grouped[line.page].append(line)
    regions = []
    for index, page_rows in sorted(grouped.items()):
        rail, shapes = specs[index]
        top = max(rail.y0, min(line.box.y0 for line in page_rows) - 4)
        bottom = min(rail.y1, max(line.box.y1 for line in page_rows) + 4)
        if use_graphics:
            ends_with_figure = bool(CAPTION.fullmatch(page_rows[-1].text))
            if ends_with_figure:
                caption = page_rows[-1]
                supported = [box.y1 for box in shapes if box.height >= 15 and box.width >= 28
                             and rail.x0 <= box.x0 <= box.x1 <= rail.x1+2
                             and caption.box.y1-4 <= box.y0 <= caption.box.y1+28
                             and box.y1 <= rail.y1]
                if supported:
                    bottom=max(bottom,max(supported)+4)
            for box in shapes:
                if not (box.height > 2 and box.width > 10 and
                        box.x0 >= rail.x0-2 and box.x1 <= rail.x1+2 and
                        top - 2 <= box.y0 <= bottom + 8 and box.y1 <= rail.y1):
                    continue
                bottom = max(bottom, box.y1 + 2)
        if bottom > top:
            regions.append(source_region(doc, index, fitz.Rect(rail.x0, top, rail.x1, bottom)))
    return regions


def question_label(row, rail):
    if row.box.x0 > rail.x0 + 58 or row.box.x1 > rail.x0 + 84 or row.size < 8:
        return None
    if LABEL.fullmatch(row.text) and ('.' in row.text or 'Bold' in row.font or ' ' in row.text):
        return canonical_label(row.text)
    return None


def assemble_question_labels(rows, rail):
    """Join only boxed digits that the PDF stores in separate text fragments."""
    consumed, merged = set(), {}
    for i, row in enumerate(rows):
        if i in consumed:
            continue
        compact = re.sub(r'\s+', '', row.text)
        if (row.box.x0 <= rail.x0+37 and row.size >= 8 and 'bold' in row.font.lower()
                and re.fullmatch(r'\d{1,2}|\d{2}\.', compact)):
            pattern = (r'\d(?:\.\d{1,2})?' if len(compact) == 1 else
                       r'\d{1,2}' if compact.endswith('.') else r'\.\d{1,2}')
            nearby = range(max(0,i-6), min(len(rows),i+7))
            for j in nearby:
                later = rows[j]
                if (j == i or j in consumed or j in merged or abs(later.box.y0-row.box.y0)>2):
                    continue
                if (later.box.x0 >= row.box.x1-1 and later.box.x1 <= rail.x0+85
                        and abs(later.size-row.size) < .5 and 'bold' in later.font.lower()):
                    if re.fullmatch(pattern, re.sub(r'\s+', '', later.text)):
                        suffix = None
                        if len(compact) == 1 and re.fullmatch(r'\d', later.text):
                            suffix = next((k for k in nearby if k not in consumed and k not in merged
                                           and 0 <= rows[k].box.x0-later.box.x1 < 15
                                           and rows[k].box.x1 <= rail.x0+84
                                           and abs(rows[k].box.y0-row.box.y0) <= 2
                                           and abs(rows[k].size-row.size) < .5
                                           and 'bold' in rows[k].font.lower()
                                           and re.fullmatch(r'\.\s*\d{1,2}', rows[k].text)), None)
                        box = row.box | later.box
                        text = f'{row.text} {later.text}'
                        consumed.add(j)
                        if suffix is not None:
                            box |= rows[suffix].box
                            text += f' {rows[suffix].text}'
                            consumed.add(suffix)
                        merged[i] = Line(row.page, box, text, row.font, row.size)
                        break
                    if len(compact) == 2 and later.text == '.':
                        next_digit = next((k for k in nearby if k not in consumed and k not in merged
                                           and 0 <= rows[k].box.x0-later.box.x1 < 15
                                           and rows[k].box.x1 <= rail.x0+84
                                           and abs(rows[k].box.y0-row.box.y0) <= 2
                                           and abs(rows[k].size-row.size) < .5
                                           and 'bold' in rows[k].font.lower()
                                           and re.fullmatch(r'\d{1,2}', rows[k].text)), None)
                        if next_digit is not None:
                            end = rows[next_digit]
                            merged[i] = Line(row.page, row.box | later.box | end.box,
                                             f'{row.text} . {end.text}', row.font, row.size)
                            consumed.update((j, next_digit))
                            break
    yield from sorted((merged.get(i,row) for i,row in enumerate(rows) if i not in consumed),
                      key=lambda row:(round(row.box.y0,1),row.box.x0))


def question_reading_order(rows, rail):
    ordered = list(rows)
    for index, row in enumerate(ordered):
        if not question_label(row, rail):
            continue
        previous = index
        while (previous > 0 and row.box.y0-ordered[previous-1].box.y0 < 8
               and ordered[previous-1].box.x0 > row.box.x1-1):
            previous -= 1
        if previous != index:
            ordered.insert(previous, ordered.pop(index))
    return ordered


CHOICE = re.compile(r'^[A-D](?:\s|$)')
OBJECTIVE_RANGE = re.compile(r'Each of Questions (\d{1,2}) to (\d{1,2}) is followed by four responses',re.I)


def post_tariff(question_rows, after, next_label, rail):
    """Separate post-tariff answer scaffolding from an unlabelled next-part lead-in."""
    own = []
    if not question_rows or not after:
        return own, after
    tariff = question_rows[-1]
    prompt = ' '.join(row.text for row in question_rows)
    if MCQ.search(prompt) or len({row.text[0] for row in after if CHOICE.match(row.text)}) == 4:
        for row in after:
            if row.page != tariff.page or INTRO.search(row.text):
                break
            own.append(row)
        return own, after[len(own):]
    table = False
    referenced = {f'{kind.lower()} {number.lower()}' for kind,number in FIGURE.findall(prompt)}
    attached_page = None
    for row in after:
        if row.page != tariff.page and attached_page != row.page:
            caption = CAPTION.fullmatch(row.text)
            if caption and row.page == tariff.page+1 and row.box.y0 < 125:
                ref = f'{caption[1].lower()} {caption[2].lower()}'
                if ref in referenced:
                    attached_page = row.page
            if attached_page != row.page:
                break
        if INTRO.search(row.text):
            break
        if next_label and next_label.page == row.page and row.box.y0 > next_label.box.y0 - 16:
            break
        if row.box.x0 < rail.x0 + 5 or (row.box.x0 > rail.x1 - 20 and row.text.isdigit()):
            break
        text = row.text
        if CAPTION.fullmatch(text) and text.lower().startswith('table '):
            table = True
        if (table or attached_page == row.page or POST_TASK.search(text) or len(text) < 32
                or row.box.y0 - (own[-1] if own else tariff).box.y1 < 12):
            own.append(row)
        else:
            break
    remaining = after[len(own):]
    return own, remaining


def figure_bands(doc, specs, rows):
    """A numbered source figure can be reused without displaying its sibling task."""
    bands = {}
    for index, row in enumerate(rows):
        match = CAPTION.fullmatch(row.text)
        if not match:
            continue
        key = f'{match[1].lower()} {match[2].lower()}'
        rail, shapes = specs[row.page]
        x_position = rail.x0
        caption_center = (row.box.x0 + row.box.x1) / 2
        if caption_center < x_position + rail.width * .23:
            continue
        subsequent = [r for r in rows[index+1:] if r.page == row.page and r.box.y0 > row.box.y1-4]
        stop = next((r.box.y0 for r in subsequent if r.box.x0 < rail.x0 + 110 and
                     (question_label(r,rail) or COMMAND.match(r.text) or len(r.text) > 65 or MARK.fullmatch(r.text) or CAPTION.fullmatch(r.text))), rail.y1)
        bottom = max((r.box.y1 for r in subsequent if r.box.y0 < stop), default=row.box.y1)
        for box in shapes:
            if (box.height > 2 or box.width > 35) and rail.x0 <= box.x0 < box.x1 <= rail.x1+2 and (
                row.box.y1-4 <= box.y0 < box.y1 <= stop-1 and box.y0 <= max(bottom+20,row.box.y1+30)
            ):
                bottom = max(bottom,box.y1)
        if any(r.box.y0 < stop and REMOVED.search(r.text) for r in subsequent):
            bands[key] = ('removed', [])
            continue
        if bottom-row.box.y0 < 23:
            continue
        bands[key] = ('available',[source_region(doc,row.page,
            fitz.Rect(rail.x0,row.box.y0-4,rail.x1,min(stop-1,bottom+5)))])
    return bands


def merge_regions(regions):
    """Keep unlike lead-in bands separate. Join overlaps on a page."""
    merged = []
    for item in sorted(regions, key=lambda r: (r['page'],r['bbox'][1])):
        old = merged[-1] if merged else None
        if old and old['page']==item['page'] and item['bbox'][1]<=old['bbox'][3]:
            old['bbox'] = [min(old['bbox'][0],item['bbox'][0]), old['bbox'][1],
                           max(old['bbox'][2],item['bbox'][2]), max(old['bbox'][3],item['bbox'][3])]
        else:
            merged.append({'page':item['page'],'bbox':list(item['bbox'])})
    return merged


def extract(path, *, context_refs=None):
    with fitz.open(path) as doc:
        cover = ' '.join(doc[0].get_text().split())
        marks_match, time_match = COVER.search(cover), TIME.search(cover)
        expected = int(marks_match[1]) if marks_match else None
        duration = int(time_match[1] or 0)*60+int(time_match[2] or 0) if time_match else None
        specs, stream, objective_numbers = {}, [], set()
        for page in list(doc)[1:]:
            shapes = table_rectangles(page)
            rail = page_edges(page, shapes)
            specs[page.number] = rail, shapes
            page_rows = sorted(lines(page, split_question_digits=True), key=lambda r: (round(r.box.y0,1),r.box.x0))
            for row in page_rows:
                if objective := OBJECTIVE_RANGE.search(row.text):
                    objective_numbers.update(f'{n:02}' for n in range(int(objective[1]),int(objective[2])+1))
            page_rows = list(assemble_question_labels(page_rows, rail))
            page_rows = question_reading_order(page_rows,rail)
            section = next((i for i,r in enumerate(page_rows) if re.fullmatch(r'Section B', r.text, re.I)), None)
            if section is not None:
                first = next((i for i in range(section+1,len(page_rows)) if question_label(page_rows[i],rail)),None)
                if first is not None:
                    page_rows = page_rows[:section]+page_rows[first:]
            page_rows = [r for r in page_rows if r.box.x0 >= rail.x0-2 and r.box.x0 < rail.x1-4
                         and rail.y0 - 4 < r.box.y0 < rail.y1 and not FURNITURE.fullmatch(r.text)]
            if any(STOP.match(row.text) for row in page_rows):
                stop = next(row for row in page_rows if STOP.match(row.text))
                stream.extend(row for row in page_rows if row.box.y0 < stop.box.y0)
                break
            stream.extend(page_rows)

        label_positions = [(index, question_label(row,specs[row.page][0])) for index,row in enumerate(stream)]
        label_positions = [(i,label) for i,label in label_positions if label is not None]
        units, stems, pending, issues = [], {}, [], []
        if label_positions:
            pending = stream[:label_positions[0][0]]
        for cursor,(index,label) in enumerate(label_positions):
            limit = label_positions[cursor+1][0] if cursor+1<len(label_positions) else len(stream)
            next_row = stream[limit] if limit<len(stream) else None
            label_row = stream[index]
            raw = stream[index:limit]
            # Embedded leading spaces can widen a right-aligned tariff's box.
            marks_rows = [(i, match) for i, row in enumerate(raw)
                          if (match := MARK.fullmatch(row.text)) and
                          (row.box.x0 > specs[row.page][0].x1 - 125 or
                           row.box.x1 > specs[row.page][0].x1 - 20)]
            parent = label.partition('.')[0]
            if not marks_rows and '.' not in label and next_row is not None and label_positions[cursor+1][1].startswith(label+'.'):
                stems[parent] = pending+raw
                pending = []
                continue
            if not marks_rows and label in objective_numbers and {row.text[0] for row in raw if CHOICE.match(row.text)} == set('ABCD'):
                units.append({'label':label, 'parent':parent, 'marks':1, 'tariff_basis':'objective_answer_key',
                              'text':' '.join(row.text for row in raw[1:]), 'rows':raw, 'intro':pending,
                              'page':label_row.page+1, 'multiple_choice':True})
                pending = []
                continue
            if len(marks_rows)!=1:
                issues.append(f'{label}: saw {len(marks_rows)} printed tariffs')
                pending=[]
                continue
            m_index, m = marks_rows[0]
            own, next_pending = post_tariff(raw[:m_index+1],raw[m_index+1:],next_row,specs[label_row.page][0])
            actual = raw[:m_index+1] + own
            prompt = ' '.join(row.text for row in raw[1:m_index] + own)
            units.append({'label':label,'parent':parent,'marks':int(m[1]),'text':prompt,
                          'rows':actual,'intro':pending,'page':label_row.page+1,
                          'multiple_choice':label in objective_numbers or bool(MCQ.search(prompt)) or
                          {row.text[0] for row in raw if CHOICE.match(row.text)} == set('ABCD')})
            pending = next_pending

        labels = [u['label'] for u in units]
        issues.extend(f'{label}: repeated scored label' for label, count in Counter(labels).items()
                      if count > 1)
        previous = {}
        for unit_index,unit in enumerate(units):
            own_rows = unit.pop('rows')
            intro = unit.pop('intro')
            stem = stems.get(unit['parent'],[])
            introductions = source_regions(doc,specs,stem)
            lead_in = source_regions(doc,specs,intro)
            figures = figure_bands(doc,specs,stem+intro+own_rows)
            removal = any(REMOVED.search(row.text) for row in stem+intro+own_rows)
            refs = {f'{kind.lower()} {number.lower()}' for kind,number in FIGURE.findall(unit['text'])}
            refs.update((context_refs or {}).get(unit['label'], []))
            context = []
            for ref in sorted(refs-figures.keys()):
                if ref in previous:
                    status,regions = previous[ref]
                    context.extend(regions)
                    removal |= status=='removed'
            earlier = [u for u in units[:unit_index] if u['parent']==unit['parent']]
            dependencies = []
            if earlier and (dependency := DEPENDENCY.search(unit['text'])):
                specified = {canonical_label(ref) for ref in NUM_REF.findall(unit['text'])}
                dependencies = [u['label'] for u in earlier if u['label'] in specified]
                if not specified and not re.search(r'\b(?:plot|draw|sketch|complete|construct)\b',unit['text'][:dependency.start()],re.I):
                    dependencies = [earlier[-1]['label']]
            previous.update(figures)
            unit.update(regions=source_regions(doc,specs,own_rows), stem_regions=introductions,
                        lead_in_regions=lead_in, context_regions=merge_regions(introductions+lead_in+context),
                        dependencies=dependencies, removed=removal)
    return {'units':units,'issues':issues,'expected_marks':expected,'duration_minutes':duration}

"""Add theme tags to Edexcel GCSE language banks that are tagged only by skill.

Each question keeps its skill point (listening/reading/writing/translation, tier) and
gains a theme point when keyword rules on its title (preview_text) and the OCR text of
its image (tools/tagging/ocr_cache, made with ocr_question_text.py --all) find one.
Questions with no clear theme keep the skill point only. Theme points are added to the
spec as a "Themes" section ahead of the skills.

Usage: python3 tools/tagging/tag_mfl_themes.py [--write] [--show N]
"""
import collections, json, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from textclf import DATA, pack_files, dump_like

WRITE = '--write' in sys.argv
SHOW = int(sys.argv[sys.argv.index('--show') + 1]) if '--show' in sys.argv else 0

# 2024 specification (first exams 2026): French 1FR1, German 1GN1, Spanish 1SP1
NEW = [
 ('1', 'My personal world', r'famil|friend|brother|sister|mother|father|parent|grand|relationship|personality|equality|wedding|marri|pet|birthday|my friend|ami|famille|frère|soeur|sœur|freund|familie|bruder|schwester|amig|familia|herman|madre|padre'),
 ('2', 'Lifestyle and wellbeing', r'health|healthy|diet|food|eat|meal|restaurant|sport|exercise|fitness|sleep|stress|wellbeing|smok|illness|doctor|santé|manger|nourriture|gesund|essen|sport|salud|comida|comer|deporte'),
 ('3', 'My neighbourhood', r'town|city|village|neighbourhood|local area|region|house|home|where (i|you) live|shop|market|environment|planet|recycl|pollution|park|ville|quartier|maison|stadt|dorf|haus|umwelt|ciudad|pueblo|barrio|casa|medio ambiente'),
 ('4', 'Media and technology', r'social media|internet|online|phone|mobile|app\b|technolog|computer|video|television|\btv\b|film|cinema|music|concert|streaming|game|gaming|réseaux|portable|handy|fernseh|móvil|redes sociales|tecnolog|película'),
 ('5', 'Studying and my future', r'school|study|studying|subject|teacher|lesson|exam|homework|university|college|career|job|work|future|apprentice|volunteer|école|collège|lycée|travail|métier|schule|lehrer|beruf|arbeit|colegio|instituto|trabajo|futuro'),
 ('6', 'Travel and tourism', r'holiday|travel|tourist|tourism|trip|journey|visit|hotel|campsite|beach|destination|train|plane|transport|abroad|festival|sightseeing|vacances|voyage|urlaub|reise|vacaciones|viaje|turismo'),
]
# 2016 specification: Arabic 1AA0, Chinese 1CN0, Italian 1IN0, Urdu 1UR0
OLD = [
 ('1', 'Identity and culture', r'famil|friend|brother|sister|mother|father|parent|grand|relationship|personality|daily routine|food|meal|restaurant|sport|music|film|cinema|television|\btv\b|social media|internet|technolog|phone|festival|celebrat|custom|tradition|reading|book|hobb|free time|wedding|birthday|famiglia|amic|cibo|musica|festa'),
 ('2', 'Local area, holiday and travel', r'holiday|travel|tourist|tourism|trip|journey|hotel|campsite|beach|destination|train|plane|transport|weather|booking|reservation|town|city|village|region|local area|shop|market|directions|sightseeing|restaurant booking|vacanz|viaggi|città|paese'),
 ('3', 'School', r'school|subject|teacher|lesson|class|exam|homework|uniform|timetable|exchange|trip with school|scuola|insegnant|materi|lezion'),
 ('4', 'Future aspirations, study and work', r'future|career|job|work|university|college|study abroad|apprentice|ambition|graduat|employ|course|lavoro|universit|futuro|carriera'),
 ('5', 'International and global dimension', r'environment|pollution|recycl|climate|global|charity|volunteer|poverty|homeless|campaign|protest|world|international|sporting event|olympic|world cup|ambient|inquinament|volontari|benefic'),
]
SUBJECTS = {
 'EDX_GCSE_FREN_1FR1': ('EDX_1FR1', NEW, None), 'EDX_GCSE_GERM_1GN1': ('EDX_1GN1', NEW, None),
 'EDX_GCSE_SPAN_1SP1': ('EDX_GCSE_SPAN', NEW, {'1': 'EDX_GCSE_SPAN_T1_1.1', '2': 'EDX_GCSE_SPAN_T2_2.1', '3': 'EDX_GCSE_SPAN_T3_3.1',
                                               '4': 'EDX_GCSE_SPAN_T4_4.1', '5': 'EDX_GCSE_SPAN_T5_5.1', '6': 'EDX_GCSE_SPAN_T6_6.1'}),
 'EDX_GCSE_ARAB_1AA0': ('EDX_1AA0', OLD, None), 'EDX_GCSE_CHIN_1CN0': ('EDX_1CN0', OLD, None),
 'EDX_GCSE_ITAL_1IN0': ('EDX_1IN0', OLD, None), 'EDX_GCSE_URDU_1UR0': ('EDX_1UR0', OLD, None),
}
NOISE = re.compile(r'traditional\s*/\s*full\s*characters|simplified\s*characters|(foundation|higher) (listening|reading|writing)|question \d+\w*|if you choose question[^.]*\.|put a cross in the box|'
                   r'answer the questions? in english|you must answer|do not write|total for question|\(\d+\)|marks?\b', re.I)


def themes_of(text, themes):
    sc = collections.Counter()
    for code, _, rx in themes:
        n = len(re.findall(rx, text, re.I))
        if n:
            sc[code] = n
    if not sc:
        return None
    (best, n), *rest = sc.most_common(2)
    if rest and rest[0][1] == n:  # tie: no clear theme
        return None
    return best


def main():
    for sid, (stem, themes, fixed_ids) in SUBJECTS.items():
        ocr_path = Path(__file__).parent / 'ocr_cache' / f'{sid}.json'
        ocr = json.loads(ocr_path.read_text()) if ocr_path.exists() else {}
        tid = (lambda c: fixed_ids[c]) if fixed_ids else (lambda c: f'{stem}_TH_{c}')
        packs = [(f, f.read_text()) for f in pack_files(sid)]
        cov = collections.Counter(); n = 0; sample = []
        out = []
        for f, raw in packs:
            d = json.loads(raw)
            for q in d['questions']:
                n += 1
                text = NOISE.sub(' ', (q.get('preview_text') or '') + ' ' + ocr.get(q['question_id'], ''))
                code = themes_of(text, themes)
                skills = [p for p in q['primary_spec_points'] if not re.search(r'_TH_\d$|_T\d_\d\.1$', p)]
                if code:
                    cov[code] += 1
                    q['primary_spec_points'] = [tid(code)] + skills
                    prov = q.setdefault('provenance', {})
                    prov['theme_basis'] = 'keyword rules on question title and OCR text'
                else:
                    q['primary_spec_points'] = skills
                sample.append((code, (q.get('preview_text') or '')[:70], ocr.get(q['question_id'], '')[:60]))
            out.append((f, raw, d))
        print(f'{sid}: {n} questions, themed {sum(cov.values())}:', dict(sorted(cov.items())))
        if SHOW:
            random.seed(2)
            for s in random.sample(sample, min(SHOW, len(sample))):
                print('   ', s)
        if not WRITE:
            continue
        for f, raw, d in out:
            f.write_text(dump_like(raw, d))
        if not fixed_ids:
            sp = DATA / 'specs' / f'{sid}.json'
            spec = json.loads(sp.read_text())
            spec['sections'] = [s for s in spec['sections'] if s['id'] != f'{stem}_THEMES']
            spec['sections'].insert(0, {'id': f'{stem}_THEMES', 'code': 'TH', 'title': 'Themes', 'topics': [
                {'id': f'{stem}_TH', 'code': 'TH', 'title': 'Themes',
                 'points': [{'id': tid(c), 'code': c, 'title': t} for c, t, _ in themes if cov[c]]}]})
            if 'point_order' in spec:
                spec['point_order'] = [tid(c) for c, _, _ in themes if cov[c]] + [p for p in spec['point_order'] if '_TH_' not in p]
            spec['theme_basis'] = 'Edexcel GCSE theme tags from keyword rules on question titles and OCR text (tools/tagging/tag_mfl_themes.py)'
            sp.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()

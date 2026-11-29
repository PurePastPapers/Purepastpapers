#!/usr/bin/env python3
"""Draft learning-outcome tags, difficulty and summaries for Cambridge Technical units.

Usage: tags.py RESEARCH [--only PAPER ...]
Writes RESEARCH/reviews/<PAPER>.json. Scores each learning outcome with weighted
specification vocabulary over the unit's own words (x3), its printed lead-in (x1) and its
official mark-scheme rows (x1). Reviewed corrections in tools/ctec/tag-overrides.json
replace a draft, and every unit is then model-reviewed (reviewer_type: model).
"""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
from schemes import scheme_regions  # noqa: E402

V = {  # outcome -> [(regex, weight)]
    'OCR_L3BUS_U1_LO1': [(r'sole trader|partnership(?! act)|private limited|public limited|\bplc\b|\bltd\b|franchise|social enterprise|charit|co-?operative|not.for.profit|community interest|\bcic\b', 3),
                         (r'primary|secondary|tertiary|public sector|private sector|third sector|legal (status|structure|ownership|form)|form of ownership|liability|ownership', 3),
                         (r'objective|aim|survival|growth|market share|being enterprising|own boss|reputation', 1)],
    'OCR_L3BUS_U1_LO2': [(r'functional area|function(s)? (of|in) |human resources|\bhr\b|finance (function|department)|marketing (function|department)|operations( management)?|customer service|business support|research and development|\br&d\b|procurement|purchasing|interrelat|work together', 3)],
    'OCR_L3BUS_U1_LO3': [(r'organisational structure|organisation(al)? chart|hierarch|flat structure|tall structure|matrix|span of control|chain of command|centralis|decentralis|delegat|empower|division of work|communication path|accountab|authority|layers|levels of hierarchy|line manager|subordinate|same status', 3)],
    'OCR_L3BUS_U1_LO4': [(r'break.?even|margin of safety|cash.?flow|net cash|income statement|statement of financial position|gross profit|net profit|profit|loss|revenue|fixed cost|variable cost|costs?\b|assets?|liabilit(y|ies) \(|inventory|trade (payables|receivables)|financial (health|statement|information)|calculate', 2)],
    'OCR_L3BUS_U1_LO5': [(r'stakeholder|shareholder|pressure group|local community|employees.{0,20}objective|conflict|lenders|suppliers|investors|trade union', 3)],
    'OCR_L3BUS_U1_LO6': [(r'external|pestle|political|economic|social factor|technolog|legal|legislation|\bact\b|consumer rights|consumer protection|equality|health and safety|data protection|minimum wage|interest rate|exchange rate|inflation|unemployment|taxation|ethic|sustainab|environment(al|ally)|recycl|carbon|fair ?trade|corporate social|csr|competitor|competition|disposable income|recession|demographic|planning permission', 2)],
    'OCR_L3BUS_U1_LO7': [(r'business plan|why businesses plan|plan(ning)? ', 2), (r'source(s)? of finance|savings|reserves|overdraft|\bloan|mortgage|credit card|hire purchase|trade credit|venture capital|share issue|crowd.?fund|unique selling|usp|business idea|risk|failure', 3)],
    'OCR_L3BUS_U1_LO8': [(r'swot|strength|weakness|opportunit|threat|performance|benchmark|success|industr(y|ial) average|trend|target|kpi|improve (business )?performance|compar', 2)],
    'OCR_L3BUS_U2_LO1': [(r'confidential|data protection|gdpr|\bbcc\b|authori[sz]|escalat|password|it security|unauthorised|health and safety|equal opportunit|equality|dress code|punctual|appearance|professional behaviour|code of practice|copyright|plagiar|checking|proofread|accuracy|protocol|legislation|contract of employment|sickness|consumer protection', 3)],
    'OCR_L3BUS_U2_LO2': [(r'meeting|venue|conferenc|travel|train|flight|timetable|journey|accommodation|hotel|room|catering|refreshment|diary|availability|resource pack|visitor badge|itinerar', 3)],
    'OCR_L3BUS_U2_LO3': [(r'invoice|purchase order|credit note|statement of account|petty cash|requisition|expense(s)? claim|claim form|agenda|minutes|notice of meeting|document|\bvat\b|form\b|reimburse', 3)],
    'OCR_L3BUS_U2_LO4': [(r'priorit|urgent|important|deadline|to.do list|time management|order of|rank|schedule|first', 3)],
    'OCR_L3BUS_U2_LO5': [(r'communicat|email|e-mail|letter|memo|press release|report|social media|presentation|questionnaire|survey|poster|newsletter|website|leaflet|tone|house style|format|layout|draft|written|verbal|telephone|text message|notice', 3)],
    'OCR_L3BUS_U3_LO1': [(r'strategic|tactical|operational decision|type(s)? of (business )?decision|criteri|attitude to risk|risk|ethic|core competenc|opportunity cost|uncertaint|internal stakeholder|external stakeholder|qualitative|quantitative|historic|forecast(ed)? data|primary research|secondary research|validity|reliab|bias|relevance|degree of detail|up to date|currency|complexity|quality of decision|consultan|communicat|ansoff', 3)],
    'OCR_L3BUS_U3_LO2': [(r'break.?even|margin of safety|contribution|cash.?flow|payback|average rate of return|\barr\b|net present value|\bnpv\b|investment appraisal|gross profit|net profit|profit(ability)? ratio|profit margin|revenue|costs?\b|special order', 3)],
    'OCR_L3BUS_U3_LO3': [(r'workforce|recruit|training|induction|redundan|absentee|labour turnover|staff turnover|productivity|skills|motivat|retention|employees|staff|human resource|\bhr\b|outsourc|flexible working|part-time|full-time|employ', 2)],
    'OCR_L3BUS_U3_LO4': [(r'market research|marketing|market segment|segmentation|sample|sampling|questionnaire|focus group|marketing mix|4ps|product|price|pricing|place|promotion|boston matrix|product life cycle|market share|competitor|customer|brand|target market|demand', 2)],
    'OCR_L3BUS_U3_LO5': [(r'project|gantt|critical path|change management|resist(ance)? to change|change|resource|capacity|stock|inventory|supply chain|supplier|contingency|implementation|lewin|kotter|timescale|milestone', 2)],
    'OCR_L3BUS_U3_LO6': [(r'decision tree|swot|pest|force field|fishbone|ishikawa|scenario planning|expected value|recommend|justify|which (one )?of the (three )?options|option \d (should|would)|cost.?benefit|decision.making tool', 3)],
    'OCR_L3SPORT_U1_LO1': [(r'skelet|bone|joint|synovial|cartilage|ligament|vertebra|cranium|sternum|rib|scapula|clavicle|humerus|radius|ulna|femur|tibia|fibula|patella|pelvis|carpal|tarsal|flexion|extension|abduction|adduction|rotation|circumduction|pronation|supination|plantar|dorsi|hinge|ball and socket|pivot|condyloid|saddle|gliding|osteopor|bone density|menisc|bursa|synovial fluid', 3)],
    'OCR_L3SPORT_U1_LO2': [(r'muscle|muscular|agonist|antagonist|fixator|isometric|isotonic|concentric|eccentric|fibre type|slow oxidative|fast oxidative|fast glycolytic|deltoid|latissimus|pectoralis major|trapezius|teres major|biceps|triceps|pronator|supinator|rectus abdomin|erector spinae|oblique|iliopsoas|gluteus|adductor|rectus femoris|vastus|hamstring|semimembranosus|semitendinosus|tibialis|gastrocnemius|soleus|hypertrophy|doms', 3)],
    'OCR_L3SPORT_U1_LO3': [(r'heart|cardiac|cardiovascular|stroke volume|heart rate|blood|artery|arteries|vein|capillar|atri|ventric|valve|aorta|vena cava|pulmonary (artery|vein)|blood pressure|systolic|diastolic|vasoconstrict|vasodilat|vascular shunt|bradycardia|red blood cell|haemoglobin|platelet|plasma|white blood|sa node|av node|bundle of his|purkinje|conduction', 3)],
    'OCR_L3SPORT_U1_LO4': [(r'lung|respirat|breath|inspiration|expiration|diaphragm|intercostal|alveol|bronch|trachea|larynx|pharynx|nasal|gaseous exchange|partial pressure|tidal volume|vital capacity|minute ventilation|residual volume|oxygen uptake|scalene|sternocleidomastoid|pectoralis minor|pleura', 3)],
    'OCR_L3SPORT_U1_LO5': [(r'energy system|atp|phosphocreatine|\bpc\b|alactic|lactic|lactate|glycoly|aerobic|anaerobic|krebs|electron transport|glucose|glycogen|oxygen debt|epoc|recovery|fuel|fats?\b|carbohydrate', 3)],
    'OCR_L3SPORT_U3_LO1': [(r'sport england|uk sport|national governing bod|\bngbs?\b|department for|dcms|culture, media|department of health|department for education|lottery|sport and recreation alliance|active partnership|county sport|local council|local authorit|youth sport trust|afpe|cimspa|activity alliance|disability sport|ndso|international (governing|olympic)|\bioc\b|fifa|uefa|federation|european|\beu\b|organisation(s)? (involved|in)|roles? (and|of) .{0,40}organisation|interact|rules and regulations|funding', 3)],
    'OCR_L3SPORT_U3_LO2': [(r'sports development|continuum|foundation|participation|performance level|excellence|elite|target group|barrier|ethnic|disab|women|girls|older|age group|inactive|sports development officer|coach|leader|pe teacher|official|values|fair play|inclusion|social policy|crime|obesity|progression|talent', 2)],
    'OCR_L3SPORT_U3_LO3': [(r'measur|survey|active (people|lives)|clubmark|swimmark|benchmark|quality scheme|self.?assessment|external assessment|impact on society|data|monitor|evaluat|success of', 3)],
    'OCR_L3SPORT_U3_LO4': [(r'initiative|scheme|programme|campaign|event|olympic|paralympic|commonwealth|world cup|legacy|hosting|host|partnership|outreach|festival|this girl can|satellite club|school games|change4life|parkrun|sponsor|media|deliver(ing)? sports development|method(s)? of deliver|promot', 2)],
}
UNIT_OF = lambda lo: lo.rsplit('_', 1)[0]
COMMAND_EASY = re.compile(r'^(\(?[a-z]{1,4}\)\s*)*(identify|state|name|give|circle|complete|tick|put a tick|which|what|who|define|draw a line|label|underline)', re.I)
COMMAND_HARD = re.compile(r'\b(evaluate|analyse|discuss|justify|recommend|assess|to what extent)\b', re.I)


def clean(text):
    text = re.sub(r'\.{4,}', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    text = re.sub(r'^\d{1,2}\s+', '', text)
    text = re.sub(r'^(\([a-z]{1,4}\)\s*)+', '', text)
    text = re.sub(r'\s*\[\s*\d+\s*\]\s*$', '', text)
    return text


def summary(unit):
    text = clean(unit['text'])
    return (text[:220].rsplit(' ', 1)[0] + '…') if len(text) > 220 else text


def difficulty(unit):
    text = clean(unit['text'])
    m = unit['marks']
    if unit.get('multiple_choice') or (m <= 2 and not COMMAND_HARD.search(text)):
        return 'easy', f'{m} mark{"s" if m != 1 else ""}: recall or single-point response'
    if m >= 8 or COMMAND_HARD.search(text) and m >= 6:
        return 'hard', f'{m}-mark extended response requiring analysis and evaluation'
    if COMMAND_EASY.match(text) and m <= 4:
        return 'easy', f'{m} marks: identify or state several points'
    return 'medium', f'{m} marks: explanation, description or calculation in context'


def score(unit_code, texts):
    out = {}
    for lo, rules in V.items():
        if not lo.startswith(unit_code):
            continue
        s = 0.0
        for text, w in texts:
            low = text.lower()
            for rx, rw in rules:
                s += w * rw * len(re.findall(rx, low))
        out[lo] = s
    return out


def scheme_text(ms, regions):
    import pdfplumber
    parts = []
    with pdfplumber.open(ms) as pdf:
        for g in regions:
            page = pdf.pages[g['page'] - 1]
            l, t, r, b = g['bbox']
            parts.append(page.crop((l * page.width, t * page.height, r * page.width, b * page.height)).extract_text() or '')
    return ' '.join(parts)


def draft(paper, research, overrides):
    pid = paper['paper_id']
    cand = json.loads((research / 'candidates' / f'{pid}.json').read_text())
    ms = research / 'sources' / paper['documents']['mark_scheme']['file_name']
    schemes, _ = scheme_regions(ms, [u['label'] for u in cand['units']])
    prefix = 'OCR_L3BUS' if 'BUS' in pid else 'OCR_L3SPORT'
    unit_code = f"{prefix}_{paper['unit']}"
    units = []
    for u in cand['units']:
        lead = ' '.join(cand['context'][k]['text'] for k in u.get('context', []) if not k.startswith('P') and k in cand['context'])
        stext = scheme_text(ms, schemes[u['label']]['regions']) if u['label'] in schemes else ''
        sc = score(unit_code, [(u['text'], 3), (lead, 1), (stext, 1)])
        ranked = sorted(sc.items(), key=lambda kv: -kv[1])
        top, val = ranked[0]
        second = ranked[1] if len(ranked) > 1 else (None, 0)
        crossover = [second[0]] if second[1] >= 0.6 * val and second[1] > 0 else []
        diff, basis = difficulty(u)
        entry = {'label': u['label'], 'primary': [top], 'crossover': crossover, 'difficulty': diff,
                 'difficulty_basis': basis, 'summary': summary(u),
                 'confidence': 'low' if val == 0 or second[1] >= 0.9 * val else 'ok',
                 'scores': {k[-3:]: round(v, 1) for k, v in ranked if v}}
        o = overrides.get(pid, {}).get(u['label'])
        if o:
            entry.update({k: v for k, v in o.items() if k in ('primary', 'crossover', 'difficulty', 'difficulty_basis', 'summary')})
            entry['confidence'] = 'reviewed'
        units.append(entry)
    review = {'paper_id': pid, 'reviewer_type': 'model', 'source_sha256': cand['source_sha256'], 'units': units}
    (research / 'reviews').mkdir(parents=True, exist_ok=True)
    (research / 'reviews' / f'{pid}.json').write_text(json.dumps(review, ensure_ascii=False, indent=1) + '\n')
    return pid, sum(u['confidence'] == 'low' for u in units), len(units)


def main():
    import concurrent.futures
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('research', type=Path)
    ap.add_argument('--only', nargs='*')
    a = ap.parse_args()
    inv = json.loads((REPO / 'data/imports/ctec/inventory.json').read_text())['papers']
    path = HERE / 'tag-overrides.json'
    overrides = json.loads(path.read_text()) if path.exists() else {}
    jobs = [p for p in inv if not a.only or any(o in p['paper_id'] for o in a.only)]
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        for pid, low, n in pool.map(draft, jobs, [a.research] * len(jobs), [overrides] * len(jobs)):
            print(pid, n, 'units', low, 'low confidence')


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Draft learning-outcome tags, difficulty and summaries for Cambridge Nationals units.

Usage: tags.py RESEARCH [--only PAPER ...]
Writes RESEARCH/reviews/<PAPER>.json. Scores each learning outcome with weighted
specification vocabulary over the unit's own words (x3), its printed lead-in (x1) and its
official mark-scheme rows (x1). Reviewed corrections in tools/cnat/tag-overrides.json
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

ST = 'OCR_CNSPST_TA'
SC = 'OCR_CNSPSC_TA'
V = {  # leaf -> [(regex, weight)]
    ST + '1_1.1': [(r'user group|ethnic|gender|retired|famil(y|ies) with|carers?\b|single parent|disabilit|teenager|young child|working (full|part)|people who work|lgbt|older people', 3)],
    ST + '1_1.2': [(r'barrier|prevent .{0,30}(taking part|participat)|lack of (time|money|transport|role model|awareness|access)|cost|work commitments|family commitments|childcare', 3)],
    ST + '1_1.3': [(r'solution|overcome|reduce the barrier|make (it )?(easier|more accessible)|crèche|creche|subsidi|discount|concession|women.only|taster session|flexible (times|timing)', 3)],
    ST + '1_1.4': [(r'popularity|popular|media coverage|role models?|success of (the )?national|participation (in|increase)|increase participation|factors? (that|which) (can )?(increase|affect)|acceptability|provision|environment|climate|cultur', 2)],
    ST + '1_1.5': [(r'emerging|new sports?|growth of|pickleball|padel|footgolf|e-?sports|ultimate frisbee|walking football|parkour|teqball|tchoukball', 3)],
    ST + '2_2.1': [(r'sport(ing)? values?|team spirit|fair play|citizenship|tolerance|respect|inclusion|national pride|excellence|character', 3)],
    ST + '2_2.2': [(r'olympi|paralympi|ioc\b|ipc\b|creed|motto|symbol|rings|courage|determination|inspiration|equality|friendship', 3)],
    ST + '2_2.3': [(r'initiative|campaign|kick it out|rainbow laces|this girl can|we are undefeatable|join the movement|get set|school games|sport relief|respect campaign|racism', 3)],
    ST + '2_2.4': [(r'etiquette|sportsmanship|gamesmanship|spectator|shake hands|kick(ing)? the ball out|deviance|cheat|unwritten rules|sporting behaviour|code of conduct|hooligan|crowd', 3)],
    ST + '2_2.5': [(r'performance enhancing|\bpeds?\b|drug|doping|wada|ukad|whereabouts|steroid|stimulant|blood doping|banned substance|testing', 3)],
    ST + '3_3.1': [(r'major sporting event|regular event|one.off|scheduling|scheduled|annual|every four years|regular(ly)?|world cup|wimbledon|tour de france|commonwealth', 2)],
    ST + '3_3.2': [(r'bid(ding)?|pre.event|before the event|planning|construction|build(ing)? (of )?(new )?(stadium|facilit|venue)|cost of hosting', 3)],
    ST + '3_3.3': [(r'host(ing)?|legacy|during the event|after the event|tourism|tourist|economic|regenerat|infrastructure|transport|security|terror|jobs|employment|white elephant|national pride|feel.good', 2)],
    ST + '4_4.1': [(r'national governing bod|\bngbs?\b|governing body|the fa\b|rfu|lta|england netball|england hockey|british cycling|promot(e|ing) (participation|the sport)|coaching (and|&) officiat|elite (performers|athletes)|talent|facilit|funding|insurance|rules|regulations|tournaments?|competition|lobby', 2)],
    ST + '5_5.1': [(r'technology|hawk.?eye|\bvar\b|\btmo\b|goal.?line|tracking|gps|wearable|smart watch|heart rate monitor|video analysis|app\b|equipment|clothing|footwear|prosthetic|wheelchair|spectator|stadium|screen|replay', 2)],
    ST + '5_5.2': [(r'positive (and|or) negative|negative effects?|disadvantage|advantage|impact of technology|cost of technology|reliab|delay|flow of the game|unfair', 2)],
    SC + '1_1.1': [(r'extrinsic|coach(ing)?|instruct|supervis|officiat|referee|umpire|environment|weather|playing surface|surface|equipment|protective|clothing|footwear|contact sport|type of activity|rules|safety', 2)],
    SC + '1_1.2': [(r'intrinsic|individual variable|age\b|years old|experience|level of fitness|fitness level|flexibility|warm.up|previous injur|nutrition|hydration|sleep|body (shape|type)|posture|alignment|psychological|motivation|aggression|arousal|anxiety|muscle imbalance|technique', 2)],
    SC + '2_2.1': [(r'warm.up|pulse rais|mobilit|dynamic stretch|skill rehearsal|mobility|component(s)? of a warm', 3)],
    SC + '2_2.2': [(r'benefits? of (a )?warm|warm.up.{0,40}(benefit|reduce|increase)|psychological benefit|focus|mental rehearsal|arousal|muscle temperature|elasticity|blood flow|heart rate|oxygen', 2)],
    SC + '2_2.3': [(r'cool.?down|gradual(ly)? (lower|reduc)|static stretch|component(s)? of a cool', 3)],
    SC + '2_2.4': [(r'benefits? of (a )?cool|lactic acid|waste products?|doms|delayed onset|muscle soreness|blood pooling|heart rate (return|back)', 3)],
    SC + '3_3.1': [(r'acute|fracture|dislocation|sprain|strain|concussion|abrasion|graze|blister|cut|contusion|bruise|torn|ligament|haematoma|achilles (rupture|tear)', 2)],
    SC + '3_3.2': [(r'chronic|overuse|tendonitis|tennis elbow|golfer.?s elbow|shin splints|stress fracture|achilles tendonitis|rotator cuff|repetitive', 3)],
    SC + '4_4.1': [(r'safety check|risk assessment|control measure|emergency action plan|\beap\b|reduce the risk|prevent(ion)? injur|before and during|first aid kit|protective equipment|weather|venue|check(ing)? (the )?(equipment|surface)', 2)],
    SC + '4_4.2': [(r'saltaps|price\b|protection|rest\b|ice\b|compress|elevat|dr ?abc|recovery position|cpr|defibrillat|\baed\b|treat|treatment|first aid|stretcher|splint|sling|cold therapy|heat therapy|contrast therapy|rehabilitat|physio|sports massage|hydrotherapy|response', 2)],
    SC + '5_5.1': [(r'asthma|inhaler|wheez|breathless|airway', 3)],
    SC + '5_5.2': [(r'diabet|insulin|blood sugar|glucose|hypoglyc|hyperglyc|thirst', 3)],
    SC + '5_5.3': [(r'epilep|seizure|fit\b|convuls', 3)],
    SC + '5_5.4': [(r'sudden cardiac|\bsca\b|cardiac arrest|heart attack|defibrillat|cpr', 3)],
    SC + '5_5.5': [(r'hypotherm|hypertherm|heat stroke|heat exhaustion|dehydrat|hydrat|concussion|medical condition|sickle|anaphyla|allerg', 2)],
}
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
    schemes, _ = scheme_regions(ms, [u['label'] for u in cand['units']], start_page=(paper.get('scheme_start_page') or 1) - 1)
    unit_code = ST if 'J829' in pid else SC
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
                 'scores': {k.rsplit('_', 1)[1]: round(v, 1) for k, v in ranked if v}}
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
    inv = json.loads((REPO / 'data/imports/cnat/inventory.json').read_text())['papers']
    path = HERE / 'tag-overrides.json'
    overrides = json.loads(path.read_text()) if path.exists() else {}
    jobs = [p for p in inv if not a.only or any(o in p['paper_id'] for o in a.only)]
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        for pid, low, n in pool.map(draft, jobs, [a.research] * len(jobs), [overrides] * len(jobs)):
            print(pid, n, 'units', low, 'low confidence')


if __name__ == '__main__':
    main()

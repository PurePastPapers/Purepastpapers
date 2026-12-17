"""Replay four prompt alternatives and figure data against the two public AQA PDFs.

Run from the repository root with the directory containing the recorded PDFs.
The charts have labelled axes. No raw dataset was supplied. Table entries are
approximate positions read from the printed paths, without trend statements.
"""
from bisect import bisect
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

import fitz

PAPER = 'AQA_7037_2023_JUNE_02'
REVIEW = json.loads(Path('data/imports/geography/figure-crops.json').read_bytes())[PAPER]


def official(folder, kind, expected):
    path = folder / f'{PAPER}-{kind}.pdf'
    assert sha256(path.read_bytes()).hexdigest() == expected
    return fitz.open(path)


def scatter(page):
    # Vector drawing index to country, matched visually to the printed labels on p. 6.
    countries = {
        32:'Nigeria', 33:'Egypt', 34:'Morocco', 35:'South Africa', 36:'Ethiopia',
        37:'Burkina Faso', 38:'Kenya', 39:'Zimbabwe', 40:'Mali', 41:'Iran',
        42:'Singapore', 43:'Japan', 44:'Indonesia', 45:'China', 46:'Vietnam',
        47:'India', 48:'Sri Lanka', 49:'Poland', 50:'Italy', 51:'Germany',
        52:'Spain', 53:'Sweden', 54:'Russia', 55:'USA', 56:'Mexico', 57:'Haiti',
        58:'Honduras', 59:'Cuba', 60:'El Salvador', 66:'Brazil', 67:'Peru',
        68:'Argentina', 102:'Niger', 103:'Liberia', 104:'Democratic Republic of Congo',
        106:'Cambodia'
    }
    colours = {(1,1,1):'Africa', (.4,.8,.8):'Asia', (.2,.4,.7):'Europe',
               (.9,.3,.3):'North America', (.1,.1,.1):'South America'}
    chart = page.get_drawings()
    assert set(countries) == {i for i,v in enumerate(chart) if v['items'][0][0]=='c' and v['rect'].y1<335}
    ticks = [158.4] + [segment[1].x for segment in chart[3]['items']]
    values = [600,1000,2000,5000,10000,20000,50000,100000]
    assert len(ticks)==len(values)
    result = []
    for index,country in countries.items():
        mark = chart[index]
        x,y = tuple((mark['rect'].tl + mark['rect'].br)/2)
        region = colours[tuple(round(v,1) for v in mark['fill'])]
        k = bisect(ticks,x)-1
        fraction = (x-ticks[k])/(ticks[k+1]-ticks[k])
        dollars = values[k]*(values[k+1]/values[k])**fraction
        urban = 100*(328.8-y)/(328.8-151.9)
        result.append([country,region,int(float(f'{dollars:.2g}')),round(urban)])
    return sorted(result)


def ordinate(polygon, x, base):
    # Follow only the upper edges, without the closing line of the fill.
    points = [segment[1] for segment in polygon['items']]
    if abs(points[0].x-points[1].x)<.02:
        points = points[1:]
    if abs(points[-1].x-points[-2].x)<.02:
        points = points[:-1]
    if points[0].x > points[-1].x:
        points.reverse()
    assert all(b.x>a.x for a,b in zip(points,points[1:]))
    if x<points[0].x-.5 or x>points[-1].x+.5:
        return base
    if x<=points[0].x:
        return points[0].y
    if x>=points[-1].x:
        return points[-1].y
    for a,b in zip(points,points[1:]):
        if a.x<=x<=b.x:
            return a.y+(b.y-a.y)*(x-a.x)/(b.x-a.x)
    raise ValueError('Missing position on printed path')


def areas(page):
    chart = page.get_drawings()
    months = 'May June July August September October November December January'.split()
    drought, energy = [], []
    # Drought axis spans May 2017 to a small portion of January 2018.
    for i in range(34):
        x = min(131.5+i*44.85/4,500.2)
        y = [ordinate(chart[j],x,329.5) for j in range(3,8)]
        bounds = [round(max(0,min(100,(329.5-v)*100/(329.5-144.9)))) for v in y]
        assert bounds == sorted(bounds,reverse=True)
        drought.append([months[i//4]+' '+['start','¼','½','¾'][i%4],*bounds])
    # The electricity graph has six equal year intervals between the printed ticks.
    for i in range(73):
        x = 130.50+379.0*i/72
        y = [ordinate(chart[j],x,630.1) for j in range(21,26)]
        bounds = [round((630.1-v)*3/(630.1-454.93),2) for v in y]
        # Where a layer has zero visible height the later paint covers its path.
        visible = [max(bounds[k:]) for k in range(len(bounds))]
        position = f'{2012+i//12}, {i%12}/12' if i<72 else 'End of 2017'
        energy.append([position,*visible])
    return drought,energy


def check(folder):
    text = REVIEW['text_alternatives']
    figures = text['figures']
    with official(folder, 'question_paper', REVIEW['question_source_sha256']) as paper:
        for label,n in [('3.2',17),('3.3',18),('5.2',33),('5.5',36)]:
            a,b = label.split('.')
            raw = ' '.join(paper[n-1].get_text().split())
            match = re.search(r'0 '+a+r' \. '+b+r' (.+?) \[\d+ marks\]',raw)
            assert match and match[1]==text['prompts'][label]
    with official(folder, 'insert', REVIEW['insert_source_sha256']) as insert:
        assert scatter(insert[5]) == figures['Figure 5']['data_table']['rows']
        transcript = [' '.join(v[4].split()) for v in insert[6].get_text('blocks') if 470<v[1]<780]
        assert transcript == figures['Figure 6b']['transcript']
        drought,energy = areas(insert[8])
        assert drought == figures['Figure 9a']['data_table']['rows']
        assert energy == figures['Figure 9b']['data_table']['rows']
    print('Four official prompts, article transcript and 143 plotted readings matched.')


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    check(Path(sys.argv[1]))

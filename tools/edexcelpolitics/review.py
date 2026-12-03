"""Model-reviewed tags against the original 9PL0 stems and specification headings.

Each row is in printed option order. A plus means two directly assessed
specification points; a slash adds explicit prerequisite points.
"""

from spec import CORE_IDEAS, NON_CORE_IDEAS

LABELS = {
    '2019': {
        '01': '4.1 3.3/3.1 1.3 2.4/2.2 SOC CON',
        '02': '1.3 3.3 4.3+4.4 2.2',
        '3A': '5.3+4.4/UKP_1.3+UKP_1.4 1.3/UKG_1.3 2.2+6.1/UKG_2.3 3.1+2.2 1.2+5.3+4.1 5.1',
        '3B': '2.2+2.3 4.2 6.3 1.2+4.3 3.1+3.3 5.2+5.5',
    },
    '2020': {
        '01': '4.1+4.2 2.1 1.3+1.4 3.3/3.1 LIB SOC',
        '02': '2.4 1.4/1.1 4.1 3.3',
        '3A': '2.2/UKG_2.4 3.1+3.2/UKG_3.1+UKG_3.3 5.2+6.1/UKP_2.2 3.2+5.2 1.2+1.4 4.2+4.6',
        '3B': '1.3 5.1+5.2 6.3 2.2+3.1 2.1+4.1 4.3+4.6',
    },
    '2021': {
        '01': '4.1+4.2 1.1+3.2/2.1 3.3+2.4 4.2 LIB CON',
        '02': '2.1+2.2 4.1+4.4 1.3 4.2+2.4',
        '3A': '1.1+1.2/UKG_1.1 4.1+4.2/UKG_4.1 2.2+6.1/UKG_2.2 2.3+5.2 3.4+1.3 4.5+2.2',
        '3B': '3.1+3.3 2.1 6.3/2.1+1.1 5.4+4.2 3.2+2.2 5.5+1.1',
    },
    '2022': {
        '01': '2.2+2.4 3.1+3.3 1.3+4.2 1.4 CON SOC',
        '02': '2.3+2.4 1.3 4.1 3.2',
        '3A': '2.2+1.2/UKG_2.4 5.3/UKP_1.3 3.1+6.1/UKG_3.1+UKG_3.3 3.1+2.2+4.1 2.2+4.4+4.6 5.3+5.2+5.1',
        '3B': '2.2+2.3 4.4+4.5 6.3 1.1+1.2+5.5+3.1 3.2+3.3 5.5+2.2+2.3',
    },
    '2023': {
        '01': '4.1 1.1 3.2 2.1 LIB SOC',
        '02': '1.1+1.4 3.3 2.1+2.2 2.4',
        '3A': '2.1+2.2/UKG_2.1+UKG_2.2 5.2/UKP_2.2 3.1+6.1/UKG_3.1 2.1+2.3 1.2+1.4 5.1+5.4',
        '3B': '3.1 4.4+4.5 6.3+6.5 1.2+1.4 1.1+5.5 2.1+3.1+3.2+3.3',
    },
    '2024': {
        '01': '2.2 3.2+1.1 1.3 4.1 LIB CON',
        '02': '2.1+2.2+1.4 1.2 4.4 2.4+4.2',
        '3A': '4.4/UKP_1.4 5.1+5.4/UKP_2.1 1.3+6.1/UKG_1.3 4.1+4.6 2.2+2.3 5.3+5.4',
        '3B': '3.2/ECO_1+ECO_2 2.2+2.3 6.3+6.4 4.1 1.3+1.4 3.1+3.3',
    },
    '2025': {
        '01': '1.4 1.3 2.2 4.1 SOC LIB',
        '02': '1.1+1.4 1.3+1.4 2.1+2.4 3.3',
        '3A': '4.1+4.3/UKG_4.1 2.2/UKG_2.3 1.1+1.2+6.1/UKG_1.1 1.3+1.4 2.2+3.4 4.4+4.6',
        '3B': '2.1 4.2 6.3 5.2+5.5 3.1+3.3+1.1 4.3',
    },
    'SAMPLE': {
        '01': '1.1 2.2+2.4 4.1 4.1 LIB SOC',
        '02': '1.3+1.4 1.2+1.4 4.4 2.4+4.2',
        '3A': '1.1+1.2/UKG_1.1 5.1+5.2/UKP_2.4+UKP_3.1 5.2+6.1/UKP_2.2 4.1+4.6 2.2+3.4 4.5',
        '3B': '2.2+2.3 3.1+3.3 6.3 1.2+1.3 5.4+5.5 4.2+4.3',
    },
}
NUMERIC_PREFIX = {'01': 'UKP', '02': 'UKG', '3A': 'USA', '3B': 'GLO'}


def tags(paper, sorted_questions):
    component = paper['component']
    ideas = {item[0] for item in CORE_IDEAS + NON_CORE_IDEAS}
    assigned = LABELS[str(paper['year'] or 'SAMPLE')][component].split()
    if component == '02':
        assigned += [item[0] for item in NON_CORE_IDEAS for _ in 'ab']
    out = {}
    for key, code in zip(sorted_questions, assigned, strict=True):
        if code in ideas:
            # Every ideas question tests an ideological proposition with
            # strand comparison and the printed named-thinker requirement.
            out[key] = ([f'{code}_1', f'{code}_2', f'{code}_3'], [])
            continue
        assessed, _, required = code.partition('/')
        def qualify(tag):
            return f'{NUMERIC_PREFIX[component]}_{tag}' if tag[0].isdigit() else tag
        out[key] = ([qualify(tag) for tag in assessed.split('+')],
                    [qualify(tag) for tag in required.split('+')] if required else [])
    return out

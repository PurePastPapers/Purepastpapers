"""Issue 3 9PL0 content headings, with printed codes qualified by component."""
from inventory import COURSE

SUBJECT = 'EDX_ALEVEL_POL_9PL0'
TITLES = {
    '01': 'UK Politics and Core Political Ideas',
    '02': 'UK Government and Non-core Political Ideas',
    '3A': 'Comparative Politics: USA',
    '3B': 'Comparative Politics: Global Politics',
}
UK_POL = [
    ('Democracy and participation', [
        'Current systems of representative democracy and direct democracy', 'A wider franchise and debates over suffrage',
        'Pressure groups and other influences', 'Rights in context']),
    ('Political parties', ['Political parties', 'Established political parties', 'Emerging and minor UK political parties',
                           'UK political parties in context']),
    ('Electoral systems', ['Different electoral systems', 'Referendums and how they are used', 'Electoral system analysis']),
    ('Voting behaviour and the media', ['Case studies of three key general elections', 'The influence of the media']),
]
UK_GOV = [
    ('The constitution', ['The nature and sources of the UK Constitution', 'How the constitution has changed since 1997',
                          'The role and powers of devolved bodies in the UK, and the impact of devolution',
                          'Debates on further reform']),
    ('Parliament', ['The structure and role of the House of Commons and House of Lords',
                    'The comparative powers of the House of Commons and House of Lords', 'The legislative process',
                    'The ways in which Parliament interacts with the Executive']),
    ('Prime Minister and Executive', ['The structure, role, and powers of the Executive',
                                    'The concept of ministerial responsibility', 'The Prime Minister and the Cabinet']),
    ('Relations between the branches', ['The Supreme Court and its interactions with, and influence over, the legislative and policy-making processes',
                                       'The relationship between the Executive and Parliament',
                                       'The aims, role and impact of the European Union (EU) on the UK government',
                                       'The location of sovereignty in the UK political system']),
]
USA = [
    ('US Constitution and federalism', ['The nature of the US Constitution',
                                       'The key features of the US Constitution and their effectiveness',
                                       'The main characteristics of US federalism',
                                       'Interpretations and debates around the US Constitution and federalism']),
    ('US Congress', ['The structure of Congress', 'The functions of Congress', 'Interpretations and debates around Congress']),
    ('US presidency', ['Formal sources of presidential power as outlined in the US Constitution',
                       'Informal sources of presidential power and their use', 'The presidency',
                       'Interpretations and debates of the US presidency']),
    ('US Supreme Court and civil rights', ['The nature and role of the Supreme Court', 'The appointment process for the Supreme Court',
                                            'The Supreme Court and public policy', 'The protection of civil liberties and rights in the US today',
                                            'Race and rights in contemporary US politics',
                                            'Interpretations and debates of the US Supreme Court and civil rights']),
    ('US democracy and participation', ['Electoral systems in the USA', 'The key ideas and principles of the Democratic and Republican parties',
                                        'Interest groups in the USA: their significance, resources, tactics and debates',
                                        'Interpretations and debates of US democracy and participation']),
    ('Comparative approaches', ['Theoretical approaches', 'Similarities and differences in the UK and USA']),
]
GLOBAL = [
    ('The state and globalisation', ['The state: nation-state and national sovereignty', 'Globalisation',
                                    'Debates about the impact of globalisation', 'How globalisation addresses and resolves contemporary issues']),
    ('Global governance: political and economic', ['Political', 'Economic',
                                                  'How political and economic institutions address and resolve contemporary global issues']),
    ('Global governance: human rights and environmental', ['Human rights', 'Environmental',
                                                         'How human rights and environmental institutions address and resolve contemporary global issues']),
    ('Power and developments', ['Different types of power', 'Differing significance of states in global affairs',
                               'Polarity', 'Different systems of government',
                               'Development and spread of liberal economies, the rule of law and democracy',
                               'How changing relationships and policies address and resolve contemporary global issues']),
    ('Regionalism and the European Union', ['Regionalism', 'Development of regional organisations, excluding the EU',
                                          'Factors that have fostered European integration and its development',
                                          'Significance of the EU as an international body/global actor',
                                          'How regionalism addresses and resolves contemporary global issues']),
    ('Comparative theories', ['Main ideas of realism', 'Main ideas of liberalism',
                             'Divisions between realism and liberalism', 'Main ideas of the anarchical society and society of states theory',
                             'An evaluation of the extent to which realism and liberalism explain contemporary global issues']),
]
CORE_IDEAS = [('CON', 'Conservatism', 'Conservative', 13), ('LIB', 'Liberalism', 'Liberal', 16),
              ('SOC', 'Socialism', 'Socialist', 19)]
NON_CORE_IDEAS = [('ANA', 'Anarchism', 'Anarchist', 28), ('ECO', 'Ecologism', 'Ecologist', 30),
                  ('FEM', 'Feminism', 'Feminist', 32), ('MUL', 'Multiculturalism', 'Multiculturalist', 34),
                  ('NAT', 'Nationalism', 'Nationalist', 36)]


def point_id(key):
    return f'EDX_POL_{key}'


def leaf(prefix, number, title, source_page):
    return {'id': point_id(f'{prefix}_{number}'), 'code': number, 'title': title, 'source_page': source_page}


def topic_rows(prefix, items, pages):
    return [{'id': point_id(f'{prefix}_T{n}'), 'code': str(n), 'title': title,
             'points': [leaf(prefix, f'{n}.{i}', description, page) for i, description in enumerate(points, 1)]}
            for n, ((title, points), page) in enumerate(zip(items, pages, strict=True), 1)]


def idea_rows(items, core):
    rows = []
    for prefix, title, adjective, page in items:
        variety = f'Differing views and tensions within {title.lower()}' if core else f'Different types of {title.lower()}'
        rows.append({'id': point_id(prefix), 'title': title, 'points': [
            leaf(prefix, '1', f'{title}: core ideas and principles', page),
            leaf(prefix, '2', variety, page + 1),
            leaf(prefix, '3', f'{adjective} thinkers and their ideas', page + 1),
        ]})
    return rows


def build_spec(document):
    topics = {
        '01': topic_rows('UKP', UK_POL, [9, 10, 11, 12]) + idea_rows(CORE_IDEAS, True),
        '02': topic_rows('UKG', UK_GOV, [24, 25, 26, 27]) + idea_rows(NON_CORE_IDEAS, False),
        '3A': topic_rows('USA', USA, [40, 41, 42, 43, 44, 46]),
        '3B': topic_rows('GLO', GLOBAL, [48, 49, 50, 51, 52, 53]),
    }
    return {'subject_id': SUBJECT, 'specification_version': 'pearson-9pl0-issue3-2022-08',
            'source_url': document['url'], 'source_sha256': document['sha256'],
            'sections': [{'id': point_id('P' + component), 'code': component, 'title': title, 'topics': topics[component]}
                         for component, title in TITLES.items()]}


def catalogue():
    return {
        'subject_id': SUBJECT, 'level': 'A-Level', 'subject': 'Government & Politics', 'board': 'Edexcel',
        'spec_code': '9PL0', 'sp_prefix': 'EDX_POL', 'id_stem': 'EDX_9PL0',
        'spec_notes': 'UK Politics and Core Political Ideas; UK Government and Non-core Political Ideas; USA or Global Politics',
        'subject_category': 'Humanities (Essay)', 'official_url': COURSE, 'category_group': 'humanities',
        'practice_modes': ['picker'], 'grade_scheme': 'alevel', 'has_written_exam': True,
        'extra_hard': False, 'has_catalogue': True,
        'spec_file': f'data/specs/{SUBJECT}.json',
    }

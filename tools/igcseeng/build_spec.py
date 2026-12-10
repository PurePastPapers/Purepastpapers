#!/usr/bin/env python3
"""Build the four Pearson International GCSE English specs from their specification PDFs.

  EDX_IGCSE_ENGLANG_4EA1     English Language A, Issue 7 (August 2025)
  EDX_IGCSE_ENGLANG_4XEA1    English Language A (Modular), Issue 2
  EDX_IGCSE_ENGLIT_4ET1      English Literature, Issue 3 (August 2025)
  EDX_IGCSE_ENGLIT_4XET1     English Literature (Modular), Issue 2

The modular specifications examine the same anthology and set texts in two units with the
same papers' structure; each gets its own subject ids. Only the recorded revisions are
accepted (SHA-256 prefix), and every anthology or set-text title below must be printed in
that PDF, so a later issue that changes the lists is refused rather than silently mis-built.

Language leaves: R.1 to R.3 the Paper 1 reading skills (AO1, AO2, AO3), N.1 to N.10 the
anthology Part 1 non-fiction texts, W.1 transactional writing, T.1 to T.10 the anthology
Part 2 poetry and prose texts with E.1 the Paper 2 reading essay, W.2 imaginative writing.
Literature leaves: U.1 unseen poetry, P.1 to P.16 the anthology Part 3 poems, M.1 to M.7
modern prose, D.1 to D.5 modern drama, H.1 to H.6 literary heritage texts.

    python3 tools/igcseeng/build_spec.py SPEC_DIR    (4ea1-spec.pdf, 4et1-spec.pdf, 4xea1-spec.pdf, 4xet1-spec.pdf)
"""
import hashlib
import json
import pathlib
import re
import sys

import pdfplumber

ROOT = pathlib.Path(__file__).resolve().parents[2]
BASE = 'https://qualifications.pearson.com/content/dam/pdf/International%20GCSE/'
SPECS = {
    'EDX_IGCSE_ENGLANG_4EA1': dict(file='4ea1-spec.pdf', sha='512ea0098f7f6bd4', kind='lang', prefix='EDX_IGCSE_ENGLANG',
        version='pearson-4ea1-issue7-2025-08', issue='Issue 7, August 2025', unit='Paper',
        title='Pearson Edexcel International GCSE in English Language (Specification A) (4EA1)',
        url=BASE + 'English%20Language%20A/2016/Specification%20and%20sample%20assessments/9781446954379-int-gcse-englang-a-iss6-02-02-2023.pdf'),
    'EDX_IGCSE_ENGLANG_4XEA1': dict(file='4xea1-spec.pdf', sha='ee153cba314fdcde', kind='lang', prefix='EDX_IGCSE_ENGLANGMOD',
        version='pearson-4xea1-issue2', issue='Issue 2', unit='Unit',
        title='Pearson Edexcel International GCSE in English Language (Specification A) (Modular) (4XEA1)',
        url=BASE + 'English%20Language%20A/2023/specification-and-sample-assessments/international-gcse-in-english-language-a-modular-specification.pdf'),
    'EDX_IGCSE_ENGLIT_4ET1': dict(file='4et1-spec.pdf', sha='a4d27a8c98028b09', kind='lit', prefix='EDX_IGCSE_ENGLIT',
        version='pearson-4et1-issue3-2025-08', issue='Issue 3, August 2025', unit='Paper',
        title='Pearson Edexcel International GCSE in English Literature (4ET1)',
        url=BASE + 'English%20Literature/2016/Specification%20and%20sample%20assessments/international-gcse-english-literature-specification.pdf'),
    'EDX_IGCSE_ENGLIT_4XET1': dict(file='4xet1-spec.pdf', sha='2c568db1123e20ec', kind='lit', prefix='EDX_IGCSE_ENGLITMOD',
        version='pearson-4xet1-issue2-2024-08', issue='Issue 2, August 2024', unit='Unit',
        title='Pearson Edexcel International GCSE in English Literature (Modular) (4XET1)',
        url=BASE + 'English%20Literature/2023/specification-and-sample-assessments/international-gcse-in-english-literature-modular-specification.pdf'),
}

# (title as printed, author); the title is searched for in the specification text.
PART1 = [('From The Danger of a Single Story', 'Chimamanda Ngozi Adichie'), ('From A Passage to Africa', 'George Alagiah'),
         ('From The Explorer’s Daughter', 'Kari Herbert'),
         ('Explorers, or boys messing about? Either way, taxpayer gets rescue bill', 'Steven Morris'),
         ('From 127 Hours: Between a Rock and a Hard Place', 'Aron Ralston'),
         ("Young and dyslexic? You've got it going on", 'Benjamin Zephaniah'),
         ('From A Game of Polo with a Headless Goat', 'Emma Levine'),
         ('From Beyond the Sky and Earth: A Journey into Bhutan', 'Jamie Zeppa'),
         ('From H is for Hawk', 'Helen Macdonald'), ('From Chinese Cinderella', 'Adeline Yen Mah')]
PART2 = [('Disabled', 'Wilfred Owen'), ('‘Out, Out–’', 'Robert Frost'), ('An Unknown Girl', 'Moniza Alvi'),
         ('The Bright Lights of Sarajevo', 'Tony Harrison'), ('Still I Rise', 'Maya Angelou'),
         ('The Story of an Hour', 'Kate Chopin'), ('The Necklace', 'Guy de Maupassant'),
         ('Significant Cigarettes (from The Road Home)', 'Rose Tremain'),
         ('Whistle and I’ll Come to You (from The Woman in Black)', 'Susan Hill'), ('Night', 'Alice Munro')]
PART3 = [('If–', 'Rudyard Kipling'), ('Prayer Before Birth', 'Louis MacNeice'), ('Blessing', 'Imtiaz Dharker'),
         ('Search For My Tongue', 'Sujata Bhatt'), ('Half-past Two', 'U A Fanthorpe'), ('Piano', 'D H Lawrence'),
         ('Hide and Seek', 'Vernon Scannell'), ('Sonnet 116: Let me not to the marriage of true minds', 'William Shakespeare'),
         ('La Belle Dame sans Merci', 'John Keats'), ('Poem at Thirty-Nine', 'Alice Walker'),
         ('War Photographer', 'Carol Ann Duffy'), ('The Tyger', 'William Blake'), ('My Last Duchess', 'Robert Browning'),
         ('Half-caste', 'John Agard'), ('Do not go gentle into that good night', 'Dylan Thomas'), ('Remember', 'Christina Rossetti')]
PROSE = [('To Kill a Mockingbird', 'Harper Lee'), ('Of Mice and Men', 'John Steinbeck'), ('The Whale Rider', 'Witi Ihimaera'),
         ('The Joy Luck Club', 'Amy Tan'), ('Things Fall Apart', 'Chinua Achebe'), ('Klara and the Sun', 'Kazuo Ishiguro'),
         ('Western Lane', 'Chetna Maroo')]
DRAMA = [('A View from the Bridge', 'Arthur Miller'), ('An Inspector Calls', 'J B Priestley'),
         ('The Curious Incident of the Dog in the Night-time', 'Mark Haddon (adapted by Simon Stephens)'),
         ('Kindertransport', 'Diane Samuels'), ('Death and the King’s Horseman', 'Wole Soyinka')]
HERITAGE = [('Romeo and Juliet', 'William Shakespeare'), ('Macbeth', 'William Shakespeare'),
            ('The Merchant of Venice', 'William Shakespeare'), ('Pride and Prejudice', 'Jane Austen'),
            ('Great Expectations', 'Charles Dickens'), ('The Scarlet Letter', 'Nathaniel Hawthorne')]

AO = {  # the specifications' own wording
    'AO1L': 'read and understand a variety of texts, selecting and interpreting information, ideas and perspectives',
    'AO2L': 'understand and analyse how writers use linguistic and structural devices to achieve their effects',
    'AO3L': 'explore links and connections between writers’ ideas and perspectives, as well as how these are conveyed',
    'AO4L': 'communicate effectively and imaginatively, adapting form, tone and register of writing for specific purposes and audiences',
    'AO5L': 'write clearly, using a range of vocabulary and sentence structures, with appropriate paragraphing and accurate spelling, grammar and punctuation',
    'AO1': 'Demonstrate a close knowledge and understanding of texts, maintaining a critical style and presenting an informed personal engagement',
    'AO2': 'Analyse the language, form and structure used by a writer to create meanings and effects',
    'AO3': 'Explore links and connections between texts',
    'AO4': 'Show understanding of the relationships between texts and the contexts in which they were written',
}


def norm(text):
    return re.sub(r'[^0-9a-z]+', ' ', text.lower()).strip()


def leaf(prefix, code, title, statement, heading, pages):
    return {'id': f'{prefix}_{code.replace(".", "_")}', 'code': code, 'title': title,
            'official_reference': {'reference_id': f'{prefix}-{code}', 'code': code, 'content_heading': heading,
                                   'statement': statement, 'source_pages': pages}}


def page_of(pages, title, anchored=True):
    """First page printing the title (its first four words). Text titles are looked up from the
    "... texts at a glance" page on: "If" or "Night" also appear in the contents and the
    summary of changes. Section names are looked up anywhere."""
    start = next(i for i, text in enumerate(pages) if i > 3 and 'texts at a glance' in text) if anchored else 0
    key = ' '.join(norm(title).split()[:4]) if anchored else norm(title)
    return [i + 1 for i, text in enumerate(pages) if i >= start and re.search(rf'\b{re.escape(key)}\b', text)][:1]


def lang(cfg, pages):
    p, u = cfg['prefix'], cfg['unit']
    texts = lambda items, code, part: [leaf(p, f'{code}.{i}', t, f'Anthology {part} text: {t}, {a}.',
                                           f'Pearson Edexcel International GCSE English Anthology {part}', page_of(pages, t))
                                      for i, (t, a) in enumerate(items, 1)]
    s1 = f'{u} 1 Section A: Reading'
    return [
        {'code': 'A', 'title': f'{u} 1: Non-fiction Texts and Transactional Writing', 'topics': [
            {'code': 'R', 'title': 'Reading non-fiction (Section A)', 'points': [
                leaf(p, 'R.1', 'Selecting and interpreting information', f'AO1: {AO["AO1L"]}. Short questions on the unseen extract (Text One).', s1, page_of(pages, 'Section A: Reading', False)),
                leaf(p, 'R.2', 'Language and structure', f'AO2: {AO["AO2L"]}. The question on the anthology text (Text Two).', s1, page_of(pages, 'Section A: Reading', False)),
                leaf(p, 'R.3', 'Comparing the two texts', f'AO3: {AO["AO3L"]}.', s1, page_of(pages, 'Section A: Reading', False))]},
            {'code': 'N', 'title': 'Anthology Part 1: Non-fiction texts', 'points': texts(PART1, 'N', 'Part 1')},
            {'code': 'W1', 'title': 'Transactional writing (Section B)', 'points': [
                leaf(p, 'W.1', 'Transactional writing', f'AO4: {AO["AO4L"]}. AO5: {AO["AO5L"]}. One task from a choice of two.',
                     f'{u} 1 Section B: Transactional Writing', page_of(pages, 'Section B: Transactional Writing', False))]}]},
        {'code': 'B', 'title': f'{u} 2: Poetry and Prose Texts and Imaginative Writing', 'topics': [
            {'code': 'E', 'title': 'Poetry and prose essay (Section A)', 'points': [
                leaf(p, 'E.1', 'Essay on an anthology poetry or prose text', f'AO1: {AO["AO1L"]}. AO2: {AO["AO2L"]}.',
                     f'{u} 2 Section A: Reading', page_of(pages, 'one essay question on a poetry or prose text', False))]},
            {'code': 'T', 'title': 'Anthology Part 2: Poetry and prose texts', 'points': texts(PART2, 'T', 'Part 2')},
            {'code': 'W2', 'title': 'Imaginative writing (Section B)', 'points': [
                leaf(p, 'W.2', 'Imaginative writing', f'AO4: {AO["AO4L"]}. AO5: {AO["AO5L"]}. One task from a choice of three.',
                     f'{u} 2 Section B: Imaginative Writing', page_of(pages, 'Section B: Imaginative Writing', False))]}]},
    ]


def lit(cfg, pages):
    p, u = cfg['prefix'], cfg['unit']
    texts = lambda items, code, kind, aos: [leaf(p, f'{code}.{i}', t, f'{kind}: {t}, {a}. {aos}', kind, page_of(pages, t))
                                           for i, (t, a) in enumerate(items, 1)]
    return [
        {'code': 'A', 'title': f'{u} 1: Poetry and Modern Prose', 'topics': [
            {'code': 'U', 'title': 'Unseen poetry (Section A)', 'points': [
                leaf(p, 'U.1', 'Unseen poetry', f'AO2: {AO["AO2"]}. One 20-mark essay on a poem printed in the paper.',
                     f'{u} 1 Section A: Unseen Poetry', page_of(pages, 'Unseen Poetry', False))]},
            {'code': 'P', 'title': 'Anthology poetry (Section B)',
             'points': texts(PART3, 'P', 'Anthology Part 3 poem', f'AO2: {AO["AO2"]}. AO3: {AO["AO3"]}.')},
            {'code': 'M', 'title': 'Modern prose (Section C)',
             'points': texts(PROSE, 'M', 'Modern prose set text', f'AO1: {AO["AO1"]}. AO4: {AO["AO4"]}.')}]},
        {'code': 'B', 'title': f'{u} 2: Modern Drama and Literary Heritage Texts', 'topics': [
            {'code': 'D', 'title': 'Modern drama (Section A)',
             'points': texts(DRAMA, 'D', 'Modern drama set text', f'AO1: {AO["AO1"]}. AO2: {AO["AO2"]}.')},
            {'code': 'H', 'title': 'Literary heritage texts (Section B)',
             'points': texts(HERITAGE, 'H', 'Literary heritage set text', f'AO1: {AO["AO1"]}. AO2: {AO["AO2"]}. AO4: {AO["AO4"]}.')}]},
    ]


def main():
    folder = pathlib.Path(sys.argv[1])
    for sid, cfg in SPECS.items():
        path = folder / cfg['file']
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if not digest.startswith(cfg['sha']):
            raise SystemExit(f'{path}: not the recorded revision ({digest[:16]})')
        with pdfplumber.open(path) as doc:
            pages = [norm(pg.extract_text() or '') for pg in doc.pages]
        whole = ' '.join(pages)
        lists = (PART1 + PART2) if cfg['kind'] == 'lang' else (PART3 + PROSE + DRAMA + HERITAGE)
        missing = [t for t, a in lists if norm(t)[:30] not in whole]
        if missing:
            raise SystemExit(f'{path}: titles not printed in this revision: {missing}')
        sections = (lang if cfg['kind'] == 'lang' else lit)(cfg, pages)
        for s in sections:
            s['id'] = f"{cfg['prefix']}_S{s['code']}"
            for t in s['topics']:
                t['id'] = f"{cfg['prefix']}_T{t['code']}"
        spec = {'subject_id': sid, 'specification_version': cfg['version'], 'official_source_url': cfg['url'],
                'order_status': 'verified',
                'official_source': {'title': cfg['title'], 'issue': cfg['issue'], 'sha256_prefix': cfg['sha']},
                'point_order': [pt['id'] for s in sections for t in s['topics'] for pt in t['points']],
                'sections': sections}
        (ROOT / 'data/specs' / f'{sid}.json').write_text(json.dumps(spec, ensure_ascii=False, indent=2) + '\n')
        print(sid, len(spec['point_order']), 'leaves')


if __name__ == '__main__':
    main()

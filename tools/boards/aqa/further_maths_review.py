"""Source-checked 7367 results that wording matching cannot reliably identify.

Apply last, after inferred dependencies. Fail closed on a new edition or a
changed split. The keys are the printed part labels, not ordinal positions.
"""

# (question paper, mark scheme) SHA-256
SOURCES = {
    '2022_JUNE_01': (
        '2f57436450e32f616278de55a4b6806ea73dcef7fc0211128deac347560673b4',
        'b5adeca8d226d7f4b982e5342663875661f9a58e1f167c95915fbf9bfae8f1c6',
    ),
    '2023_JUNE_01': (
        '79d55b6da2f2ba7007efe48ba9c5b795cc6da4307038d2cd852af69aa365e889',
        '511ca796ac35a2b9aa66ce4295a0dbfe832d430d75583d1ac56c57fed562fa61',
    ),
    '2023_JUNE_02': (
        '9c32328493fd95113222d132ea824e8e59bf6b0e9817614a944f2c01d244cdce',
        '590eaa91838a1cbe726a68d49121f96c3beedfa61dd52c175f9e9f99287a8dd0',
    ),
    '2024_JUNE_01': (
        '643963bb038cb9c1d109ca153cc2957dc31fd48ade6c8b09cdd8aff829e12349',
        '5ec901ce9f834e413ea6d1181e06aaf3ba4573000b22c257204ac1390b3f684d',
    ),
    '2024_JUNE_02': (
        '144f8bf024d29753a1b1258507b29a298dd01001e524977c1cc1e1ba9fad8fc1',
        '9f1aa3d7fae1dfa413e957bf301bd39f7e45327897f8f3448140f0c531cebbc8',
    ),
    '2025_JUNE_01': (
        'c55e0580dd021321df99736e6a136a2603c059ceb4684c936e45487591fa672d',
        'cd2091449a549a91a4391323b08b27d061c0480ad997b48949386cf4879419f5',
    ),
    '2025_JUNE_02': (
        'b79a3001272a5a0f1d4f9905efcf872324b3c4c261b15017222ac9badbfbd820',
        'c3eb38d725de1391b00d5be459cda400a1678a654fc3dd35baa2e81512564ec9',
    ),
}

# Only compulsory working belongs in the scored set. References to a printed
# result and an optional follow-through route are handled separately below.
WORK = {
    '2022_JUNE_01': {
        '5(b)': ('5(a)',),                           # other roots
        '7(b)': ('7(a)(i)',),                        # inverse
        '8(b)': ('8(a)',),                           # ray
        '8(c)(i)': ('8(b)',),                        # nearest point in the plotted region
        '8(c)(ii)': ('8(c)(i)',),
        '9(e)(i)': ('9(d)',),                        # P
        '9(e)(ii)': ('9(c)',),                       # area of C1
        '10(b)': ('10(a)',),                         # p
        '10(c)': ('10(a)',),
        '11(b)(ii)': ('11(b)(i)',),                  # damped auxiliary equation
        '11(b)(iii)': ('11(b)(ii)',),
    },
    '2023_JUNE_01': {
        '6(b)': ('6(a)(ii)',),                       # a in M
        '6(c)': ('6(a)(i)', '6(b)'),                 # eigenvalues and c
        '9(c)': ('9(b)',),                           # plane, not the area in 9(a)
        '16(b)': ('16(a)',),                         # integral coefficient
    },
    '2023_JUNE_02': {'6(b)': ('6(a)',)},             # argument
    '2024_JUNE_01': {
        '5(b)': ('5(a)',),                           # normal
        '13(c)': ('13(b)',),                         # sine expansion
        '18(b)(i)': ('18(a)',),                      # equilibrium extensions
        '18(c)': (),                                 # limitation uses only the printed oil model
    },
    '2024_JUNE_02': {'14(c)': ('14(a)',)},           # inverse
    '2025_JUNE_01': {
        '12(c)': ('12(a)',),                         # eigensystem
        '12(d)': ('12(c)',),
        '15(b)': ('15(a)',),                         # t
    },
    '2025_JUNE_02': {
        '11(c)': ('11(b)',),                         # plane
        '17(c)': ('17(b)',),                         # temperature function
    },
}

# Reuse the source image of the given assumption/result as unscored context.
# The analogous 2023 P2 Q8 already prints "non-singular" in its own stem.
PRINTED = {
    '2022_JUNE_01': {'7(a)(ii)': ('7(a)(i)', 'Given non-singular matrix assumption from part (a)(i)')},
    '2024_JUNE_01': {
        '13(c)': ('13(a)', 'Printed cosine identity from part (a)'),
        '16(b)': ('16(a)', 'Given area of triangle OAB from part (a)'),
    },
    '2024_JUNE_02': {'14(b)': ('14(a)', 'Given non-singular matrix assumption from part (a)')},
}


def apply_review(paper_id, questions):
    paper = paper_id.removeprefix('AQA_7367_')
    if paper == paper_id or paper not in SOURCES:
        return
    by_label = {}
    for q in questions:
        if q.get('historical_only'):
            continue
        meta = q['provenance']
        if (meta['question_source_sha256'], meta['scheme_source_sha256']) != SOURCES[paper]:
            raise ValueError(f'{paper_id} source changed. Check the reviewed dependencies.')
        for label in meta['original_parts']:
            if label in by_label:
                raise ValueError(f'{paper_id} duplicate printed part {label}')
            by_label[label] = q

    for label, previous in WORK[paper].items():
        q = by_label[label]
        ids = [by_label[earlier]['question_id'] for earlier in previous]
        if q['question_id'] in ids:
            raise ValueError(f'{paper_id} {label} part boundaries changed')
        if ids:
            if ids != q.get('depends_on_question_ids'):
                q['depends_on_question_ids'] = ids
                q['provenance']['dependency_detected'] = 'Reviewed printed task and corresponding mark scheme'
        else:
            q.pop('depends_on_question_ids', None)
            q['provenance'].pop('dependency_detected', None)

    printed = PRINTED.get(paper, {}).copy()
    # A clean extraction may predate the dedicated unscored equation crop.
    if paper == '2024_JUNE_01' and not any(
        i['image_url'].endswith('/Q18_motion_equation_required.webp')
        for i in by_label['18(b)(ii)']['context'].get('intros', [])
    ):
        printed['18(b)(ii)'] = ('18(b)(i)', 'Given differential equation and initial conditions')
    for label, (source, caption) in printed.items():
        q, ref = by_label[label], by_label[source]
        items = q['context'].setdefault('intros', [])
        url = ref['content']['question_image_url']
        if not any(i['image_url'] == url for i in items):
            items.append({'label': caption, 'image_url': url})
        regions = q['provenance'].setdefault('context_regions', [])
        for region in ref['provenance']['source_regions']:
            if region not in regions:
                regions.append(region)

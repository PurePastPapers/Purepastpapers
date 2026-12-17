"""Reviewed links to earlier answers and unscored material in specific editions."""

# Use only on the named edition. A repeated number or a phrase such as
# "your answer" alone does not establish a calculation dependency.
SOURCES = {
    'AQA_8552_2020_NOVEMBER_W': '0b7c01d4d33e07f363f7069381cea83c2570984dac3d7603d58c2d22f75b50f3',
    'EDX_1ST0_2020_NOVEMBER_2F': 'afda0b74a18353b2ed63e3a4d0ec19efe9edee4458a40e389e99b408386eab85',
    'EDX_8FM0_2018_JUNE_24': '4c80e4b3867420f9b4bc4d00bb2d19f106cfbe5679e6f02e96d898d8ede2a9cb',
    'EDX_8FM0_2023_JUNE_25': '6eef9795931d4c572784e1cbafbe061d82df7c213e1f3028cd816fc3dee55e2a',
}


def apply(pid, questions):
    """Apply after identifying units (and after extracting Further Maths lead-ins)."""
    if pid not in SOURCES:
        return False
    by_id = {q['question_id']: q for q in questions}
    changed = False

    def part(suffix, label, marks):
        q = by_id[pid + '_' + suffix]
        v = q['provenance']
        source = v.get('question_paper_sha256') or v.get('question_source_sha256')
        if (q['paper_id'], q['part_label'], q['marks'], source) != (pid, label, marks, SOURCES[pid]):
            raise ValueError(f'{pid}: recheck the printed question and context')
        return q

    def set_once(obj, key, value):
        nonlocal changed
        if obj.get(key) == value:
            return
        if obj.get(key):
            raise ValueError(f'{pid}: review changed {key}')
        obj[key] = value
        changed = True

    def needs(prior, following):
        set_once(following, 'depends_on_question_ids', [prior['question_id']])

    if pid == 'AQA_8552_2020_NOVEMBER_W':
        # The bar chart uses both missing entries in the preceding table.
        needs(part('Q22_P28', '22.1', 1), part('Q22_P29', '22.2', 3))
    elif pid == 'EDX_1ST0_2020_NOVEMBER_2F':
        # Assess the claims using the table and the student's earlier mean.
        needs(part('Q09_P29', '9(a)', 2), part('Q09_P30', '9(b)', 2))
    elif pid == 'EDX_8FM0_2018_JUNE_24':
        # Q1(d) needs the regression calculation and the plotted residual.
        # Q1(e) and (f) use the plot without requiring the student to find RSS.
        c = part('Q01_U03', '(c)', 2)
        d = part('Q01_U04', '(d)', 2)
        e = part('Q01_U05', '(e)', 1)
        f = part('Q01_U06', '(f)', 1)
        plot = {'source': 'question_paper', 'label': 'Figure 1 · Residual plot',
                'image_url': c['context']['lead_in_image_url']}
        removed = {'source': 'question_paper', 'label': 'Change to the data',
                   'image_url': e['context']['lead_in_image_url']}
        for q in (d, e, f):
            figures = [plot, removed] if q is f else [plot]
            set_once(q['context'], 'figures', figures)
        set_once(f['context'], 'shared_stem_html',
                 '<p>Part (a) asked for the product moment correlation coefficient for all 16 students.</p>')
    elif pid == 'EDX_8FM0_2023_JUNE_25':
        b = part('Q03_U02', '(b)', 1)
        set_once(b['context'], 'shared_stem_html',
                 '<p>Part (a) asked for the projection speed <i>U</i> using the original model.</p>')
    return changed

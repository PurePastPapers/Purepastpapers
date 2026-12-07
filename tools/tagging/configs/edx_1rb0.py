from _edxrs import build, fixed
SUBJECT = 'EDX_GCSE_RS_1RB0'; STEM = 'EDX_1RB0'
OLD_RX = r'^EDX_GCSE_RS_1RB0_\w+$'
SOURCE_NOTE = 'Pearson Edexcel GCSE Religious Studies B (1RB0) sections within each religion option; each numbered question on a paper is one section'
FIXED = fixed; FIXED_BASIS = 'paper section (question number)'
P = {'1': ('Religion and Ethics', ['{adj} beliefs', 'Marriage and the family', 'Living the {adj} life', 'Matters of life and death']),
     '2': ('Religion, Peace and Conflict', ['{adj} beliefs', 'Crime and punishment', 'Living the {adj} life', 'Peace and conflict']),
     '3': ('Religion, Philosophy and Social Justice', ['{adj} beliefs', 'Philosophy of religion', 'Living the {adj} life', 'Equality'])}
SECTIONS = build(P, {f'{p}{r}': None for p in '123' for r in 'ABCDEFG'})

from _edxrs import build, fixed
SUBJECT = 'EDX_GCSE_RS_1RA0'; STEM = 'EDX_1RA0'
OLD_RX = r'^EDX_GCSE_RS_1RA0_\w+$'
SOURCE_NOTE = 'Pearson Edexcel GCSE Religious Studies A (1RA0) sections within each option; each numbered question on a paper is one section'
FIXED = fixed; FIXED_BASIS = 'paper section (question number)'
P = {'1': ('Study of Religion', ['Beliefs and teachings', 'Practices', 'Sources of wisdom and authority', 'Forms of expression and ways of life']),
     '2': ('Study of Second Religion', ['Beliefs and teachings', 'Practices']),
     '3': ('Philosophy and Ethics', ['Arguments for the existence of God', 'Religious teachings on relationships and families in the 21st century']),
     '4': ('Textual Studies', [])}
comps = {f'1{r}': None for r in 'ABC'}
comps.update({f'2{r}': None for r in 'ABCDEFG'})
comps.update({f'3{r}': None for r in 'ABC'})
comps['3C'] = ['Arguments for the existence of Allah', 'Religious teachings on relationships and families in the 21st century']
comps['4A'] = ["St Mark's Gospel: Who is Jesus?", "St Mark's Gospel: The nature of discipleship"]
comps['4B'] = ["The Qur'an: Beliefs and teachings of Islam", "The Qur'an: Lives of the prophets and others"]
SECTIONS = build(P, comps)
for s in SECTIONS:
    if s['code'] == '4A': s['title'] = s['topics'][0]['title'] = "Textual Studies · St Mark's Gospel"
    if s['code'] == '4B': s['title'] = s['topics'][0]['title'] = "Textual Studies · The Qur'an"

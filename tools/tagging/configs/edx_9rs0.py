from _rs import build
SUBJECT = 'EDX_ALEVEL_RS_9RS0'; STEM = 'EDX_9RS0'
SOURCE_NOTE = 'Themes within each paper of Edexcel A-level Religious Studies 9RS0 (Philosophy, Ethics, New Testament, Study of Religion options); questions tagged by keyword rules and a text model'
SECTIONS = build({'01': ('Paper 1 Philosophy of religion', 'phil'), '02': ('Paper 2 Religion and ethics', 'eth'), '03': ('Paper 3 New Testament studies', 'nt'),
 '4A': ('Paper 4A Buddhism', 'rel+dev'), '4B': ('Paper 4B Christianity', 'rel+dev'), '4C': ('Paper 4C Hinduism', 'rel+dev'), '4D': ('Paper 4D Islam', 'rel+dev'), '4E': ('Paper 4E Judaism', 'rel+dev'), '4F': ('Paper 4F Sikhism', 'rel+dev')})

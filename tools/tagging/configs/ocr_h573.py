from _rs import build
SUBJECT = 'OCR_ALEVEL_RS_H573'; STEM = 'OCR_H573'
OLD_RE = r'^OCR_H573_(\d\d)_'
SOURCE_NOTE = 'Themes within each component of OCR A-level Religious Studies H573; questions tagged by keyword rules and a text model'
SECTIONS = build({'01': ('Philosophy of religion', 'phil'), '02': ('Religion and ethics', 'eth'), '03': ('Developments in Christian thought', 'rel+dev'), '04': ('Developments in Islamic thought', 'rel+dev'),
 '05': ('Developments in Jewish thought', 'rel+dev'), '06': ('Developments in Buddhist thought', 'rel+dev'), '07': ('Developments in Hindu thought', 'rel+dev')})
ONE_PRIMARY = True

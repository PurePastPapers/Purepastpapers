SUBJECT = 'EDX_GCSE_DRAMA_1DR0'; STEM = 'EDX_1DR0'
OLD_RX = r'^EDX_GCSE_DRAMA_1DR0_\w+$'
SOURCE_NOTE = 'Pearson Edexcel GCSE Drama (1DR0) Component 3 Theatre Makers in Practice: Section A one point per set text, Section B live theatre evaluation; tagged by set-text title'
SECTIONS = [
 {'code': 'A', 'title': 'Section A: Bringing texts to life (set texts)', 'components': None, 'topics': [
  {'code': '3A', 'title': 'Set texts: list A', 'points': [
   ('AIC', 'An Inspector Calls (J B Priestley)', r'inspector calls|priestley|birling|goole|sheila|eric|gerald'),
   ('CRU', 'The Crucible (Arthur Miller)', r'crucible|arthur miller|proctor|abigail|parris|danforth|elizabeth proctor|salem'),
   ('GOV', 'Government Inspector (Gogol, adapted by David Harrower)', r'government inspector|gogol|harrower|khlestakov|mayor'),
   ('TWN', 'Twelfth Night (William Shakespeare)', r'twelfth night|shakespeare|malvolio|viola|olivia|orsino|feste|sir toby|aguecheek'),
   ('DOL', "A Doll's House (Ibsen, adapted by Tanika Gupta)", r'doll.s house|ibsen|tanika gupta|niru|das\b|helmer|tom\b'),
   ('ANT', 'Antigone (Sophocles, adapted by Roy Williams)', r'antigone|sophocles|roy williams|creon|eric|tiger')]},
  {'code': '3B', 'title': 'Set texts: list B', 'points': [
   ('100', '100 (Petterle, Monaghan and Heimann)', r'\b100\b|petterle|monaghan|heimann'),
   ('NIN', '1984 (Orwell, adapted by Icke and Macmillan)', r'1984|orwell|icke|macmillan|winston|julia|o.brien'),
   ('BLU', 'Blue Stockings (Jessica Swale)', r'blue stockings|swale|tess|girton'),
   ('DNA', 'DNA (Dennis Kelly)', r'\bdna\b|dennis kelly|leah|phil|adam|john tate'),
   ('GTF', 'Gone Too Far! (Bola Agbaje)', r'gone too far|agbaje|yemi|ikudayisi'),
   ('FR9', 'The Free9 (In-Sook Chappell)', r'free9|chappell')]}]},
 {'code': 'B', 'title': 'Section B: Live theatre evaluation', 'components': None, 'topics': [
  {'code': 'LT', 'title': 'Live theatre evaluation', 'points': [
   ('LT', 'Analysing and evaluating a live theatre performance', r'live (theatre|performance)|performance you have seen')]}]}]
FIXED_BASIS = 'Section B is the live theatre evaluation'
def FIXED(q):
    return 'B_LT' if (q.get('section') or '').startswith('Section B') else None

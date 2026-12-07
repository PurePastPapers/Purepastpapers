from _mfl import mfl
SUBJECT = 'AQA_ALEVEL_FREN_7652'; STEM = 'AQA_7652'
SOURCE_NOTE = 'AQA A-level French 7652 themes and works; questions tagged by keyword rules and a text model'
SECTIONS = mfl(None, [
 ('S1', 'The changing nature of family', r'famille|mariage|parent|enfant|pacs|divorce|grands-parents|couple'),
 ('S2', 'The cyber-society', r'internet|numérique|réseaux sociaux|en ligne|portable|technologie|cyber|écran|smartphone|appli'),
 ('S3', 'The place of voluntary work', r'bénévol|volontariat|association|caritati|aider|solidarit'),
 ('S4', 'A culture proud of its heritage', r'patrimoine|monument|tourisme|musée|histoire|château|héritage'),
 ('S5', 'Contemporary francophone music and cinema', r'musique|chanson|chanteu|rap|cinéma|festival|concert|artiste'),
 ('S6', 'Diversity, marginalisation, crime and immigration', r'diversit|marginalis|exclu|sans-abri|handicap|crime|criminalit|prison|délinquan|immigr|intégration|racisme|discrimination|banlieue'),
 ('C1', 'Teenagers, the right to vote and political commitment', r'jeunes|adolescent|vote|voter|engagement politique|élection'),
 ('C2', 'Demonstrations, strikes and politics', r'manifest|grève|syndicat|ministre|gouvernement|politi|droit|loi|président'),
 ('C3', 'Art and culture: media and festivals', r'presse|journal|médias|télé|radio|art|peint|culture')],
 [r'roman|pièce|auteur|personnage|écrivain|nouvelle|candide|l.étranger|no et moi|kiffe|un sac de billes|huis clos|thérèse|les mains sales|boule de suif|dora bruder|vipère',
  r'film|cinéaste|réalisateur|scène|caméra|au revoir les enfants|la haine|entre les murs|les choristes|intouchables|malle|truffaut|kassovitz|cantet|jeunet|amélie'],
 r'tradu|translate|en anglais|en français')

"""Theme points inside each RS option/component (section per component)."""
import re
REL = [
 ('GOD', 'Beliefs about God and ultimate reality', r'\bgod\b|allah|trinity|brahman|tawhid|nature of god|oneness|shekhinah|ultimate reality|deity|deities|divine|creator|creation|dharmakaya|waheguru|anatta|anicca|dukkha|three marks|four noble|noble truth|karma|samsara|moksha|atman'),
 ('FIG', 'Key figures, scripture and sources of authority', r'jesus|christ|muhammad|prophet|buddha|siddhartha|moses|abraham|guru nanak|scripture|bible|qur|torah|talmud|vedas|gita|sutta|guru granth|authority|revelation|incarnation'),
 ('LIFE', 'Life after death, salvation and the purpose of life', r'afterlife|life after death|heaven|hell|resurrection|judg|salvation|atonement|nirvana|enlightenment|rebirth|reincarnat|liberation|paradise|akhirah|olam ha-ba'),
 ('PRAC', 'Worship, prayer and practices', r'worship|prayer|pray|salah|sacrament|baptism|eucharist|mass|meditat|puja|synagogue|mosque|church|temple|gurdwara|mandir|vihara|ritual|rite|shabbat|sabbath|zakah|sawm|fasting|kosher|dietary|bar mitzvah|initiation|langar'),
 ('FEST', 'Festivals and pilgrimage', r'festival|pilgrimage|hajj|christmas|easter|eid|passover|pesach|diwali|holi|wesak|vaisakhi|rosh hashanah|yom kippur|lourdes|ashura|celebrat'),
 ('COMM', 'Religious identity, community, gender and society', r'communit|identity|mission|evangel|ecumen|persecution|charity|gender|women|role of|secular|pluralis|society|diversity|denomination|sunni|shi|orthodox|reform|liberal|mahayana|theravada|dialogue'),
]
PHIL = [
 ('ARG', 'Arguments for the existence of God', r'cosmological|teleological|design|ontological|anselm|aquinas|paley|kalam|first cause|existence of god|god exist'),
 ('EXP', 'Religious experience and miracles', r'religious experience|mystic|conversion|vision|numinous|miracle|hume|swinburne|james'),
 ('EVIL', 'The problem of evil and suffering', r'evil|suffering|theodicy|irenae|augustin|free will defence|epicurus|mackie'),
 ('LANG', 'Religious language', r'religious language|verification|falsification|language game|analogy|symbol|myth|via negativa|cognitive|non-cognitive|ayer|flew|wittgenstein'),
 ('SOUL', 'Soul, mind, body and life after death', r'soul|mind|body|dualis|materialis|plato|aristotle|descartes|personal identity'),
 ('SCI', 'Religion and science, nature of God', r'science|evolution|big bang|omnipoten|omniscien|eternal|everlasting|attributes|freud|jung|atheis|challenges'),
]
ETH = [
 ('NORM', 'Normative ethical theories', r'natural law|situation ethics|kant|categorical|utilitarian|bentham|mill|virtue ethics|aristotle|divine command|fletcher|agape|aquinas|proportionalism|finnis|hoose|singer'),
 ('APP', 'Applied ethics: life, death, sex and business', r'euthanasia|abortion|weapons|nuclear|genetic|business|corporate|capitalism|sexual|sexuality|homosexual|marriage|contraception|embryo|ivf|animal|environment|war|capital punishment'),
 ('META', 'Meta-ethics, conscience and free will', r'meta-?ethic|naturalism|intuitionism|emotivism|conscience|freud|aquinas.s view of conscience|free will|determinism|libertarian|predestination|moral language|good mean'),
]
PRE = [
 ('TREL', 'Relationships, families, sex and gender', r'marriage|divorce|family|families|sex|contracept|cohabit|gender|relationship|homosexual|same-sex|equality of men'),
 ('TLIFE', 'Origins, life and death, sanctity of life', r'abortion|euthanasia|sanctity|quality of life|origin|universe|evolution|big bang|life after death|death|environment|stewardship|animal'),
 ('TGOD', 'Existence of God, revelation and religious experience', r'existence of god|god exist|revelation|design argument|first cause|miracle|religious experience|visions|atheis|agnostic|evil and suffering'),
 ('TGOOD', 'Good, evil, crime and punishment', r'good and evil|evil|crime|punish|forgiv|prison|death penalty|capital punishment|reform|retribution|deterrence|sin'),
 ('TPEACE', 'Peace and conflict', r'war|peace|conflict|violence|terrorism|just war|holy war|pacifis|weapons|nuclear|reconciliation|protest'),
 ('THR', 'Human rights and social justice', r'human rights|social justice|prejudice|discriminat|racism|poverty|wealth|charity|exploit|freedom of religio|status of women'),
]

NT = [
 ('NTCON', 'Context and interpretation of the New Testament: authorship, purpose, historical Jesus', r'author|fourth gospel|synoptic|beloved disciple|purpose|historical jesus|historicity|context|interpret|scholar|form criticism|redaction|bultmann'),
 ('NTTEACH', 'Teachings of Jesus: kingdom of God, parables, signs and I am sayings', r'kingdom|parable|sign|i am|prologue|logos|word|teaching|sermon|miracle|nicodemus|samaritan|lazarus|wedding at cana'),
 ('NTPASS', 'Passion, death and resurrection narratives', r'passion|crucifi|death of jesus|trial|resurrect|empty tomb|cross|wilson|morison|shroud|appearances|burial'),
 ('NTCHAL', 'Scientific and historical-critical challenges; ways of interpreting scripture', r'science|scientific|historical-critical|challenge|myth|demytholog|literal|reliab'),
]
DEV = [
 ('MOD', 'Responses to modern challenges: science, secularisation, pluralism and feminism', r'science|scientific|secular|pluralis|feminis|modern|western|globalis|migration|diaspora|liberal|reform movement|holocaust|engaged buddhism|gandhi'),
 ('ETHR', 'Religious ethics, law and the moral life', r'ethic|moral|law|shari|halakh|dharma|sila|precept|eightfold|ahimsa|karma|social justice|liberation theology|poor|wealth|war|dharam yudh|treatment of'),
]

def build(kinds):
    """kinds: {component code: (title, 'rel'|'phil'|'eth'|'pre' joined with +)}"""
    sets = {'rel': REL, 'phil': PHIL, 'eth': ETH, 'pre': PRE, 'nt': NT, 'dev': DEV}
    out = []
    for code, (title, kind) in kinds.items():
        pts = [pt for k in kind.split('+') for pt in sets[k]]
        out.append({'code': re.sub(r'\W', '', code), 'title': title, 'components': [code],
                    'topics': [{'code': code, 'title': title, 'points': pts}]})
    return out

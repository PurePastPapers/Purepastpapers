"""Edexcel A-level specifications built by alevel_build.py: registry fields, paper names and
a topic tree per specification. Topic titles follow the published specification headings;
keywords are only used to suggest each question's topics (a question with no keyword hit
is tagged with its paper's component topic, so tags never invent content)."""

import json
from pathlib import Path

PEARSON = 'https://qualifications.pearson.com/en/qualifications/edexcel-a-levels/'
BIOLOGY_B_TOPIC_REVIEWS = json.loads(Path(__file__).with_name('biology_b_topic_reviews.json').read_text())

SPECS = {
    '9CH0': {
        'sid': 'EDX_ALEVEL_CHEM_9CH0', 'subject': 'Chemistry', 'slug': 'edxalchem', 'category': 'STEM', 'group': 'stem',
        'page': 'chemistry-2015', 'notes': 'Papers 1-3 (Advanced Inorganic and Physical; Advanced Organic and Physical; General and Practical Principles)',
        'papers': {'01': ('Paper 1: Advanced Inorganic and Physical Chemistry', 90, 105),
                   '02': ('Paper 2: Advanced Organic and Physical Chemistry', 90, 105),
                   '03': ('Paper 3: General and Practical Principles in Chemistry', 120, 150)},
        'sections': [('Year 12 content (Topics 1-10)', [
            ('1', 'Atomic Structure and the Periodic Table', 'isotope mass spectr ionisation energy orbital electronic configuration relative atomic mass sub-shell periodicity'),
            ('2', 'Bonding and Structure', 'covalent ionic metallic bond electronegativ polar intermolecular hydrogen bond london dispersion shape of molecule bond angle lattice dative'),
            ('3', 'Redox I', 'oxidation number oxidising agent reducing agent half-equation redox disproportionation'),
            ('4', 'Inorganic Chemistry and the Periodic Table', 'group 2 group 7 halogen halide flame test thermal stability carbonate nitrate barium magnesium chlorine bromine iodine sodium chlorate'),
            ('5', 'Formulae, Equations and Amounts of Substance', 'moles mol dm titration atom economy percentage yield concentration empirical formula avogadro molar volume'),
            ('6', 'Organic Chemistry I', 'alkane alkene halogenoalkane alcohol polymer addition reaction free radical isomer homologous nucleophilic substitution elimination'),
            ('7', 'Modern Analytical Techniques I', 'mass spectrum infrared IR absorption wavenumber molecular ion fragment'),
            ('8', 'Energetics I', 'enthalpy change exothermic endothermic calorimetry hess bond enthalpy combustion'),
            ('9', 'Kinetics I', 'activation energy maxwell-boltzmann catalyst collision rate of reaction'),
            ('10', 'Equilibrium I', 'dynamic equilibrium le chatelier equilibrium constant kc position of equilibrium'),
        ]), ('Year 13 content (Topics 11-19)', [
            ('11', 'Equilibrium II', 'kc kp partial pressure mole fraction heterogeneous equilibrium'),
            ('12', 'Acid-base Equilibria', 'pH ka pka buffer strong acid weak acid kw indicator titration curve bronsted'),
            ('13', 'Energetics II', 'lattice energy born-haber entropy gibbs free energy enthalpy of hydration solution feasib'),
            ('14', 'Redox II', 'electrode potential standard hydrogen electrode e cell electrochemical cell fuel cell e⦵'),
            ('15', 'Transition Metals', 'transition metal complex ion ligand d-orbital colour octahedral tetrahedral chromium vanadium copper cobalt iron catalyst cisplatin'),
            ('16', 'Kinetics II', 'rate equation order of reaction rate constant rate-determining half-life arrhenius initial rate'),
            ('17', 'Organic Chemistry II', 'chirality optical isomer carbonyl aldehyde ketone carboxylic acid ester acyl chloride nucleophilic addition'),
            ('18', 'Organic Chemistry III', 'benzene arene electrophilic substitution phenol amine amide amino acid polyamide polyester grignard nitration'),
            ('19', 'Modern Analytical Techniques II', 'nmr chemical shift splitting chromatography hplc gas chromatography tms'),
        ])],
    },
    '9BI0': {
        'sid': 'EDX_ALEVEL_BIOA_9BI0', 'subject': 'Biology B', 'slug': 'edxalbioa', 'category': 'STEM', 'group': 'stem',
        'page': 'biology-b-2015',
        'specification_pdf': 'https://qualifications.pearson.com/content/dam/pdf/A%20Level/biology-b/2015/specification-and-sample-assessment-materials/9781446930892-gce2015-a-biob-spec.pdf',
        'reviewed_topics': (
            'Biological Molecules',
            'Cells, Viruses and Reproduction of Living Things',
            'Classification and Biodiversity',
            'Exchange and Transport',
            'Energy for Biological Processes',
            'Microbiology and Pathogens',
            'Modern Genetics',
            'Origins of Genetic Variation',
            'Control Systems',
            'Ecosystems',
        ),
        'question_topic_reviews': BIOLOGY_B_TOPIC_REVIEWS,
        'reviewed_topic_basis': 'source-reviewed against Pearson Biology B question papers, mark schemes and specification (Issue 4)',
        'notes': 'Biology B Papers 1–3. Practice topics follow the Pearson specification.',
        'image_rights_holds': {'EDX_9BI0_2023_JUNE_02': {3: (9, 'Separate permission for the credited Science Photo Library micrograph is unconfirmed.'), 4: (12, 'Separate permission for the credited Science Photo Library photograph is unconfirmed.')}},
        'papers': {'01': ('Paper 1: Advanced Biochemistry, Microbiology and Genetics', 90, 105),
                   '02': ('Paper 2: Advanced Physiology, Evolution and Ecology', 90, 105),
                   '03': ('Paper 3: General and Practical Principles in Biology', 120, 150)},
        'sections': [('Legacy imported topic groups 1–4', [
            ('1', 'Lifestyle, Health and Risk', 'heart circulat blood vessel atheroscler cardiovascular blood clotting risk factor cholesterol lipoprotein carbohydrate lipid triglyceride'),
            ('2', 'Genes and Health', 'cystic fibrosis cell membrane gas exchange osmosis diffusion active transport protein structure enzyme dna replication mrna transcription translation genetic screening mutation allele'),
            ('3', 'Voice of the Genome', 'cell cycle mitosis meiosis stem cell eukaryotic prokaryotic organelle gamete fertilisation differentiation epigenetic gene expression'),
            ('4', 'Biodiversity and Natural Resources', 'biodiversity species classification adaptation natural selection plant cell wall xylem phloem starch cellulose fibre drug testing conservation niche'),
        ]), ('Legacy imported topic groups 5–8', [
            ('5', 'On the Wild Side', 'photosynthesis ecosystem succession productivity climate change global warming evolution speciation energy transfer food chain carbon cycle'),
            ('6', 'Immunity, Infection and Forensics', 'immune antibody antigen lymphocyte phagocyt bacteria virus infection tuberculosis hiv antibiotic forensic decomposition dna profiling pcr'),
            ('7', 'Run for your Life', 'muscle respiration atp glycolysis krebs oxidative phosphorylation cardiac output ventilation homeostasis thermoregulation exercise'),
            ('8', 'Grey Matter', 'neurone nerve impulse action potential synapse brain retina eye habituation neurotransmitter dopamine serotonin plant phytochrome auxin'),
        ])],
    },
    '9PS0': {
        'sid': 'EDX_ALEVEL_PSYCH_9PS0', 'subject': 'Psychology', 'slug': 'edxalpsych', 'category': 'Humanities / Mixed', 'group': 'humanities',
        'page': 'psychology-2015', 'notes': 'Papers 1-3 (Foundations; Applications; Psychological Skills)',
        'papers': {'01': ('Paper 1: Foundations in Psychology', 90, 120),
                   '02': ('Paper 2: Applications of Psychology', 90, 120),
                   '03': ('Paper 3: Psychological Skills', 80, 120)},
        'sections': [('Foundations in psychology', [
            ('SOC', 'Social psychology', 'obedience prejudice milgram social identity realistic conflict agency theory conformity minority influence sherif burger'),
            ('COG', 'Cognitive psychology', 'memory multi-store working memory episodic semantic reconstructive baddeley schema amnesia hm clive wearing'),
            ('BIO', 'Biological psychology', 'brain aggression neurotransmitter drug recreational evolution hormone raine freud psychodynamic pet scan'),
            ('LT', 'Learning theories', 'classical conditioning operant conditioning social learning bandura pavlov skinner reinforcement phobia watson becker'),
        ]), ('Applications of psychology', [
            ('CLIN', 'Clinical psychology', 'schizophrenia depression anorexia ocd diagnosis dsm icd mental health therapy symptom'),
            ('CRIM', 'Criminological psychology', 'crime offender eyewitness jury anger management token economy restorative justice criminal'),
            ('CHILD', 'Child psychology', 'attachment bowlby ainsworth deprivation day care autism child development strange situation'),
            ('HEALTH', 'Health psychology', 'addiction drug abuse alcohol smoking nicotine heroin gambling treatment of addiction'),
        ]), ('Psychological skills', [
            ('RM', 'Research methods and statistics', 'hypothesis sample sampling experiment variable reliability validity mann-whitney wilcoxon chi-squared spearman questionnaire interview observation significance level statistical test standard deviation mean median'),
            ('ID', 'Issues and debates and the review of studies', 'ethics nature nurture reductionism free will determinism scientific social control issues and debates cultural gender'),
        ])],
        'options': True,
    },
    '9ST0': {
        'sid': 'EDX_ALEVEL_STATS_9ST0', 'subject': 'Statistics', 'slug': 'edxalstats', 'category': 'STEM', 'group': 'stem',
        'page': 'statistics-2017', 'notes': 'Papers 1-3 (Data and Probability; Statistical Inference; Statistics in Practice)',
        'papers': {'01': ('Paper 1: Data and Probability', 80, 120),
                   '02': ('Paper 2: Statistical Inference', 80, 120),
                   '03': ('Paper 3: Statistics in Practice', 80, 120)},
        'sections': [('Data', [
            ('1', 'Data collection and sampling', 'sample sampling population census stratified systematic quota random sampling questionnaire bias pilot'),
            ('2', 'Data presentation and interpretation', 'histogram box plot cumulative frequency median quartile interquartile standard deviation mean variance outlier skew stem and leaf'),
            ('3', 'Correlation and regression', 'correlation regression line least squares product moment spearman rank residual scatter'),
        ]), ('Probability and distributions', [
            ('4', 'Probability', 'probability venn tree diagram conditional independent mutually exclusive'),
            ('5', 'Discrete probability distributions', 'binomial poisson discrete uniform random variable expectation e(x) var(x) geometric'),
            ('6', 'Continuous probability distributions', 'normal distribution continuous uniform probability density z ~ n( standard normal'),
        ]), ('Statistical inference', [
            ('7', 'Estimation and confidence intervals', 'confidence interval estimate standard error unbiased estimator central limit'),
            ('8', 'Hypothesis testing', 'hypothesis test null hypothesis alternative hypothesis significance level critical value p-value t-test one-tailed two-tailed'),
            ('9', 'Chi-squared and non-parametric tests', 'chi-squared goodness of fit contingency table expected frequencies degrees of freedom sign test wilcoxon'),
        ])],
    },
}

_LANG_THEMES = {
    '9FR0': ['Les changements dans la société française', 'La culture politique et artistique dans les pays francophones',
             'L’immigration et la société multiculturelle française', 'L’Occupation et la Résistance'],
    '9GN0': ['Gesellschaftliche Entwicklung in Deutschland', 'Politische und künstlerische Kultur im deutschsprachigen Raum',
             'Immigration und die deutsche multikulturelle Gesellschaft', 'Die Wiedervereinigung Deutschlands'],
}
for code, subject, slug, page in (('9FR0', 'French', 'edxalfrench', 'french-2016'), ('9GN0', 'German', 'edxalgerman', 'german-2016')):
    SPECS[code] = {
        'sid': f'EDX_ALEVEL_{subject[:4].upper()}_{code}', 'subject': subject, 'slug': slug, 'category': 'Languages', 'group': 'languages',
        'page': page, 'notes': 'Paper 1 (listening, reading, translation into English) and Paper 2 (translation, written response to works); Paper 3 is speaking',
        'papers': {'01': ('Paper 1: Listening, reading and translation', 80, 120),
                   '02': ('Paper 2: Written response to works and translation', 120, 160)},
        'sections': [('Skills', [
            ('READ', 'Reading comprehension', 'lisez lesen article extrait ausschnitt text'),
            ('TRANS_EN', 'Translation into English', 'translate into english'),
            ('TRANS_TL', f'Translation into {subject}', 'traduisez übersetzen'),
            ('LIT', 'Written response to works: literary texts', 'roman pièce nouvelle novel play'),
            ('FILM', 'Written response to works: films', 'film réalisateur regisseur'),
        ]), ('Themes', [(f'T{i + 1}', title, '') for i, title in enumerate(_LANG_THEMES[code])])],
        'sections_by_question': True,
    }

SPECS['9MU0'] = {
    'sid': 'EDX_ALEVEL_MUSIC_9MU0', 'subject': 'Music', 'slug': 'edxalmusic', 'category': 'Creative', 'group': 'arts',
    'page': 'music-2016', 'notes': 'Component 3: Appraising (written exam); Components 1-2 are performing and composing',
    'papers': {'03': ('Component 3: Appraising', 100, 130)},
    'sections': [('Areas of study', [
        ('AOS1', 'Vocal music', 'bach cantata mozart magic flute vaughan williams wenlock edge vocal'),
        ('AOS2', 'Instrumental music', 'vivaldi concerto clara schumann piano trio berlioz symphonie fantastique'),
        ('AOS3', 'Music for film', 'elfman batman portman duchess herrmann psycho film'),
        ('AOS4', 'Popular music and jazz', 'courtney pine kate bush hounds of love beatles revolver jazz'),
        ('AOS5', 'Fusions', 'debussy estampes familia valera miranda anoushka shankar fusion'),
        ('AOS6', 'New directions', 'cage sonatas prepared piano saariaho stravinsky rite of spring'),
    ])],
}

ART = {
    'code': '9FA0', 'sid': 'EDX_ALEVEL_FINEART_9FA0', 'subject': 'Art & Design: Fine Art', 'page': 'art-and-design-2015',
    'references': [
        {'label': 'A level Art and Design specification (all titles, including Fine Art 9FA0)',
         'url': 'https://qualifications.pearson.com/content/dam/pdf/A%20Level/Art%20and%20Design/2015/specification-and-sample-assessment-materials/gce-a-level-art-and-design-specification-issue-4.pdf'},
    ] + [{'label': f'{y} moderators\u2019 report, Component {c} (all Art and Design titles)',
          'url': f'https://qualifications.pearson.com/content/dam/pdf/A-Level/Art-and-Design/2015/Exam-materials/9ad0-0{c}-pef-{d}.pdf'}
         for y, d, c in ((2025, '20250814', 1), (2025, '20250814', 2), (2024, '20240815', 1), (2024, '20240815', 2),
                         (2023, '20230817', 1), (2022, '20220818', 1))],
}

AUDIO = r'\b(?:track|tracks|Écoutez|écoutez|Hören Sie|Hörtext|listen to|extract \d+ on|you will hear)\b'

// Subject catalogue (PRD section 2) — the source for data/subjects.json and the
// official past-paper catalogue in data/papers/*.json.
//
// Each subject lists its written papers once (`papers`) plus the first exam year;
// build.mjs multiplies that by the exam series that exist to produce paper records.
// Paper tuple: [code, title, total_marks, duration_minutes, options?]
//   options.tier            'Foundation' | 'Higher'
//   options.minutesByYear   [[fromYear, minutes], ...] when a paper's length changed

/** Latest exam series included in the generated catalogue. Raise these as papers are released. */
export const LAST_SUMMER = 2025;
export const LAST_NOVEMBER = 2024;

/** How each PRD subject category maps to a colour group and to practice modes (PRD 4.3). */
export const CATEGORY_RULES = {
  'STEM': { group: 'stem', modes: ['timed_test', 'individual'] },
  'STEM / Mixed': { group: 'stem', modes: ['timed_test', 'individual'] },
  'Applied / STEM': { group: 'applied', modes: ['timed_test', 'individual'] },
  'Humanities (Essay)': { group: 'humanities', modes: ['picker'] },
  'Humanities / Mixed': { group: 'humanities', modes: ['picker', 'timed_test'] },
  'Languages': { group: 'languages', modes: ['picker'] },
  'Applied / Vocational': { group: 'applied', modes: ['picker', 'timed_test'] },
  'Applied / Mixed': { group: 'applied', modes: ['picker', 'timed_test'] },
  'Creative': { group: 'arts', modes: [] },
};

const PEARSON = 'https://qualifications.pearson.com/en/qualifications';
const EXAM_MATERIALS = '.coursematerials.html#filterQuery=category:Pearson-UK:Category%2FExam-materials';
const AQA = 'https://www.aqa.org.uk/subjects';
const OCR = 'https://www.ocr.org.uk/qualifications';
const EDUQAS = 'https://www.eduqas.co.uk/qualifications';

const tiered = (code, title, marks, minutes, extra = {}) => [
  [`${code}F`, `${title} (Foundation)`, marks, minutes, { tier: 'Foundation', ...extra }],
  [`${code}H`, `${title} (Higher)`, marks, minutes, { tier: 'Higher', ...extra }],
];

const furtherOption = (code, title) => [code, `Paper ${code.slice(1)}: ${title}`, 75, 90];

export const subjects = [
  // ───────────────────────────── A-Level & Level 3 ─────────────────────────────
  {
    subject_id: 'EDX_ALEVEL_MATH_9MA0', level: 'A-Level', subject: 'Mathematics', board: 'Edexcel', spec_code: '9MA0',
    spec_notes: 'Pure (Papers 1 & 2), Statistics & Mechanics (Paper 3)', subject_category: 'STEM',
    sp_prefix: 'EDX_MATH', id_stem: 'EDX_9MA0', extra_hard: true,
    official_url: `${PEARSON}/edexcel-a-levels/mathematics-2017${EXAM_MATERIALS}`,
    catalogue: { first: 2018, pattern: 'summer', papers: [
      ['P1', 'Paper 1: Pure Mathematics 1', 100, 120],
      ['P2', 'Paper 2: Pure Mathematics 2', 100, 120],
      ['P3', 'Paper 3: Statistics and Mechanics', 100, 120],
    ] },
  },
  {
    subject_id: 'EDX_ALEVEL_FMATH_9FM0', level: 'A-Level', subject: 'Further Mathematics', board: 'Edexcel', spec_code: '9FM0',
    spec_notes: 'Core Pure 1 & 2, Further Pure/Stats/Mech/Decision', subject_category: 'STEM',
    sp_prefix: 'EDX_FMATH', id_stem: 'EDX_9FM0', extra_hard: true,
    official_url: `${PEARSON}/edexcel-a-levels/further-mathematics-2017${EXAM_MATERIALS}`,
    catalogue: { first: 2019, pattern: 'summer', papers: [
      ['P1', 'Paper 1: Core Pure Mathematics 1', 75, 90],
      ['P2', 'Paper 2: Core Pure Mathematics 2', 75, 90],
      furtherOption('P3A', 'Further Pure Mathematics 1'),
      furtherOption('P3B', 'Further Statistics 1'),
      furtherOption('P3C', 'Further Mechanics 1'),
      furtherOption('P3D', 'Decision Mathematics 1'),
      furtherOption('P4A', 'Further Pure Mathematics 2'),
      furtherOption('P4B', 'Further Statistics 2'),
      furtherOption('P4C', 'Further Mechanics 2'),
      furtherOption('P4D', 'Decision Mathematics 2'),
    ] },
  },
  {
    subject_id: 'EDX_ALEVEL_BIOL_9BN0', level: 'A-Level', subject: 'Biology', board: 'Edexcel', spec_code: '9BN0',
    spec_notes: 'Biology A (Salters-Nuffield) — Topics 1 to 8', subject_category: 'STEM',
    sp_prefix: 'EDX_BIOL', id_stem: 'EDX_9BN0',
    official_url: `${PEARSON}/edexcel-a-levels/biology-a-2015${EXAM_MATERIALS}`,
    catalogue: { first: 2017, pattern: 'summer', papers: [
      ['P1', 'Paper 1: The Natural Environment and Species Survival', 100, 120],
      ['P2', 'Paper 2: Energy, Exercise and Co-ordination', 100, 120],
      ['P3', 'Paper 3: General and Applied Principles in Biology', 100, 120],
    ] },
  },
  {
    subject_id: 'OCR_ALEVEL_CHEM_H432', level: 'A-Level', subject: 'Chemistry', board: 'OCR', spec_code: 'H432',
    spec_notes: 'Chemistry A — Modules 1 to 6', subject_category: 'STEM',
    sp_prefix: 'OCR_CHEM', id_stem: 'OCR_H432',
    official_url: `${OCR}/as-and-a-level/chemistry-a-h032-h432-from-2015/assessment/`,
    catalogue: { first: 2017, pattern: 'summer', papers: [
      ['P1', 'H432/01: Periodic table, elements and physical chemistry', 100, 135],
      ['P2', 'H432/02: Synthesis and analytical techniques', 100, 135],
      ['P3', 'H432/03: Unified chemistry', 70, 90],
    ] },
  },
  {
    subject_id: 'EDX_ALEVEL_PHYS_9PH0', level: 'A-Level', subject: 'Physics', board: 'Edexcel', spec_code: '9PH0',
    spec_notes: 'Physics — Modules 1 to 13', subject_category: 'STEM',
    sp_prefix: 'EDX_PHYS', id_stem: 'EDX_9PH0',
    official_url: `${PEARSON}/edexcel-a-levels/physics-2015${EXAM_MATERIALS}`,
    catalogue: { first: 2017, pattern: 'summer', papers: [
      ['P1', 'Paper 1: Advanced Physics I', 90, 105],
      ['P2', 'Paper 2: Advanced Physics II', 90, 105],
      ['P3', 'Paper 3: General and Practical Principles in Physics', 120, 150],
    ] },
  },
  {
    subject_id: 'OCR_ALEVEL_CS_H446', level: 'A-Level', subject: 'Computer Science', board: 'OCR', spec_code: 'H446',
    spec_notes: 'Computer Systems (40%), Algorithms & Programming (40%)', subject_category: 'STEM',
    sp_prefix: 'OCR_CS', id_stem: 'OCR_H446',
    official_url: `${OCR}/as-and-a-level/computer-science-h046-h446-from-2015/assessment/`,
    catalogue: { first: 2017, pattern: 'summer', papers: [
      ['P1', 'H446/01: Computer systems', 140, 150],
      ['P2', 'H446/02: Algorithms and programming', 140, 150],
    ] },
  },
  {
    subject_id: 'AQA_ALEVEL_GEOG_7037', level: 'A-Level', subject: 'Geography', board: 'AQA', spec_code: '7037',
    spec_notes: 'Paper 1 (Physical), Paper 2 (Human) — includes synoptic links', subject_category: 'Humanities / Mixed',
    sp_prefix: 'AQA_GEOG', id_stem: 'AQA_7037',
    official_url: `${AQA}/geography/a-level/geography-7037/assessment-resources`,
    catalogue: { first: 2018, pattern: 'summer', papers: [
      ['P1', 'Paper 1: Physical geography', 120, 150],
      ['P2', 'Paper 2: Human geography', 120, 150],
    ] },
  },
  {
    subject_id: 'EDX_ALEVEL_HIST_9HI0', level: 'A-Level', subject: 'History', board: 'Edexcel', spec_code: '9HI0',
    spec_notes: 'Route H: Britain Transformed (1H), USA 1955–92 (2H.2), Witch Craze (33)', subject_category: 'Humanities (Essay)',
    sp_prefix: 'EDX_HIST', id_stem: 'EDX_9HI0',
    official_url: `${PEARSON}/edexcel-a-levels/history-2015${EXAM_MATERIALS}`,
    catalogue: { first: 2017, pattern: 'summer', papers: [
      ['P1', 'Paper 1, Option 1H: Britain transformed, 1918–97', 60, 135],
      ['P2', 'Paper 2, Option 2H.2: The USA, 1955–92: conformity and challenge', 40, 90],
      ['P3', 'Paper 3, Option 33: The witch craze in Britain, Europe and North America, c1580–c1750', 60, 135],
    ] },
  },
  {
    subject_id: 'AQA_ALEVEL_POL_7152', level: 'A-Level', subject: 'Government & Politics', board: 'AQA', spec_code: '7152',
    spec_notes: 'UK Politics (Paper 1), US & Comparative (Paper 2), Political Ideas (Paper 3)', subject_category: 'Humanities (Essay)',
    sp_prefix: 'AQA_POL', id_stem: 'AQA_7152',
    official_url: `${AQA}/politics/a-level/politics-7152/assessment-resources`,
    catalogue: { first: 2019, pattern: 'summer', papers: [
      ['P1', 'Paper 1: Government and politics of the UK', 77, 120],
      ['P2', 'Paper 2: Government and politics of the USA and comparative politics', 77, 120],
      ['P3', 'Paper 3: Political ideas', 77, 120],
    ] },
  },
  {
    subject_id: 'EDX_ALEVEL_ENGLIT_9ET0', level: 'A-Level', subject: 'English Literature', board: 'Edexcel', spec_code: '9ET0',
    spec_notes: "Drama (Othello/Streetcar), Prose (Handmaid's Tale/Frankenstein), Poetry", subject_category: 'Humanities (Essay)', category_group: 'arts',
    sp_prefix: 'EDX_ENGLIT', id_stem: 'EDX_9ET0',
    official_url: `${PEARSON}/edexcel-a-levels/english-literature-2015${EXAM_MATERIALS}`,
    catalogue: { first: 2017, pattern: 'summer', papers: [
      ['P1', 'Paper 1: Drama', 60, 135],
      ['P2', 'Paper 2: Prose', 40, 75],
      ['P3', 'Paper 3: Poetry', 60, 135],
    ] },
  },
  {
    subject_id: 'AQA_ALEVEL_PSYCH_7182', level: 'A-Level', subject: 'Psychology', board: 'AQA', spec_code: '7182',
    spec_notes: 'Papers 1, 2, and 3 (Social, Memory, Biopsychology, Issues & Debates)', subject_category: 'Humanities / Mixed',
    sp_prefix: 'AQA_PSYCH', id_stem: 'AQA_7182',
    official_url: `${AQA}/psychology/a-level/psychology-7182/assessment-resources`,
    catalogue: { first: 2017, pattern: 'summer', papers: [
      ['P1', 'Paper 1: Introductory topics in psychology', 96, 120],
      ['P2', 'Paper 2: Psychology in context', 96, 120],
      ['P3', 'Paper 3: Issues and options in psychology', 96, 120],
    ] },
  },
  {
    subject_id: 'AQA_ALEVEL_SOC_7192', level: 'A-Level', subject: 'Sociology', board: 'AQA', spec_code: '7192',
    spec_notes: 'Education, Research Methods, Families, Crime & Deviance, Beliefs', subject_category: 'Humanities (Essay)',
    sp_prefix: 'AQA_SOC', id_stem: 'AQA_7192',
    official_url: `${AQA}/sociology/a-level/sociology-7192/assessment-resources`,
    catalogue: { first: 2017, pattern: 'summer', papers: [
      ['P1', 'Paper 1: Education with theory and methods', 80, 120],
      ['P2', 'Paper 2: Topics in sociology', 80, 120],
      ['P3', 'Paper 3: Crime and deviance with theory and methods', 80, 120],
    ] },
  },
  {
    subject_id: 'EDUQAS_ALEVEL_FILM_A670QS', level: 'A-Level', subject: 'Film Studies', board: 'WJEC Eduqas', spec_code: 'A670QS',
    spec_notes: 'Component 1: Varieties of Film, Component 2: Global Filmmaking', subject_category: 'Humanities (Essay)', category_group: 'arts',
    sp_prefix: 'EDUQAS_FILM', id_stem: 'EDUQAS_A670QS',
    official_url: `${EDUQAS}/film-studies-as-a-level/#tab_pastpapers`,
    catalogue: { first: 2019, pattern: 'summer', papers: [
      ['C1', 'Component 1: Varieties of film and filmmaking', 120, 150],
      ['C2', 'Component 2: Global filmmaking perspectives', 120, 150],
    ] },
  },
  {
    subject_id: 'EDUQAS_ALEVEL_DRAMA_A690QS', level: 'A-Level', subject: 'Drama and Theatre', board: 'WJEC Eduqas', spec_code: 'A690QS',
    spec_notes: 'Component 3: Text in Performance (Trojan Women, Saved, Curious Incident)', subject_category: 'Humanities (Essay)', category_group: 'arts',
    sp_prefix: 'EDUQAS_DRAMA', id_stem: 'EDUQAS_A690QS',
    official_url: `${EDUQAS}/drama-and-theatre-as-a-level/#tab_pastpapers`,
    catalogue: { first: 2018, pattern: 'summer', papers: [
      ['C3', 'Component 3: Text in performance', 120, 150],
    ] },
  },
  {
    subject_id: 'AQA_ALEVEL_SPAN_7692', level: 'A-Level', subject: 'Spanish', board: 'AQA', spec_code: '7692',
    spec_notes: 'Social Issues, Political/Artistic Culture, Literary Texts & Films', subject_category: 'Languages',
    sp_prefix: 'AQA_SPAN', id_stem: 'AQA_7692',
    official_url: `${AQA}/spanish/a-level/spanish-7692/assessment-resources`,
    catalogue: { first: 2018, pattern: 'summer', papers: [
      ['P1', 'Paper 1: Listening, reading and writing', 100, 150],
      ['P2', 'Paper 2: Writing', 80, 120],
    ] },
  },
  {
    subject_id: 'AQA_ALEVEL_ART_7202', level: 'A-Level', subject: 'Art & Design: Fine Art', board: 'AQA', spec_code: '7202',
    spec_notes: 'Portfolio (60%) & Externally Set Assignment (40%)', subject_category: 'Creative',
    sp_prefix: 'AQA_ART', id_stem: 'AQA_7202',
    official_url: 'https://www.aqa.org.uk/find-past-papers-and-mark-schemes',
    no_written_exam: 'Assessed by portfolio and an externally set assignment, so there are no written papers or question bank for this subject.',
  },
  {
    subject_id: 'OCR_L3_BUS_CTEC', level: 'Level 3', subject: 'Applied Business', board: 'OCR', spec_code: 'Cambridge Technical',
    spec_notes: 'Cambridge Technical Extended Certificate. Examined units: 1 The business environment, 2 Working in business.', subject_category: 'Applied / Vocational',
    sp_prefix: 'OCR_L3BUS', id_stem: 'OCR_CTECBUS',
    official_url: `${OCR}/cambridge-technicals/business/assessment/`,
    catalogue_note: 'OCR past papers from January 2021 to June 2025 for Units 1 and 2 (January and June series; earlier series are not public). Unit 3 Business decisions is optional and not sat at the school.',
  },
  {
    subject_id: 'OCR_L3_IT_AAQ', level: 'Level 3', subject: 'IT: Data Analytics', board: 'OCR', spec_code: 'H119',
    spec_notes: 'Cambridge Advanced National Extended Certificate (H119) and Certificate (H019).',
    subject_category: 'Applied / STEM', sp_prefix: 'OCR_L3IT', id_stem: 'OCR_AAQIT',
    official_url: `${OCR}/alternative-academic-qualifications/it-data-analytics-level-3-h019-h119/assessment/`,
    grade_policy: 'raw_marks_only',
    qualifications: [
      {code: 'H119', label: 'H119 Extended Certificate', level: 'Level 3', is_as: false},
      {code: 'H019', label: 'H019 Certificate', level: 'Level 3', is_as: false},
    ],
    catalogue_note: 'Official OCR specimens. F200 is shared by H019 and H119. F201 is part of H119 only. The Reach Free School prospectus lists Pearson V Level Digital Systems and Data as a separate qualification.',
    assessment_references: [
      {label: 'F202 Spreadsheet data modelling (mandatory NEA · H019 and H119 · ZIP)', url: 'https://www.ocr.org.uk/Images/721270-spreadsheet-data-modelling.zip'},
      {label: 'F203 Relational database design (optional NEA · H119 · PDF)', url: 'https://www.ocr.org.uk/Images/697753-relational-database-design.pdf'},
      {label: 'F204 Data and the Internet of Everything (optional NEA · H119 · PDF)', url: 'https://www.ocr.org.uk/Images/697759-data-and-the-internet-of-everything-ioe-.pdf'},
      {label: 'F205 Data visualisation (optional NEA · H119 · ZIP)', url: 'https://www.ocr.org.uk/Images/721271-data-visualisation.zip'},
      {label: 'F206 Data and digital marketing (optional NEA · H119 · ZIP)', url: 'https://www.ocr.org.uk/Images/721970-data-and-digital-marketing.zip'},
      {label: 'F200 annotated teacher specimen (PDF)', url: 'https://www.ocr.org.uk/Images/722886-fundamentals-of-data-analytics-annotated-.pdf'},
      {label: 'F201 annotated teacher specimen (PDF)', url: 'https://www.ocr.org.uk/Images/722887-big-data-and-machine-learning-annotated-.pdf'},
    ],
  },
  {
    subject_id: 'OCR_L3_SPORT_CTEC', level: 'Level 3', subject: 'Sport', board: 'OCR', spec_code: 'Cambridge Technical',
    spec_notes: 'Cambridge Technical Extended Certificate. Examined units: 1 Body systems and the effects of physical activity, 3 Sports organisation and development.', subject_category: 'Applied / Vocational',
    sp_prefix: 'OCR_L3SPORT', id_stem: 'OCR_CTECSPORT',
    official_url: `${OCR}/cambridge-technicals/sport-and-physical-activity/assessment/`,
    catalogue_note: 'OCR past papers from January 2021 to June 2025 for Units 1 and 3 (January and June series; earlier series are not public).',
  },
  {
    subject_id: 'OCR_L3_APPSCI_AAQ', level: 'Level 3', subject: 'Applied Science', board: 'OCR', spec_code: 'H151',
    spec_notes: 'Cambridge Advanced National Extended Certificate: F180, F181, F182; school options F183 and F185.', subject_category: 'Applied / STEM',
    sp_prefix: 'OCR_L3SCI', id_stem: 'OCR_AAQSCI',
    official_url: `${OCR}/alternative-academic-qualifications/applied-science-level-3-h051-h151/assessment/`,
    grade_policy: 'raw_marks_only',
    qualifications: [{code: 'H151', label: 'Level 3', is_as: false}],
    catalogue_note: 'Official F180 and F181 samples. Public source restrictions leave some questions unavailable; coverage is shown on each paper. NEA assignments are reference resources, not scored practice. No matching public live papers were found on 25 November 2026.',
  },

  // ─────────────────────────────────── GCSE ───────────────────────────────────
  {
    subject_id: 'EDX_GCSE_MATH_1MA1', level: 'GCSE', subject: 'Mathematics', board: 'Edexcel', spec_code: '1MA1',
    spec_notes: 'Paper 1 (Non-Calc), Papers 2 & 3 (Calc) — Foundation & Higher', subject_category: 'STEM',
    sp_prefix: 'EDX_GCSE_MATH', id_stem: 'EDX_1MA1',
    official_url: `${PEARSON}/edexcel-gcses/mathematics-2015${EXAM_MATERIALS}`,
    catalogue: { first: 2017, pattern: 'summer+november', papers: [
      ...tiered('P1', 'Paper 1 (Non-Calculator)', 80, 90),
      ...tiered('P2', 'Paper 2 (Calculator)', 80, 90),
      ...tiered('P3', 'Paper 3 (Calculator)', 80, 90),
    ] },
  },
  {
    // The four GCSE sciences are Pearson Edexcel (confirmed by the project owner). The PRD table
    // still shows AQA's codes (8464, 8461–8463) and topic splits for these rows; Edexcel's are used here.
    subject_id: 'EDX_GCSE_COMBSCI_1SC0', level: 'GCSE', subject: 'Combined Science (Double Award)', board: 'Edexcel', spec_code: '1SC0',
    spec_notes: 'Biology, Chemistry & Physics (6 Papers, Foundation & Higher)', subject_category: 'STEM',
    sp_prefix: 'EDX_GCSE_COMBSCI', id_stem: 'EDX_1SC0',
    // One subject with one double-award target grade; Practice can narrow to one science.
    grade_scheme: 'gcse_combined', sciences: ['Biology', 'Chemistry', 'Physics'],
    official_url: `${PEARSON}/edexcel-gcses/sciences-2016${EXAM_MATERIALS}`,
    catalogue: { first: 2018, pattern: 'summer', papers: [
      ...tiered('1B', 'Paper 1: Biology 1', 60, 70), ...tiered('2B', 'Paper 2: Biology 2', 60, 70),
      ...tiered('1C', 'Paper 3: Chemistry 1', 60, 70), ...tiered('2C', 'Paper 4: Chemistry 2', 60, 70),
      ...tiered('1P', 'Paper 5: Physics 1', 60, 70), ...tiered('2P', 'Paper 6: Physics 2', 60, 70),
    ] },
  },
  {
    subject_id: 'EDX_GCSE_BIOL_1BI0', level: 'GCSE', subject: 'Biology (Triple / Separate Science)', board: 'Edexcel', spec_code: '1BI0',
    spec_notes: 'Paper 1 (Topics 1–5) & Paper 2 (Topics 1, 6–9)', subject_category: 'STEM',
    sp_prefix: 'EDX_GCSE_BIOL', id_stem: 'EDX_1BI0',
    official_url: `${PEARSON}/edexcel-gcses/sciences-2016${EXAM_MATERIALS}`,
    catalogue: { first: 2018, pattern: 'summer', papers: [...tiered('1', 'Paper 1', 100, 105), ...tiered('2', 'Paper 2', 100, 105)] },
  },
  {
    subject_id: 'EDX_GCSE_CHEM_1CH0', level: 'GCSE', subject: 'Chemistry (Triple / Separate Science)', board: 'Edexcel', spec_code: '1CH0',
    spec_notes: 'Paper 1 (Topics 1–5) & Paper 2 (Topics 1, 6–9)', subject_category: 'STEM',
    sp_prefix: 'EDX_GCSE_CHEM', id_stem: 'EDX_1CH0',
    official_url: `${PEARSON}/edexcel-gcses/sciences-2016${EXAM_MATERIALS}`,
    catalogue: { first: 2018, pattern: 'summer', papers: [...tiered('1', 'Paper 1', 100, 105), ...tiered('2', 'Paper 2', 100, 105)] },
  },
  {
    subject_id: 'EDX_GCSE_PHYS_1PH0', level: 'GCSE', subject: 'Physics (Triple / Separate Science)', board: 'Edexcel', spec_code: '1PH0',
    spec_notes: 'Paper 1 (Topics 1–7, incl. Astronomy) & Paper 2 (Topics 1, 8–15)', subject_category: 'STEM',
    sp_prefix: 'EDX_GCSE_PHYS', id_stem: 'EDX_1PH0',
    official_url: `${PEARSON}/edexcel-gcses/sciences-2016${EXAM_MATERIALS}`,
    catalogue: { first: 2018, pattern: 'summer', papers: [...tiered('1', 'Paper 1', 100, 105), ...tiered('2', 'Paper 2', 100, 105)] },
  },
  {
    subject_id: 'OCR_GCSE_CS_J277', level: 'GCSE', subject: 'Computer Science', board: 'OCR', spec_code: 'J277',
    spec_notes: 'Paper 1 (Computer Systems) & Paper 2 (Computational Thinking & Algorithms)', subject_category: 'STEM',
    sp_prefix: 'OCR_GCSE_CS', id_stem: 'OCR_J277',
    official_url: `${OCR}/gcse/computer-science-j277-from-2020/assessment/`,
    catalogue: { first: 2022, pattern: 'summer', papers: [
      ['P1', 'J277/01: Computer systems', 80, 90],
      ['P2', 'J277/02: Computational thinking, algorithms and programming', 80, 90],
    ] },
  },
  {
    subject_id: 'AQA_GCSE_ENGLANG_8700', level: 'GCSE', subject: 'English Language', board: 'AQA', spec_code: '8700',
    spec_notes: "Paper 1 (Creative Reading & Writing), Paper 2 (Writers' Viewpoints)", subject_category: 'Humanities (Essay)', category_group: 'arts',
    grade_policy: 'raw_marks_only',
    sp_prefix: 'AQA_GCSE_ENGLANG', id_stem: 'AQA_8700',
    official_url: `${AQA}/english/gcse/english-8700/assessment-resources`,
    catalogue: { first: 2017, pattern: 'summer+november', papers: [
      ['P1', 'Paper 1: Explorations in creative reading and writing', 80, 105],
      ['P2', "Paper 2: Writers' viewpoints and perspectives", 80, 105],
    ] },
  },
  {
    subject_id: 'EDUQAS_GCSE_ENGLIT_C720QS', level: 'GCSE', subject: 'English Literature', board: 'WJEC Eduqas', spec_code: 'C720QS',
    spec_notes: 'Shakespeare, Post-1914 Prose/Drama, 19th Century Prose & Poetry', subject_category: 'Humanities (Essay)', category_group: 'arts',
    sp_prefix: 'EDUQAS_GCSE_ENGLIT', id_stem: 'EDUQAS_C720QS',
    official_url: `${EDUQAS}/english-literature-gcse/#tab_pastpapers`,
    catalogue: { first: 2017, pattern: 'summer', papers: [
      ['C1', 'Component 1: Shakespeare and Poetry', 80, 120],
      ['C2', 'Component 2: Post-1914 Prose/Drama, 19th Century Prose and Unseen Poetry', 120, 150],
    ] },
  },
  {
    subject_id: 'AQA_GCSE_GEOG_8035', level: 'GCSE', subject: 'Geography', board: 'AQA', spec_code: '8035',
    spec_notes: 'Paper 1 (Physical), Paper 2 (Human), Paper 3 (Geographical Applications)', subject_category: 'Humanities / Mixed',
    sp_prefix: 'AQA_GCSE_GEOG', id_stem: 'AQA_8035',
    official_url: `${AQA}/geography/gcse/geography-8035/assessment-resources`,
    catalogue: { first: 2018, pattern: 'summer', papers: [
      ['P1', 'Paper 1: Living with the physical environment', 88, 90],
      ['P2', 'Paper 2: Challenges in the human environment', 88, 90],
      ['P3', 'Paper 3: Geographical applications', 76, 90, { minutesByYear: [[2018, 75], [2024, 90]] }],
    ] },
  },
  {
    subject_id: 'OCR_GCSE_HIST_J411', level: 'GCSE', subject: 'History', board: 'OCR', spec_code: 'J411',
    spec_notes: 'History B (Schools History Project): Crime and Punishment with The Norman Conquest (J411/14), History Around Us (J411/21), Viking Expansion with Living under Nazi Rule (J411/33)', subject_category: 'Humanities (Essay)',
    sp_prefix: 'OCR_GCSE_HIST', id_stem: 'OCR_J411',
    official_url: `${OCR}/gcse/history-b-schools-history-project-j411-from-2016/assessment/`,
    catalogue: { first: 2018, pattern: 'summer', papers: [
      ['14', 'J411/14: Crime and Punishment, c.1250 to present with The Norman Conquest, 1065–1087', 80, 105],
      ['21', 'J411/21: History Around Us', 50, 60],
      ['33', 'J411/33: Viking Expansion, c.750–c.1050 with Living under Nazi Rule, 1933–1945', 80, 105],
    ] },
  },
  {
    subject_id: 'AQA_GCSE_RS_8062', level: 'GCSE', subject: 'Religious Studies (RE)', board: 'AQA', spec_code: '8062',
    spec_notes: 'Specification A — Christianity, Islam & Four Religious/Ethical Themes', subject_category: 'Humanities (Essay)',
    sp_prefix: 'AQA_GCSE_RS', id_stem: 'AQA_8062',
    official_url: `${AQA}/religious-studies/gcse/religious-studies-a-8062/assessment-resources`,
    catalogue: { first: 2018, pattern: 'summer', papers: [
      ['P1', 'Paper 1: The study of religions: beliefs, teachings and practices', 102, 105],
      ['P2', 'Paper 2: Thematic studies', 99, 105],
    ] },
  },
  {
    subject_id: 'EDX_GCSE_SPAN_1SP1', level: 'GCSE', subject: 'Spanish', board: 'Edexcel', spec_code: '1SP1',
    spec_notes: 'Listening, Speaking, Reading & Writing across six thematic contexts (2024 specification, first exams June 2026)', subject_category: 'Languages',
    sp_prefix: 'EDX_GCSE_SPAN', id_stem: 'EDX_1SP1',
    official_url: `${PEARSON}/edexcel-gcses/spanish-2024${EXAM_MATERIALS}`,
    tiers: ['Foundation', 'Higher'],
    catalogue_note: 'Official Pearson sample papers are available for both tiers. Listening requires a recording. Speaking is for partner or teacher practice.',
    catalogue: { first: 2026, pattern: 'summer', papers: [
      ['2F', 'Paper 2: Listening and understanding (Foundation)', 50, 45, { tier: 'Foundation' }],
      ['2H', 'Paper 2: Listening and understanding (Higher)', 50, 60, { tier: 'Higher' }],
      ['3F', 'Paper 3: Reading and understanding (Foundation)', 50, 45, { tier: 'Foundation' }],
      ['3H', 'Paper 3: Reading and understanding (Higher)', 50, 60, { tier: 'Higher' }],
      ['4F', 'Paper 4: Writing (Foundation)', 50, 75, { tier: 'Foundation' }],
      ['4H', 'Paper 4: Writing (Higher)', 50, 80, { tier: 'Higher' }],
    ] },
  },
  {
    subject_id: 'EDX_GCSE_BUS_1BS0', level: 'GCSE', subject: 'Business', board: 'Edexcel', spec_code: '1BS0',
    spec_notes: 'Theme 1 (Investigating Small Business) & Theme 2 (Building a Business)', subject_category: 'Humanities / Mixed',
    sp_prefix: 'EDX_GCSE_BUS', id_stem: 'EDX_1BS0',
    official_url: `${PEARSON}/edexcel-gcses/business-2017${EXAM_MATERIALS}`,
    catalogue: { first: 2019, pattern: 'summer', papers: [
      ['P1', 'Paper 1: Investigating small business', 90, 105],
      ['P2', 'Paper 2: Building a business', 90, 105],
    ] },
  },
  {
    subject_id: 'AQA_GCSE_BUS_8132', level: 'GCSE', subject: 'Business', board: 'AQA', spec_code: '8132',
    spec_notes: 'Operations and HRM (Paper 1), Marketing and finance (Paper 2)', subject_category: 'Humanities / Mixed',
    sp_prefix: 'AQA_GCSE_BUS', id_stem: 'AQA_8132',
    official_url: `${AQA}/business/gcse/business-8132/assessment-resources`,
    catalogue: { first: 2019, pattern: 'summer', papers: [
      ['P1', 'Paper 1: Influences of operations and HRM on business activity', 90, 105],
      ['P2', 'Paper 2: Influences of marketing and finance on business activity', 90, 105],
    ] },
  },
  {
    subject_id: 'AQA_GCSE_PSYCH_8182', level: 'GCSE', subject: 'Psychology', board: 'AQA', spec_code: '8182',
    spec_notes: 'Cognition & Behaviour (Paper 1), Social Context & Behaviour (Paper 2)', subject_category: 'Humanities / Mixed',
    sp_prefix: 'AQA_GCSE_PSYCH', id_stem: 'AQA_8182',
    official_url: `${AQA}/psychology/gcse/psychology-8182/assessment-resources`,
    catalogue: { first: 2019, pattern: 'summer', papers: [
      ['P1', 'Paper 1: Cognition and behaviour', 100, 105],
      ['P2', 'Paper 2: Social context and behaviour', 100, 105],
    ] },
  },
  {
    subject_id: 'EDUQAS_GCSE_DRAMA_C690QS', level: 'GCSE', subject: 'Drama', board: 'WJEC Eduqas', spec_code: 'C690QS',
    spec_notes: 'Component 3: Interpreting Theatre (Written Exam)', subject_category: 'Humanities (Essay)', category_group: 'arts',
    sp_prefix: 'EDUQAS_GCSE_DRAMA', id_stem: 'EDUQAS_C690QS',
    official_url: `${EDUQAS}/drama-gcse/#tab_pastpapers`,
    catalogue: { first: 2018, pattern: 'summer', papers: [
      ['C3', 'Component 3: Interpreting theatre', 60, 90],
    ] },
  },
  {
    subject_id: 'OCR_GCSE_PE_J587', level: 'GCSE', subject: 'Physical Education (PE)', board: 'OCR', spec_code: 'J587',
    spec_notes: 'Physical Factors Affecting Performance & Socio-Cultural Issues', subject_category: 'STEM / Mixed',
    sp_prefix: 'OCR_GCSE_PE', id_stem: 'OCR_J587',
    official_url: `${OCR}/gcse/physical-education-j587-from-2016/assessment/`,
    catalogue: { first: 2018, pattern: 'summer', papers: [
      ['P1', 'J587/01: Physical factors affecting performance', 60, 60],
      ['P2', 'J587/02: Socio-cultural issues and sports psychology', 60, 60],
    ] },
  },
  {
    subject_id: 'OCR_GCSE_SPORT_J829', level: 'GCSE', subject: 'Sport Studies (Cambridge National)', board: 'OCR', spec_code: 'J829',
    spec_notes: 'Cambridge National Level 1/Level 2. Examined unit R184: Contemporary issues in sport (NEA units R185-R187 are coursework).', subject_category: 'Applied / Vocational',
    sp_prefix: 'OCR_CNSPST', id_stem: 'OCR_J829', grade_scheme: 'cnat',
    official_url: `${OCR}/cambridge-nationals/sport-studies-level-1-2-j829/assessment/`,
    catalogue_note: 'OCR R184 papers from January 2024 (first exams of the 2022 specification) to May 2025, plus the official sample paper.',
  },
  {
    subject_id: 'OCR_GCSE_SPORT_J828', level: 'GCSE', subject: 'Sport Science (Cambridge National)', board: 'OCR', spec_code: 'J828',
    spec_notes: 'Cambridge National Level 1/Level 2. Examined unit R180: Reducing the risk of sports injuries and dealing with common medical conditions (NEA units R181-R183 are coursework).', subject_category: 'Applied / Vocational',
    sp_prefix: 'OCR_CNSPSC', id_stem: 'OCR_J828', grade_scheme: 'cnat',
    official_url: `${OCR}/cambridge-nationals/sport-science-level-1-2-j828/assessment/`,
    catalogue_note: 'OCR R180 papers from January 2024 (first exams of the 2022 specification) to May 2025, plus the official sample paper.',
  },
  {
    subject_id: 'EDUQAS_GCSE_FOOD_C560P1', level: 'GCSE', subject: 'Food Preparation & Nutrition', board: 'WJEC Eduqas', spec_code: 'C560P1',
    spec_notes: 'Principles of Food Preparation and Nutrition (Written Exam)', subject_category: 'Applied / Mixed',
    sp_prefix: 'EDUQAS_GCSE_FOOD', id_stem: 'EDUQAS_C560P1',
    official_url: `${EDUQAS}/food-preparation-and-nutrition-gcse/#tab_pastpapers`,
    catalogue: { first: 2018, pattern: 'summer', papers: [
      ['C1', 'Component 1: Principles of food preparation and nutrition', 100, 105],
    ] },
  },
  {
    subject_id: 'AQA_GCSE_ART_8201', level: 'GCSE', subject: 'Art & Design', board: 'AQA', spec_code: '8201',
    spec_notes: 'Portfolio (60%) & Externally Set Assignment (40%)', subject_category: 'Creative',
    sp_prefix: 'AQA_GCSE_ART', id_stem: 'AQA_8201',
    official_url: 'https://www.aqa.org.uk/find-past-papers-and-mark-schemes',
    no_written_exam: 'Assessed by portfolio and an externally set assignment, so there are no written papers or question bank for this subject.',
  },
];

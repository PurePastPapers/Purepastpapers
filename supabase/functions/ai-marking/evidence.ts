/**
 * Small, reviewed server-side evidence catalogue for AI marking.
 *
 * This is intentionally an allowlist, not a resolver over client supplied material or
 * every PPP pack. Each entry was checked against its published question and mark-scheme
 * crop. Entries stay unavailable unless their exact canonical question ID and (when
 * supplied) part label match.
 */
export type EvidencePoint = { id: string; marks: number; criterion: string };

export type Evidence = {
  questionId: string;
  partId: string | null;
  board: string;
  qualification: string;
  paper: string;
  series: string;
  revision: string;
  maxMarks: number;
  question: string;
  rules: string;
  points: readonly EvidencePoint[];
  requiresAnswerImage: boolean;
  linkedGroupId?: string;
  source: {
    questionPdfUrl: string;
    markSchemePdfUrl: string;
    questionSourceSha256: string;
    schemeSourceSha256: string;
    questionAsset: string;
    schemeAsset: string;
    questionAssetSha256: string;
    schemeAssetSha256: string;
    contextAsset?: string;
    contextAssetSha256?: string;
    schemeScope: 'part';
    schemeCheck: 'verified' | 'reference_matched' | 'manually_verified';
  };
};

const records: readonly Evidence[] = [
  {
    questionId: 'EDX_9MA0_2018_JUNE_01_Q06_U01',
    partId: '(a)',
    linkedGroupId: 'LINKED_EDX_9MA0_2018_JUNE_01_Q06_U01',
    board: 'Pearson Edexcel',
    qualification: 'A-level Mathematics (9MA0)',
    paper: 'June 2018 · A-Level Pure Mathematics 01 · Question 6(a)',
    series: 'June 2018',
    revision: 'ba372695f8ccd8239f9910602036ee8d368cbb66450e50a97834df8e8a1a7da5:51437fbea531d172d035f10c86ed75ce28251ee726d203393a7f85620bbb9b05',
    maxMarks: 3,
    question: 'The circle C has centre A with coordinates (7, 5). The line l, with equation y = 2x + 1, is the tangent to C at the point P, as shown in Figure 3. Show that an equation of the line PA is 2y + x = 17.',
    rules: 'Award M1 for using perpendicular gradients to deduce that the gradient of PA is −1/2; condone a missing negative sign only if followed by correct work. Award M1 for the method of finding the equation of a line with gradient −1/2 through (7, 5); a sight of y − 5 = −1/2(x − 7) is sufficient for this method mark. If using y = mx + c, the candidate must proceed to c = ... to score this method mark. Award A1 for completing the proof with no errors or omissions to obtain 2y + x = 17. A correct alternate form of the final equation is equivalent.',
    points: [
      { id: 'M1', marks: 1, criterion: 'Uses perpendicular gradients to deduce that the gradient of PA is −1/2.' },
      { id: 'M1_2', marks: 1, criterion: 'Finds the equation of a line with gradient −1/2 through point (7, 5); sight of y − 5 = −1/2(x − 7) is sufficient.' },
      { id: 'A1', marks: 1, criterion: 'Completes the proof with no errors or omissions and obtains 2y + x = 17 (or an equivalent equation).' },
    ],
    requiresAnswerImage: false,
    source: {
      questionPdfUrl: 'https://qualifications.pearson.com/content/dam/pdf/A-Level/Mathematics/2017/Exam-materials/9ma0-01-que-2018.pdf',
      markSchemePdfUrl: 'https://qualifications.pearson.com/content/dam/pdf/A-Level/Mathematics/2017/Exam-materials/9ma0-01-ms-2018.pdf',
      questionSourceSha256: 'ba372695f8ccd8239f9910602036ee8d368cbb66450e50a97834df8e8a1a7da5',
      schemeSourceSha256: '51437fbea531d172d035f10c86ed75ce28251ee726d203393a7f85620bbb9b05',
      questionAsset: 'assets/maths/EDX_9MA0_2018_JUNE_01/Q06_U01.webp',
      schemeAsset: 'assets/maths/EDX_9MA0_2018_JUNE_01/Q06_U01_scheme.webp',
      questionAssetSha256: '1e56d1d228755e4e2bbac4a6b33e57225e253461b9bc2c316db35dc6a5493aad',
      schemeAssetSha256: '74db0442f8a7d223f297401dd8ef8a17da36c88ff75300a8e610466b4396cd29',
      contextAsset: 'assets/maths/EDX_9MA0_2018_JUNE_01/Q06_U01_context.webp',
      contextAssetSha256: '7753adec404434e1f52ed6537c343646af9a3af963e12836cdf907b658cefb92',
      schemeScope: 'part',
      schemeCheck: 'verified',
    },
  },
  {
    questionId: 'EDX_9MA0_2025_JUNE_01_Q01_U01',
    partId: '(a)',
    board: 'Pearson Edexcel',
    qualification: 'A-level Mathematics (9MA0)',
    paper: 'June 2025 · A-Level Pure Mathematics 01 · Question 1(a)',
    series: 'June 2025',
    revision: '1978a481f19625e3ba1fbffe96fa1503f6a5af5fc3d791185a95a86751c0abaf:a155a61cdb93d074fc98659fb85dce7a438b98ef7a4c3363d64097f64fb6e9f9',
    maxMarks: 1,
    question: 'The point P(6, −4) lies on the curve with equation y = f(x), x ∈ ℝ. Find the point to which P is mapped when the curve with equation y = f(x) is transformed to the curve with equation y = f(x + 2).',
    rules: 'Award the single B1 mark for the correct mapped point. Accept an equivalent statement of the coordinates; an explanation is not required.',
    points: [{ id: 'B1', marks: 1, criterion: 'The point is (4, −4), or equivalently x = 4 and y = −4.' }],
    requiresAnswerImage: false,
    source: {
      questionPdfUrl: 'https://qualifications.pearson.com/content/dam/pdf/A-Level/Mathematics/2017/Exam-materials/9ma0-01-que-20250605.pdf',
      markSchemePdfUrl: 'https://qualifications.pearson.com/content/dam/pdf/A-Level/Mathematics/2017/Exam-materials/9ma0-01-rms-20250814.pdf',
      questionSourceSha256: '1978a481f19625e3ba1fbffe96fa1503f6a5af5fc3d791185a95a86751c0abaf',
      schemeSourceSha256: 'a155a61cdb93d074fc98659fb85dce7a438b98ef7a4c3363d64097f64fb6e9f9',
      questionAsset: 'assets/maths/EDX_9MA0_2025_JUNE_01/Q01_U01.webp',
      schemeAsset: 'assets/maths/EDX_9MA0_2025_JUNE_01/Q01_U01_scheme.webp',
      questionAssetSha256: '271676f33d23b3e3874ea3d40e9c8eb540d816919aac54938499393795512dd6',
      schemeAssetSha256: '6542010c91807f75d966ce623cc678b7019be7d0561102453cdac39109e32308',
      schemeScope: 'part',
      schemeCheck: 'verified',
    },
  },
  {
    questionId: 'EDX_9FM0_2025_JUNE_P1_Q01_U01',
    partId: '(a)',
    board: 'Pearson Edexcel',
    qualification: 'A-level Further Mathematics (9FM0)',
    paper: 'June 2025 · Paper 1: Core Pure Mathematics 1 · Question 1(a)',
    series: 'June 2025',
    revision: '091a15121bf61d6f75941ab33b67dedeb22bd6204e96fddf543ad8e666d907b7:bc0d3d97970d723b81348b95632ceab64a73b29aa89cad137c264c832efdc643',
    maxMarks: 3,
    question: 'The matrix M = ((3, 6, 0), (a, 3, 1), (2, a, a)), where a is a constant. Determine the values of a for which M is singular.',
    rules: 'Award M1 for finding det(M) and setting it equal to zero; dM1 for solving the resulting quadratic equation; A1 for both correct values. Accept a correct determinant by an equivalent method, including the vector product method. Allow the published sign variants ±3(3a − a) ± 6(a² − 2) ± 0(a² − 6) = 0; do not allow sign slips in minors. The determinant need not be simplified. A correct pair of values without method may earn all three marks.',
    points: [
      { id: 'M1', marks: 1, criterion: 'Finds the determinant of M and sets it equal to zero.' },
      { id: 'dM1', marks: 1, criterion: 'Solves the resulting quadratic equation (the student’s correct three-term quadratic, or 3TQ).' },
      { id: 'A1', marks: 1, criterion: 'Both values a = −1 and a = 2.' },
    ],
    requiresAnswerImage: false,
    source: {
      questionPdfUrl: 'https://qualifications.pearson.com/content/dam/pdf/A-Level/Mathematics/2017/Exam-materials/9fm0-01-que-20250521.pdf',
      markSchemePdfUrl: 'https://qualifications.pearson.com/content/dam/pdf/A-Level/Mathematics/2017/Exam-materials/9fm0-01-rms-20250814.pdf',
      questionSourceSha256: '091a15121bf61d6f75941ab33b67dedeb22bd6204e96fddf543ad8e666d907b7',
      schemeSourceSha256: 'bc0d3d97970d723b81348b95632ceab64a73b29aa89cad137c264c832efdc643',
      questionAsset: 'assets/fmaths/EDX_9FM0_2025_JUNE_P1/Q01_U01.webp',
      schemeAsset: 'assets/fmaths/EDX_9FM0_2025_JUNE_P1/Q01_U01_scheme.webp',
      questionAssetSha256: '40d4616d96ea2a3170c051a60daf87009730b29a563cb6c95aec49d09d5f6050',
      schemeAssetSha256: 'e5e6bee56b945e06ee6a7e889b9f9f6b11a403f083f316a6a5d075d434fbe601',
      schemeScope: 'part',
      schemeCheck: 'verified',
    },
  },
  {
    questionId: 'EDX_9BN0_2025_JUNE_01_Q01_U01',
    partId: '(a)',
    board: 'Pearson Edexcel',
    qualification: 'A-level Biology A (9BN0)',
    paper: 'June 2025 · Paper 1: The Natural Environment and Species Survival · Question 1(a)',
    series: 'June 2025',
    revision: '941752a6b1e168a117e62e520f28f92696e996de83ea0ec39d95d6681ae7ffae:3bdcd0342583fa523b08b7ce03e43383e3f6a9c38cb4b8c54d61553d18bc6bad',
    maxMarks: 3,
    question: 'State three changes that take place in the body of a mammal in the first 24 hours after death.',
    rules: 'Award exactly one mark for each of the three published rubric categories, up to three. The third category is one mark total for any one of its listed alternatives (autolysis, bloating, fall in pH, or skin discolouration); multiple alternatives from that same category do not earn multiple marks. Ignore explanations. For temperature, allow an increase only if qualified; do not allow “increase or decrease” without a reason for a possible increase. For rigor mortis, allow “stiffening of the muscles”; do not allow “contraction of the muscles”. Autolysis may be described as breakdown of the body by its own enzymes. Allow livor mortis, hypostasis, or blood pooling; allow a named colour for skin discolouration.',
    points: [
      { id: 'P1', marks: 1, criterion: 'Fall in body temperature (algor mortis or cooling); an increase in temperature only when qualified.' },
      { id: 'P2', marks: 1, criterion: 'Rigor mortis, or stiffening of the muscles.' },
      { id: 'P3', marks: 1, criterion: 'Autolysis, bloating, fall in pH, or skin discolouration (including livor mortis, hypostasis, or blood pooling).' },
    ],
    requiresAnswerImage: false,
    source: {
      questionPdfUrl: 'https://qualifications.pearson.com/content/dam/pdf/A-Level/Biology/2015/Exam-materials/9bn0-01-que-20250606.pdf',
      markSchemePdfUrl: 'https://qualifications.pearson.com/content/dam/pdf/A-Level/Biology/2015/Exam-materials/9bn0-01-rms-20250814.pdf',
      questionSourceSha256: '941752a6b1e168a117e62e520f28f92696e996de83ea0ec39d95d6681ae7ffae',
      schemeSourceSha256: '3bdcd0342583fa523b08b7ce03e43383e3f6a9c38cb4b8c54d61553d18bc6bad',
      questionAsset: 'assets/biology/EDX_9BN0_2025_JUNE_01/Q01_U01.webp',
      schemeAsset: 'assets/biology/EDX_9BN0_2025_JUNE_01/Q01_U01_scheme.webp',
      questionAssetSha256: '89331e352d56ef7d90c2e001c7e8e927754ef21a9cde3d18f61f9013938fe063',
      schemeAssetSha256: '1c5606c589cb7e5823be5ecee73fbc0931b675a3e204b16ce91ce304db56987e',
      schemeScope: 'part',
      schemeCheck: 'verified',
    },
  },
  {
    questionId: 'EDX_9PH0_2025_JUNE_01_Q11_U01',
    partId: '(a)',
    board: 'Pearson Edexcel',
    qualification: 'A-level Physics (9PH0)',
    paper: 'June 2025 · Paper 1: Advanced Physics I · Question 11(a)',
    series: 'June 2025',
    revision: 'e426226b7b17234c7589bc25e0df2f8480b705129a465937b1db823fc42e4fe5:01af25a6d224d05d8a96443f48e0a213a9015100d310fd7aa561ccfd0b9568b6',
    maxMarks: 2,
    question: 'Sketch the current–potential difference graph for a diode. The printed answer axes are labelled Current and Potential difference.',
    rules: 'Requires review of the answer image. Award one mark for zero current for potential difference less than zero (ignore any breakdown potential difference; allow current close to zero). Award one mark for current remaining zero from zero to a positive potential difference and then increasing with a steep gradient. Allow a curve or a positively sloping straight line instead of an abrupt right angle, but only after a visible zero-current segment at positive voltage. Do not award P2 when current begins rising at the origin.',
    points: [
      { id: 'P1', marks: 1, criterion: 'Current is zero for potential difference below zero; ignore any breakdown potential difference and allow current close to zero.' },
      { id: 'P2', marks: 1, criterion: 'Current remains zero from zero to a positive potential difference, then increases with a steep gradient. A curve or positively sloping straight line is acceptable only after a visible zero-current segment to the right of the vertical axis. A rise beginning at the origin does not earn this point.' },
    ],
    requiresAnswerImage: true,
    source: {
      questionPdfUrl: 'https://qualifications.pearson.com/content/dam/pdf/A-Level/Physics/2015/Exam-materials/9ph0-01-que-20250524.pdf',
      markSchemePdfUrl: 'https://qualifications.pearson.com/content/dam/pdf/A-Level/Physics/2015/Exam-materials/9ph0-01-rms-20250814.pdf',
      questionSourceSha256: 'e426226b7b17234c7589bc25e0df2f8480b705129a465937b1db823fc42e4fe5',
      schemeSourceSha256: '01af25a6d224d05d8a96443f48e0a213a9015100d310fd7aa561ccfd0b9568b6',
      questionAsset: 'assets/physics/EDX_9PH0_2025_JUNE_01/Q11_U01.webp',
      schemeAsset: 'assets/physics/EDX_9PH0_2025_JUNE_01/Q11_U01_scheme.webp',
      questionAssetSha256: '938a709f6a44eef279ccfbbdd319b3cadb04f36425e0b1b5715bcf623c011d85',
      schemeAssetSha256: '6764a0111c5acab0d1c6f41d403a3078c29ef28a7f1ff079673693be231dcba8',
      schemeScope: 'part',
      schemeCheck: 'verified',
    },
  },
  {
    questionId: 'OCR_H432_2025_JUNE_01_Q01_W',
    partId: null,
    board: 'OCR',
    qualification: 'A-level Chemistry A (H432)',
    paper: 'June 2025 · H432/01: Periodic table, elements and physical chemistry · Question 1',
    series: 'June 2025',
    revision: '326fb2e1f66ff9ded2ec01f098634bed5b0dc8a6ac1f1ba356843e528f821bc7:a6bac8e7c1d4f4233ad69d4a3ed315028b38eb1f8d7ad966862d855341ddef36',
    maxMarks: 1,
    question: 'The table shows the number of protons and neutrons in four different atoms: W has 17 protons and 18 neutrons; X has 18 protons and 18 neutrons; Y has 19 protons and 18 neutrons; Z has 18 protons and 19 neutrons. Which two atoms are isotopes of the same element? A: W and X; B: X and Y; C: X and Z; D: Y and Z.',
    rules: 'Award the single mark for option C only.',
    points: [{ id: 'P1', marks: 1, criterion: 'Selects C: X and Z.' }],
    requiresAnswerImage: false,
    source: {
      questionPdfUrl: 'https://www.ocr.org.uk/Images/752372-question-paper-periodic-table-elements-and-physical-chemistry.pdf',
      markSchemePdfUrl: 'https://www.ocr.org.uk/Images/752497-mark-scheme-periodic-table-elements-and-physical-chemistry.pdf',
      questionSourceSha256: '326fb2e1f66ff9ded2ec01f098634bed5b0dc8a6ac1f1ba356843e528f821bc7',
      schemeSourceSha256: 'a6bac8e7c1d4f4233ad69d4a3ed315028b38eb1f8d7ad966862d855341ddef36',
      questionAsset: 'assets/chem/OCR_H432_2025_JUNE_01/Q01.webp',
      schemeAsset: 'assets/chem/OCR_H432_2025_JUNE_01/Q01_scheme.webp',
      questionAssetSha256: '8d51d046c9eb60382a3297a0c78053f6102d3809f4a36ef93dad7738a81b68f5',
      schemeAssetSha256: '27a78ff417f6975c64f9fc3934f6e00dde6f3c297ee2f924840edaec1edb7d1e',
      schemeScope: 'part',
      schemeCheck: 'manually_verified',
    },
  },
  {
    questionId: 'OCR_H446_2025_JUNE_01_Q01_a',
    partId: '(a)',
    board: 'OCR',
    qualification: 'A-level Computer Science (H446)',
    paper: 'June 2025 · H446/01: Computer systems · Question 1(a)',
    series: 'June 2025',
    revision: '66228b8e36930839b176976f773cc3ac4a90bd01258edce7145e843de6e402fc:42e4af642cc47d234257ed6a3667eea7bea4f5c504d46d345eae7f0516ba2d4f',
    maxMarks: 3,
    question: 'Charlie’s computer contains a data bus, an address bus and a control bus. State the purpose of each of these three buses.',
    rules: 'Award at most one mark for each correctly described bus, to a maximum of three. Data bus carries data/instructions between hardware components (for example CPU and memory). Address bus carries the memory address/location where data will be sent to or retrieved from. Control bus carries control signals to control/coordinate CPU operations.',
    points: [
      { id: 'P1', marks: 1, criterion: 'Data bus transmits/carries data or instructions between hardware components, such as between CPU and memory.' },
      { id: 'P2', marks: 1, criterion: 'Address bus transmits/carries the memory address/location where data will be sent to or retrieved from.' },
      { id: 'P3', marks: 1, criterion: 'Control bus transmits/carries control signal(s) to control/coordinate CPU operations.' },
    ],
    requiresAnswerImage: false,
    source: {
      questionPdfUrl: 'https://www.ocr.org.uk/Images/752247-question-paper-computer-systems.pdf',
      markSchemePdfUrl: 'https://www.ocr.org.uk/Images/752415-mark-scheme-computer-systems.pdf',
      questionSourceSha256: '66228b8e36930839b176976f773cc3ac4a90bd01258edce7145e843de6e402fc',
      schemeSourceSha256: '42e4af642cc47d234257ed6a3667eea7bea4f5c504d46d345eae7f0516ba2d4f',
      questionAsset: 'assets/cs/OCR_H446_2025_JUNE_01/Q01_a.webp',
      schemeAsset: 'assets/cs/OCR_H446_2025_JUNE_01/Q01_a_scheme.webp',
      questionAssetSha256: '3494348118114224355a86fb7a0fb203b7adf30171d6385477d22ea1c1292e46',
      schemeAssetSha256: '27255dc8ef9ef4d8e41fce4b6fbdce3d829dc11c5c38db22c50d48e6e80b1133',
      schemeScope: 'part',
      schemeCheck: 'manually_verified',
    },
  },
  {
    questionId: 'EDX_9MA0_2025_JUNE_32_Q01_U01',
    partId: '(a)',
    board: 'Pearson Edexcel',
    qualification: 'A-level Mathematics (9MA0)',
    paper: 'June 2025 · A-Level Mechanics 32 · Question 1(a)',
    series: 'June 2025',
    revision: '82b851f5530a7ce864ff833a4db4d84ebb366fcfd71207e8523627d43cf738e5:92d9796a2e5f0dda73f28d56ac6fa02b77b2f377a7adb402f7347fc4a13d2ff5',
    maxMarks: 2,
    question: 'A car moves in a straight line with constant acceleration 2 m/s². Its speed is 15 m/s in the direction of the acceleration when it passes the signpost. Find its speed 4 s later.',
    rules: 'Award M1 for v = u + at or any complete method forming an equation in v only. Condone sign errors. If v = u + at is used with 15 on the left as final velocity, award M1 A0. Award M0 for a clearly incorrect constant-acceleration formula or u = 0. Award A1 for 23 m/s, positive, with no later contradictory answer. A final 23 with no visible working scores both marks.',
    points: [
      { id: 'M1', marks: 1, criterion: 'Uses a complete method to form an equation for the speed.' },
      { id: 'A1', marks: 1, criterion: 'Final speed 23 m/s.' },
    ],
    requiresAnswerImage: false,
    source: {
      questionPdfUrl: 'https://qualifications.pearson.com/content/dam/pdf/A-Level/Mathematics/2017/Exam-materials/9ma0-32-que-20250620.pdf',
      markSchemePdfUrl: 'https://qualifications.pearson.com/content/dam/pdf/A-Level/Mathematics/2017/Exam-materials/9ma0-32-rms-20250814.pdf',
      questionSourceSha256: '82b851f5530a7ce864ff833a4db4d84ebb366fcfd71207e8523627d43cf738e5',
      schemeSourceSha256: '92d9796a2e5f0dda73f28d56ac6fa02b77b2f377a7adb402f7347fc4a13d2ff5',
      questionAsset: 'assets/maths/EDX_9MA0_2025_JUNE_32/Q01_U01.webp',
      schemeAsset: 'assets/maths/EDX_9MA0_2025_JUNE_32/Q01_U01_scheme.webp',
      questionAssetSha256: '407d07736a4589e64c79d60a3fd372e6ec5549b1b8a42fccf9692f050e92dc36',
      schemeAssetSha256: '6dade871e0db976b08878997b78501254b5ece678edbcfc39246c59c354e0866',
      contextAsset: 'assets/maths/EDX_9MA0_2025_JUNE_32/Q01_U01_context.webp',
      contextAssetSha256: 'ca22c22d0efe607965bc5ed8439c50b93b3d535edfb8e823c158dbb64b13370b',
      schemeScope: 'part',
      schemeCheck: 'verified',
    },
  },
  {
    questionId: 'EDX_9MA0_2025_JUNE_32_Q04_U01',
    partId: '(a)–(b)',
    board: 'Pearson Edexcel',
    qualification: 'A-level Mathematics (9MA0)',
    paper: 'June 2025 · A-Level Mechanics 32 · Question 4(a)–(b)',
    series: 'June 2025',
    revision: '82b851f5530a7ce864ff833a4db4d84ebb366fcfd71207e8523627d43cf738e5:92d9796a2e5f0dda73f28d56ac6fa02b77b2f377a7adb402f7347fc4a13d2ff5',
    maxMarks: 3,
    question: 'At time t > 0 seconds the position vector of P relative to O is r = 4t^(3/2)i − t²j metres. (a) Find the position vector of P at t = 4. (b) Find the exact distance of P from O at t = 4.',
    rules: 'Score both parts. Award B1 only for 32i − 16j or correct column vector with brackets. Award M1 for using Pythagoras on the components of their position vector (an unsimplified square root suffices); follow through from part (a). Award A1 for 16√5 m or an equivalent exact surd from the correct components. Ignore subsequent working after a correct exact distance.',
    points: [
      { id: 'B1', marks: 1, criterion: 'Part (a) gives the correct position vector in proper vector notation.' },
      { id: 'M1', marks: 1, criterion: 'Part (b) finds the magnitude of their vector using Pythagoras.' },
      { id: 'A1', marks: 1, criterion: 'Part (b) gives the exact distance 16√5 m or an equivalent surd.' },
    ],
    requiresAnswerImage: false,
    source: {
      questionPdfUrl: 'https://qualifications.pearson.com/content/dam/pdf/A-Level/Mathematics/2017/Exam-materials/9ma0-32-que-20250620.pdf',
      markSchemePdfUrl: 'https://qualifications.pearson.com/content/dam/pdf/A-Level/Mathematics/2017/Exam-materials/9ma0-32-rms-20250814.pdf',
      questionSourceSha256: '82b851f5530a7ce864ff833a4db4d84ebb366fcfd71207e8523627d43cf738e5',
      schemeSourceSha256: '92d9796a2e5f0dda73f28d56ac6fa02b77b2f377a7adb402f7347fc4a13d2ff5',
      questionAsset: 'assets/maths/EDX_9MA0_2025_JUNE_32/Q04_U01.webp',
      schemeAsset: 'assets/maths/EDX_9MA0_2025_JUNE_32/Q04_U01_scheme.webp',
      questionAssetSha256: 'acf979705f10270f065f8d45d7ecf64be70cddbe44ff048af11aa40a30b3aece',
      schemeAssetSha256: 'e32ec70dbbd622eeb6744adffd88f1af0c4321ef4ffca122b9adcedbbbebac5b',
      contextAsset: 'assets/maths/EDX_9MA0_2025_JUNE_32/Q04_U01_context.webp',
      contextAssetSha256: '2bbf0974aa190f90953d7dace175f70e0a1be283e0d42db745db3bd1af4878b8',
      schemeScope: 'part',
      schemeCheck: 'verified',
    },
  },
];

const evidenceById = new Map(records.map((entry) => [entry.questionId, entry]));

/** Return trusted evidence only for an exact allowlisted canonical question/part. */
export function resolveEvidence(questionId: string, partId: string | null): Evidence | null {
  if (typeof questionId !== 'string' || !questionId || (partId !== null && typeof partId !== 'string')) return null;
  const entry = evidenceById.get(questionId);
  if (!entry) return null;
  if (partId !== null && partId !== entry.partId && partId !== entry.questionId) return null;
  return entry;
}

/** Read-only fixture export for calibration and canonical catalogue tests. */
export const evidenceFixtures: readonly Evidence[] = records;

/** Independently worked calibration cases for catalogue/rubric checks; not model outputs. */
export const calibrationFixtures = [
  {
    questionId: 'EDX_9MA0_2025_JUNE_32_Q01_U01',
    cases: [
      { id: 'correct', answer: 'v = 15 + 2 × 4 = 23 m/s.', awardedPointIds: ['M1', 'A1'], expectedMarks: 2 },
      { id: 'partial', answer: 'v = 15 + 2 × 4 = 22 m/s.', awardedPointIds: ['M1'], expectedMarks: 1 },
      { id: 'incorrect', answer: 'v = 0 + 2 × 4 = 8 m/s.', awardedPointIds: [], expectedMarks: 0 },
    ],
  },
  {
    questionId: 'EDX_9MA0_2025_JUNE_32_Q04_U01',
    cases: [
      { id: 'correct', answer: '(a) 32i − 16j. (b) √(32² + (−16)²) = 16√5 m.', awardedPointIds: ['B1', 'M1', 'A1'], expectedMarks: 3 },
      { id: 'partial', answer: '(a) 32i − 16j. (b) √(32² + (−16)²) = 35.8 m.', awardedPointIds: ['B1', 'M1'], expectedMarks: 2 },
      { id: 'incorrect', answer: '(a) 16i. (b) 4 m.', awardedPointIds: [], expectedMarks: 0 },
    ],
  },
  {
    questionId: 'EDX_9MA0_2018_JUNE_01_Q06_U01',
    cases: [
      { id: 'correct', answer: 'The gradient of PA is −1/2. Through (7,5): y−5=−1/2(x−7), so 2y+x=17.', awardedPointIds: ['M1', 'M1_2', 'A1'], expectedMarks: 3 },
      { id: 'partial', answer: 'The gradient of PA is −1/2.', awardedPointIds: ['M1'], expectedMarks: 1 },
      { id: 'incorrect', answer: 'The gradient of PA is 2, so PA is parallel to the tangent.', awardedPointIds: [], expectedMarks: 0 },
    ],
  },
  {
    questionId: 'EDX_9MA0_2025_JUNE_01_Q01_U01',
    cases: [
      { id: 'correct', answer: '(4, -4)', awardedPointIds: ['B1'], expectedMarks: 1 },
      { id: 'equivalent', answer: 'x=4 and y=−4', awardedPointIds: ['B1'], expectedMarks: 1 },
      { id: 'incorrect', answer: '(8, -4)', awardedPointIds: [], expectedMarks: 0 },
    ],
  },
  {
    questionId: 'EDX_9FM0_2025_JUNE_P1_Q01_U01',
    cases: [
      { id: 'correct', answer: 'det(M)=6a−6a²+12=0. So a²−a−2=(a−2)(a+1)=0. Therefore a=−1 or 2.', awardedPointIds: ['M1', 'dM1', 'A1'], expectedMarks: 3 },
      { id: 'partial', answer: 'det(M)=3(3a−a)−6(a²−2)=0.', awardedPointIds: ['M1'], expectedMarks: 1 },
      { id: 'incorrect', answer: 'a=0, 2', awardedPointIds: [], expectedMarks: 0 },
    ],
  },
  {
    questionId: 'EDX_9BN0_2025_JUNE_01_Q01_U01',
    cases: [
      { id: 'correct', answer: 'Body temperature falls; rigor mortis stiffens muscles; autolysis breaks the body down using its own enzymes.', awardedPointIds: ['P1', 'P2', 'P3'], expectedMarks: 3 },
      { id: 'partial', answer: 'The body cools.', awardedPointIds: ['P1'], expectedMarks: 1 },
      { id: 'third-category-alternatives', answer: 'Autolysis occurs, the body bloats, pH falls, and the skin becomes discoloured.', awardedPointIds: ['P3'], expectedMarks: 1 },
      { id: 'incorrect', answer: 'The muscles contract.', awardedPointIds: [], expectedMarks: 0 },
    ],
  },
  {
    questionId: 'EDX_9PH0_2025_JUNE_01_Q11_U01',
    cases: [
      { id: 'correct', answerImageDescription: 'Current stays at zero for negative and small positive potential difference, then rises steeply at positive potential difference.', awardedPointIds: ['P1', 'P2'], expectedMarks: 2 },
      { id: 'partial', answerImageDescription: 'Current is zero at negative potential difference, then rises steeply immediately at zero.', awardedPointIds: ['P1'], expectedMarks: 1 },
      { id: 'incorrect', answerImageDescription: 'A straight line through the origin with constant positive gradient.', awardedPointIds: [], expectedMarks: 0 },
    ],
  },
  {
    questionId: 'OCR_H432_2025_JUNE_01_Q01_W',
    cases: [
      { id: 'correct', answer: 'C', awardedPointIds: ['P1'], expectedMarks: 1 },
      { id: 'incorrect', answer: 'B', awardedPointIds: [], expectedMarks: 0 },
    ],
  },
  {
    questionId: 'OCR_H446_2025_JUNE_01_Q01_a',
    cases: [
      { id: 'correct', answer: 'Data bus carries data/instructions between CPU and memory. Address bus carries the memory location. Control bus carries signals that coordinate CPU operations.', awardedPointIds: ['P1', 'P2', 'P3'], expectedMarks: 3 },
      { id: 'partial', answer: 'Data bus carries data between CPU and memory.', awardedPointIds: ['P1'], expectedMarks: 1 },
      { id: 'incorrect', answer: 'Address bus carries data and data bus selects the memory location.', awardedPointIds: [], expectedMarks: 0 },
    ],
  },
] as const;

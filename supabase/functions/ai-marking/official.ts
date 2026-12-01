// Resolve published PPP packs by canonical question ID. The client supplies no
// asset paths, assessment text, mark scheme or mark totals.
const banks = [
  ['EDX', 'maths', 'EDX_ALEVEL_MATH_9MA0', '9MA0', '8MA0'],
  ['EDX', 'fmaths', 'EDX_ALEVEL_FMATH_9FM0', '9FM0', '8FM0'],
  ['EDX', 'biology', 'EDX_ALEVEL_BIOL_9BN0', '9BN0', '8BN0'],
  ['EDX', 'physics', 'EDX_ALEVEL_PHYS_9PH0', '9PH0', '8PH0'],
  ['OCR', 'chem', 'OCR_ALEVEL_CHEM_H432', 'H432', 'H032'],
  ['OCR', 'cs', 'OCR_ALEVEL_CS_H446', 'H446', 'H046'],
  ['AQA', 'aqamaths', 'AQA_ALEVEL_MATH_7357', '7357'],
  ['AQA', 'aqabiology', 'AQA_ALEVEL_BIO_7402', '7402'],
  ['AQA', 'aqachem', 'AQA_ALEVEL_CHEM_7405', '7405'],
  ['AQA', 'aqaphysics', 'AQA_ALEVEL_PHYS_7408', '7408'],
  ['AQA', 'aqacs', 'AQA_ALEVEL_CS_7517', '7517'],
  ['OCR', 'ocrbiology', 'OCR_ALEVEL_BIO_H420', 'H420'],
  ['OCR', 'ocrphysics', 'OCR_ALEVEL_PHYS_H556', 'H556'],
  ['OCR', 'ocrfmaths', 'OCR_ALEVEL_FMATH_H645', 'H645'],
] as const;

const humanitiesBanks = [
  ['EDX', 'history', 'EDX_ALEVEL_HIST_9HI0', '9HI0'],
  ['AQA', 'psychology', 'AQA_ALEVEL_PSYCH_7182', '7182', '7181'],
  ['AQA', 'sociology', 'AQA_ALEVEL_SOC_7192', '7192', '7191'],
  ['AQA', 'politics', 'AQA_ALEVEL_POL_7152', '7152'],
  ['AQA', 'geography', 'AQA_ALEVEL_GEOG_7037', '7037', '7036'],
] as const;

type Bank = { slug: string; subject: string; code: string; level: 'AS' | 'A-Level' | 'Level 3'; humanities: boolean };
const officialBanks = new Map<string, Bank>();
function registerBanks(rows: readonly (readonly [string, string, string, string, string?])[], humanities: boolean) {
  for (const [board, slug, subject, aLevel, asLevel] of rows) {
    officialBanks.set(`${board}_${aLevel}`, { slug, subject, code: aLevel, level: 'A-Level', humanities });
    if (asLevel) officialBanks.set(`${board}_${asLevel}`, { slug, subject, code: asLevel, level: 'AS', humanities });
  }
}
registerBanks(banks, false);
registerBanks(humanitiesBanks, true);
officialBanks.set('OCR_CTECBUS', {
  slug: 'ctecbus', subject: 'OCR_L3_BUS_CTEC', code: 'Cambridge Technical', level: 'Level 3', humanities: true,
});
export const officialQualifications = [...officialBanks.values()].map(({ code }) => code);

type Reference = { role: string; name: string };
type Question = {
  question_id: string;
  paper_id: string;
  subject_id: string;
  level: string;
  qualification_code: string;
  source_type: string;
  marks: number;
  question_number: string;
  part_label?: string;
  scheme_scope?: string;
  scheme_part?: string;
  extended_response?: boolean;
  content?: { question_image_url?: string; mark_scheme_image_url?: string };
  context?: {
    full_question_image_url?: string;
    stem_image_url?: string;
    lead_in_image_url?: string;
    erratum_image_url?: string;
    shared_stem_html?: string;
    booklet_image_url?: string;
    intros?: { image_url?: string }[];
    figures?: { image_url?: string }[];
    article?: { page_image_urls?: string[] };
  };
  provenance?: { review_status?: string; question_source_sha256?: string; scheme_source_sha256?: string; scheme_levels_regions?: unknown[] };
};

export type OfficialQuestion = {
  questionId: string;
  partId: string;
  maxMarks: number;
  revision: string;
  requiresAnswerImage: false;
  stem: string;
  label: string;
  scope: string;
  references: Reference[];
  bundleUrl: string;
  humanitiesRubric?: 'levels' | 'scheme';
};

const site = 'https://purepastpapers.com';
const canonicalId = /^(([A-Z]+_[A-Z0-9]+)_[A-Z0-9_]+)_Q\d[A-Za-z0-9_]*$/;

async function publishedJson(url: string, fetcher: typeof fetch, limit: number): Promise<unknown> {
  const response = await fetcher(url, { redirect: 'error', signal: AbortSignal.timeout(6500) });
  if (response.status === 404) return null;
  if (!response.ok) throw new Error('Could not load official evidence');
  const reader = response.body?.getReader();
  if (!reader) throw new Error('Missing official evidence');
  const decoder = new TextDecoder('utf-8', { fatal: true });
  const chunks = [];
  let size = 0;
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    size += value.byteLength;
    if (size > limit) {
      await reader.cancel();
      throw new Error('Official evidence exceeds size limit');
    }
    chunks.push(decoder.decode(value, { stream: true }));
  }
  chunks.push(decoder.decode());
  return JSON.parse(chunks.join(''));
}

export async function resolveOfficialQuestion(id: string, partId: string | null, fetcher: typeof fetch): Promise<OfficialQuestion | null> {
  const match = canonicalId.exec(id);
  if (!match) return null;
  const [, paper, key] = match;
  const bank = officialBanks.get(key);
  if (!bank) return null;
  const { slug, code, subject, level, humanities } = bank;
  const pack = await publishedJson(`${site}/data/packs/${slug}/${paper}.json`, fetcher, 8_000_000) as { questions?: Question[] } | null;
  const q = pack?.questions?.find(question => question.question_id === id);
  if (!q || q.paper_id !== paper || q.subject_id !== subject || q.level !== level || q.qualification_code !== code ||
      q.source_type !== 'real_past_paper' || q.provenance?.review_status !== 'model_reviewed' ||
      !Number.isSafeInteger(q.marks) || q.marks < 1 || q.marks > 60 ||
      (partId !== null && partId !== id && partId !== q.part_label)) return null;
  const prefix = `assets/${slug}/${paper}/`;
  const asset = (path?: string) => {
    if (typeof path !== 'string' || !path.startsWith(prefix)) return null;
    const name = path.slice(prefix.length);
    return /^[A-Za-z0-9_-]+\.webp$/.test(name) ? name : null;
  };
  const questionAsset = asset(q.content?.question_image_url);
  const schemeAsset = asset(q.content?.mark_scheme_image_url);
  if (!questionAsset || !schemeAsset) return null;
  const context = q.context;
  const contextPaths = [
    context?.full_question_image_url,
    context?.stem_image_url,
    context?.lead_in_image_url,
    context?.erratum_image_url,
    context?.booklet_image_url,
    ...(context?.intros || []).map(item => item.image_url),
    ...(context?.figures || []).map(item => item.image_url),
    ...(context?.article?.page_image_urls || []),
  ].filter(Boolean);
  const references: Reference[] = [];
  for (const path of contextPaths) {
    const name = asset(path);
    if (!name) return null;
    if (name !== questionAsset && name !== schemeAsset && !references.some(reference => reference.name === name)) {
      references.push({ role: 'Official question context or resource (unscored)', name });
    }
  }
  references.push({ role: 'Selected question crop (only this unit is scored)', name: questionAsset });
  references.push({ role: 'Official marking scheme', name: schemeAsset });
  // Geography's 6-mark evidence and fieldwork tasks use level descriptors too.
  const hasLevels = q.extended_response || q.provenance.scheme_levels_regions?.length || (slug === 'geography' && q.marks >= 6);
  return {
    questionId: id, partId: q.part_label || id, maxMarks: q.marks,
    revision: `${q.provenance.question_source_sha256}:${q.provenance.scheme_source_sha256}`,
    requiresAnswerImage: false,
    stem: String(context?.shared_stem_html || '').replace(/<[^>]*>/g, ' ').slice(0, 3500),
    label: `Question ${q.question_number}${q.part_label ? `, part ${q.part_label}` : ''}`,
    scope: [q.scheme_scope, q.scheme_part].filter(Boolean).join(' '),
    ...(humanities ? { humanitiesRubric: hasLevels ? 'levels' : 'scheme' } : {}),
    references, bundleUrl: `${site}/data/${slug}-assets/${paper}.json`,
  };
}

export async function loadOfficialImages(question: OfficialQuestion, fetcher: typeof fetch) {
  const bundle = await publishedJson(question.bundleUrl, fetcher, 12_000_000) as { assets?: Record<string, { base64?: string }> } | null;
  const images = [];
  let size = 0;
  for (const { role, name } of question.references) {
    const value = bundle?.assets?.[name]?.base64;
    if (!value || value.length > 2_000_000 || !/^UklGR[A-Za-z0-9+/]+={0,2}$/.test(value)) return null;
    size += value.length;
    if (size > 6_500_000) return null;
    images.push({ role, dataUrl: `data:image/webp;base64,${value}` });
  }
  return images;
}

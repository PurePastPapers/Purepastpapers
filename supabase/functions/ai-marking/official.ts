import { publishedJson } from './official-cache.ts';
import catalogue from './catalogue.json' with { type: 'json' };
import { aiMarkingCandidate, isCombinedWholeQuestion, reviewedOfficialCrops, reviewedFoodPrompt } from '../../../js/data/ai-marking-evidence.js';
import { batteryChargeQuestionId, batteryEnergyQuestionId, motorResistanceQuestionId } from '../../../js/data/ai-marking-follow-through.js';
const papers = new Map(catalogue.flatMap(bank => bank.papers.map(paper => [paper, bank] as const)));
export const officialQualifications = [...new Set(catalogue.map(bank => bank.code))];
export const officialRoutes = [...new Set(catalogue.map(({subject, level, code}) => JSON.stringify([subject, level, code])))];

type Reference = { role: string; name: string; bundleUrl: string; sha256?: string };
type Pack = { questions?: Question[] };
type Question = {
  question_id: string;
  parent_question_id?: string;
  depends_on_question_ids?: string[];
  paper_id: string;
  subject_id: string;
  level: string;
  qualification_code: string;
  source_type: string;
  response_type?: string;
  marks: number;
  question_number: string;
  part_label?: string;
  scheme_scope?: string;
  scheme_part?: string;
  extended_response?: boolean;
  content?: { question_image_url?: string; mark_scheme_image_url?: string; question_html?: string };
  context?: {
    required_stimulus_unavailable?: string;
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
  provenance?: { review_status?: string; question_source_sha256?: string; scheme_source_sha256?: string; question_paper_sha256?: string; mark_scheme_sha256?: string; scheme_levels_regions?: unknown[] };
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
  humanitiesRubric?: 'levels' | 'scheme';
};

const physicsCalculationReview: Record<string, { label: string; question: string; scheme: string; assets: Record<string, string> }> = {
  [batteryChargeQuestionId]: {
    label: '(a)(ii)',
    question: '51638563032d4b642c597ac30d9b54c6846f3174baa25f345c4d558042ba7d06',
    scheme: '8c8545e2261c754416108e50e7969081586442abd487ced947bcbbe61f3eac94',
    assets: {
      'Q14_U01.webp': '93fe0e13262fec757fc06e701d937e8bff16f7640cd62278efad2a428db6ec2c',
      'Q14_U02_context.webp': '52c522fba9a105cded02aabc14dbe9d7a26e943893585843cdf222569d462529',
      'Q14_U02.webp': 'e97e20230a73d9163646dd261c84857bae30ed291a0ba803a41cf333f0fefb3b',
      'Q14_U02_scheme.webp': 'bf4f6abda14e98ba2fc204e3940c666066f20871c22a6f96d6bed05faf6c4a89',
    },
  },
  [motorResistanceQuestionId]: {
    label: '(b)',
    question: '5d4ac385a159242c655a256f6c70c29c42073b5b45d38349f6f7a7fb59fbfdad',
    scheme: 'a53197c2cd26898b3b79106ddb4fe3af4be6c21556dcacb2c4d342f3f8810812',
    assets: {
      'Q11_U02.webp': 'c30bddd33b07fa7a1b5446d5ea43514bbcff78b07da75e1d0701b4eccd83704e',
      'Q11_U02_scheme.webp': '25a3dcec1326632ba1883062952b8c5974d8eeb6c895d3eb3fdfa899829437b7',
    },
  },
};

const site = 'https://purepastpapers.com';
const canonicalId = /^([A-Z]+_[A-Z0-9]+_[A-Z0-9_]+)_Q\d[A-Za-z0-9_]*$/;

export async function resolveOfficialQuestion(id: string, partId: string | null, fetcher: typeof fetch): Promise<OfficialQuestion | null> {
  const match = canonicalId.exec(id);
  if (!match) return null;
  const [, paper] = match;
  const bank = papers.get(paper);
  if (!bank) return null;
  const { slug, code, subject, level, humanities } = bank;
  const files = [`${slug}/${paper}.json`];
  if ('overlay' in bank && bank.overlay) files.push(String(bank.overlay));
  const packs = await Promise.all(files.map(file => publishedJson(`${site}/data/packs/${file}`, fetcher, 8_000_000)));
  if (packs.some(pack => !pack)) return null;
  const ordered = mergePaperQuestions(paper, packs.map(pack => (pack as Pack).questions || []));
  const q = ordered.find(question => question.question_id === id);
  if (!q || q.paper_id !== paper || q.subject_id !== subject || q.level !== level || q.qualification_code !== code ||
      (partId !== null && partId !== id && partId !== q.part_label)) return null;
  return resolvePackQuestion(q, ordered, slug, humanities);
}

// Match the browser's pack precedence for replacements with the same ID.
export function mergePaperQuestions(paper: string, packs: Question[][]) {
  const questions = new Map<string, Question>();
  for (const pack of packs) {
    for (const q of pack) {
      if (q.paper_id === paper) questions.set(q.question_id, q);
    }
  }
  return [...questions.values()];
}

export function resolvePackQuestion(q: Question, ordered: Question[], slug: string, humanities: boolean): OfficialQuestion | null {
  if (!aiMarkingCandidate(q) || !q.provenance || canonicalId.exec(q.question_id)?.[1] !== q.paper_id) return null;
  if (isCombinedWholeQuestion(q) && ordered.some(other =>
    other.question_id !== q.question_id && other.parent_question_id === q.parent_question_id)) return null;
  const { question_id: id, paper_id: paper, subject_id: subject } = q;
  const asset = (path?: string, scheme = false) => {
    const [, bucket, assetPaper, name] = /^assets\/([a-z0-9-]+)\/([A-Z0-9_]+)\/([A-Za-z0-9_-]+\.webp)$/.exec(path || '') || [];
    const separatePEScheme = scheme && slug === 'jpe' && subject === 'OCR_GCSE_PE_J587'
      && bucket === (q.scheme_scope === 'part' ? 'jpepartscheme' : 'jpescheme');
    const separateFoodScheme = scheme && slug === 'gcsefood' && subject === 'EDUQAS_GCSE_FOOD_C560P1'
      && bucket === 'foodscheme';
    if (assetPaper !== paper || (bucket !== slug && !separatePEScheme && !separateFoodScheme)) return null;
    return { name, bundleUrl: `${site}/data/${bucket}-assets/${paper}.json` };
  };
  const questionAsset = asset(q.content?.question_image_url);
  const schemeAsset = asset(q.content?.mark_scheme_image_url, true);
  const questionText = !q.content?.question_image_url ? reviewedFoodPrompt(q) : '';
  if ((!questionAsset && !questionText) || !schemeAsset) return null;
  const needed = new Set<string>();
  function collect(item: Question): boolean {
    for (const id of item.depends_on_question_ids || []) {
      const earlier = ordered.findIndex(candidate => candidate.question_id === id);
      if (earlier < 0 || earlier >= ordered.indexOf(item)) return false;
      const prerequisite = ordered[earlier];
      if (prerequisite.paper_id !== paper || prerequisite.subject_id !== subject ||
          prerequisite.context?.required_stimulus_unavailable || !asset(prerequisite.content?.question_image_url)) return false;
      if (!needed.has(id)) {
        needed.add(id);
        if (!collect(prerequisite)) return false;
      }
    }
    return true;
  }
  if (!collect(q)) return null;
  const context = q.context;
  const battery = id === batteryChargeQuestionId;
  const calculationReview = physicsCalculationReview[id];
  if (calculationReview && (q.marks !== 2 || q.part_label !== calculationReview.label || q.scheme_scope !== 'part' ||
      q.provenance.question_source_sha256 !== calculationReview.question || q.provenance.scheme_source_sha256 !== calculationReview.scheme)) return null;
  if (battery && (needed.size !== 1 || !needed.has(batteryEnergyQuestionId) || !context?.stem_image_url)) return null;
  if (id === motorResistanceQuestionId && needed.size) return null;
  const contextPathsOf = (context: Question['context'], includeFull = true) => [
    includeFull ? context?.full_question_image_url : undefined,
    context?.stem_image_url,
    context?.lead_in_image_url,
    context?.erratum_image_url,
    context?.booklet_image_url,
    ...(context?.intros || []).map(item => item.image_url),
    ...(context?.figures || []).map(item => item.image_url),
    ...(context?.article?.page_image_urls || []),
  ].filter(Boolean);
  const contextPaths = battery ? [
    ordered.find(item => item.question_id === batteryEnergyQuestionId)!.content!.question_image_url,
    context!.stem_image_url,
  ] : calculationReview ? [] : [
    ...ordered.filter(item => needed.has(item.question_id))
      .flatMap(item => [item.content?.question_image_url, ...contextPathsOf(item.context)]),
    // Reviewed 7367 parts use their pinned unscored stem. The full parent is a
    // display aid and contains other scored prompts.
    ...contextPathsOf(context, subject !== 'AQA_ALEVEL_FMATH_7367' || !q.part_label),
  ];
  const references: Reference[] = [];
  for (const path of contextPaths) {
    const contextAsset = asset(path);
    if (!contextAsset) return null;
    if (contextAsset.name !== questionAsset?.name && contextAsset.name !== schemeAsset.name && !references.some(reference => reference.name === contextAsset.name)) {
      references.push({ role: 'Official question context or resource (unscored)', ...contextAsset });
    }
  }
  if (questionAsset) references.push({ role: 'Selected question crop (only this unit is scored)', ...questionAsset });
  references.push({ role: 'Official marking scheme', ...schemeAsset });
  const reviewedCrops = calculationReview?.assets || reviewedOfficialCrops(q);
  if (reviewedCrops) {
    if (Object.keys(reviewedCrops).length !== references.length) return null;
    for (const reference of references) {
      if (!Object.hasOwn(reviewedCrops, reference.name)) return null;
      reference.sha256 = reviewedCrops[reference.name];
    }
  }
  // Geography's 6-mark evidence and fieldwork tasks use level descriptors too.
  const revision = subject === 'AQA_GCSE_FMATH_8365'
    ? `${q.provenance.question_paper_sha256}:${q.provenance.mark_scheme_sha256}`
    : `${q.provenance.question_source_sha256}:${q.provenance.scheme_source_sha256}`;
  const hasLevels = q.extended_response || q.provenance.scheme_levels_regions?.length || (slug === 'geography' && q.marks >= 6);
  return {
    questionId: id, partId: q.part_label || id, maxMarks: q.marks,
    revision,
    requiresAnswerImage: false,
    stem: [String(context?.shared_stem_html || '').replace(/<[^>]*>/g, ' '), questionText].join(' ').trim().slice(0, 3500),
    label: `Question ${q.question_number}${q.part_label ? `, part ${q.part_label}` : ''}`,
    scope: [q.scheme_scope, q.scheme_part].filter(Boolean).join(' '),
    ...(humanities ? { humanitiesRubric: hasLevels ? 'levels' : 'scheme' } : {}),
    references,
  };
}

export async function loadOfficialImages(question: OfficialQuestion, fetcher: typeof fetch) {
  type Bundle = { assets?: Record<string, { base64?: string }> } | null;
  // Read each distinct public bundle once, in parallel. Keep the original evidence
  // order and validate every asset before any of it is sent for marking.
  const urls = [...new Set(question.references.map(reference => reference.bundleUrl))];
  const bundles = new Map(await Promise.all(urls.map(async url =>
    [url, await publishedJson(url, fetcher, 12_000_000) as Bundle] as const)));
  const images = [];
  let size = 0;
  for (const { role, name, bundleUrl, sha256 } of question.references) {
    const value = bundles.get(bundleUrl)?.assets?.[name]?.base64;
    if (!value || value.length > 2_000_000 || !/^UklGR[A-Za-z0-9+/]+={0,2}$/.test(value)) return null;
    size += value.length;
    if (size > 6_500_000) return null;
    if (sha256) {
      const bytes = Uint8Array.from(atob(value), character => character.charCodeAt(0));
      const digest = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes));
      const hex = Array.from(digest, byte => byte.toString(16).padStart(2, '0')).join('');
      if (hex !== sha256) return null;
    }
    images.push({ role, dataUrl: `data:image/webp;base64,${value}` });
  }
  return images;
}

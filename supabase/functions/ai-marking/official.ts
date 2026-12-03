import { publishedJson } from './official-cache.ts';
import catalogue from './catalogue.json' with { type: 'json' };
import { aiMarkingCandidate } from '../../../js/data/ai-marking-evidence.js';
const papers = new Map(catalogue.flatMap(bank => bank.papers.map(paper => [paper, bank] as const)));
export const officialQualifications = [...new Set(catalogue.map(bank => bank.code))];

type Reference = { role: string; name: string };
type Question = {
  question_id: string;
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
  content?: { question_image_url?: string; mark_scheme_image_url?: string };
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
const canonicalId = /^([A-Z]+_[A-Z0-9]+_[A-Z0-9_]+)_Q\d[A-Za-z0-9_]*$/;

export async function resolveOfficialQuestion(id: string, partId: string | null, fetcher: typeof fetch): Promise<OfficialQuestion | null> {
  const match = canonicalId.exec(id);
  if (!match) return null;
  const [, paper] = match;
  const bank = papers.get(paper);
  if (!bank) return null;
  const { slug, code, subject, level, humanities } = bank;
  const pack = await publishedJson(`${site}/data/packs/${slug}/${paper}.json`, fetcher, 8_000_000) as { questions?: Question[] } | null;
  const ordered = pack?.questions || [];
  const q = ordered.find(question => question.question_id === id);
  if (!q || q.paper_id !== paper || q.subject_id !== subject || q.level !== level || q.qualification_code !== code ||
      (partId !== null && partId !== id && partId !== q.part_label)) return null;
  return resolvePackQuestion(q, ordered, slug, humanities);
}

export function resolvePackQuestion(q: Question, ordered: Question[], slug: string, humanities: boolean): OfficialQuestion | null {
  if (!aiMarkingCandidate(q) || !q.provenance || canonicalId.exec(q.question_id)?.[1] !== q.paper_id) return null;
  const { question_id: id, paper_id: paper, subject_id: subject } = q;
  const prefix = `assets/${slug}/${paper}/`;
  const asset = (path?: string) => {
    if (typeof path !== 'string' || !path.startsWith(prefix)) return null;
    const name = path.slice(prefix.length);
    return /^[A-Za-z0-9_-]+\.webp$/.test(name) ? name : null;
  };
  const questionAsset = asset(q.content?.question_image_url);
  const schemeAsset = asset(q.content?.mark_scheme_image_url);
  if (!questionAsset || !schemeAsset) return null;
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
  const contextPathsOf = (context: Question['context']) => [
    context?.full_question_image_url,
    context?.stem_image_url,
    context?.lead_in_image_url,
    context?.erratum_image_url,
    context?.booklet_image_url,
    ...(context?.intros || []).map(item => item.image_url),
    ...(context?.figures || []).map(item => item.image_url),
    ...(context?.article?.page_image_urls || []),
  ].filter(Boolean);
  const contextPaths = [
    ...ordered.filter(item => needed.has(item.question_id))
      .flatMap(item => [item.content?.question_image_url, ...contextPathsOf(item.context)]),
    ...contextPathsOf(context),
  ];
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

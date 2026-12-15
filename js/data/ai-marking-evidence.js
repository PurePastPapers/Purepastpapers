import reviewedContext from './ai-marking-reviewed-context.js';
import chemistryReview from './ai-marking-chemistry-review.js';
import synergyReview from './ai-marking-synergy-review.js';
import gcseScienceReview from './ai-marking-gcse-science-review.js';
import gcseScienceArchiveReview from './ai-marking-gcse-science-archive-review.js';
import aqaFurtherMathsReview from './ai-marking-aqa-further-maths-review.js';
import aqaLevel2FurtherMathsReview from './ai-marking-aqa-level2-further-maths-review.js';
import aqaEnvironmentalScienceReview from './ai-marking-aqa-environmental-science-review.js';

const reviewedSciencePapers = { ...gcseScienceArchiveReview, ...gcseScienceReview, ...synergyReview };
const reviewedScienceBanks = {
  AQA_GCSE_COMBSCI_8465: { bank: 'aqasynergy', code: '8465' },
  AQA_GCSE_COMBSCI_8464: { bank: 'aqatrilogy', code: '8464' },
  AQA_GCSE_CHEM_8462: { bank: 'aqagcsechem', code: '8462' },
  AQA_GCSE_BIOL_8461: { bank: 'aqagcsebio', code: '8461' },
};

export const evidenceHolds = new Set([
  'AQA_7405_2019_JUNE_02_Q02_3', 'AQA_7405_2020_NOVEMBER_02_Q02_3',
  'AQA_7405_2023_JUNE_03_Q01_3', // scheme includes the next part
  'AQA_7357_2025_JUNE_01_Q09_U04', 'AQA_7408_2018_JUNE_3BA_Q01_3', // missing prerequisite
  'OCR_H645_2025_JUNE_Y436_Q01_U01', // missing answer-booklet axes
]);

// The new part crops restore the self-marking view. The former whole-question
// fallback was ineligible for provider marking. Preserve that boundary.
const selfMarkOnly = new Set([
  'EDX_9BN0_2018_JUNE_03_Q07_U10',
  'EDX_9BN0_2018_JUNE_03_Q07_U11',
  'EDX_9BN0_2018_JUNE_03_Q07_U12',
]);

// These staged specimen IDs need their own marking review before publication.
// Their content can be published independently of their access to the marker.
const stagedPearsonSpecimenHolds = new Set([
  'EDX_8MA0_SAMPLE_01_Q03_U02',
  'EDX_8MA0_SAMPLE_01_Q03_U03',
  'EDX_8MA0_SAMPLE_01_Q07_U02',
  'EDX_8MA0_SAMPLE_01_Q07_U03',
  'EDX_8MA0_SAMPLE_01_Q13_U02',
  'EDX_8MA0_SAMPLE_01_Q13_U03',
  'EDX_8MA0_SAMPLE_01_Q13_U04',
  'EDX_9MA0_SAMPLE_01_Q01_U02',
  'EDX_9MA0_SAMPLE_01_Q01_U03',
  'EDX_9MA0_SAMPLE_01_Q01_U04',
  'EDX_9MA0_SAMPLE_01_Q02_U02',
  'EDX_9MA0_SAMPLE_01_Q02_U03',
  'EDX_9MA0_SAMPLE_02_Q04_U02',
  'EDX_9MA0_SAMPLE_02_Q04_U03',
  'EDX_9MA0_SAMPLE_02_Q12_U02',
  'EDX_9MA0_SAMPLE_02_Q12_U03',
  'EDX_9MA0_SAMPLE_02_Q16_U02',
  'EDX_9MA0_SAMPLE_02_Q16_U03',
  'EDX_9MA0_SAMPLE_02_Q16_U04',
  'EDX_9MA0_SAMPLE_03_Q07_U02',
  'EDX_9MA0_SAMPLE_03_Q07_U03',
]);

// These exact Chemistry parts contain the necessary source information in the
// published question and scheme crops. The paper-wide data booklet is a link.
export function reviewedChemistryCrops(q) {
  if (q?.subject_id !== 'AQA_ALEVEL_CHEM_7405' || typeof q.question_id !== 'string') return null;
  const review = Object.hasOwn(chemistryReview, q.paper_id) ? chemistryReview[q.paper_id] : null;
  if (!review || !q.question_id.startsWith(q.paper_id + '_')) return null;
  const part = q.question_id.slice(q.paper_id.length + 1);
  if (!Object.hasOwn(review.parts, part)) return null;
  const resources = q.context?.official_resources;
  const crop = review.parts[part];
  if (q.provenance?.question_source_sha256 !== review.questionSource ||
      q.provenance?.scheme_source_sha256 !== review.schemeSource || q.marks !== crop.marks ||
      resources?.length !== 1 || resources[0].kind !== 'data_sheet' || resources[0].url !== review.dataSheet) return null;
  return crop.assets;
}

// Some published Eduqas Food questions have a complete written prompt in the
// pack and an official scheme crop in a separate bundle.
export function reviewedFoodPrompt(q) {
  if (q?.subject_id !== 'EDUQAS_GCSE_FOOD_C560P1' || q.scheme_scope !== 'part' ||
      !Number.isSafeInteger(q.provenance?.inline_scheme_source_page)) return '';
  const html = q.content?.question_html;
  if (typeof html !== 'string' || !html || html.length > 2500) return '';
  const text = html.replace(/<\/?(?:p|b|strong|em|i)>|<br\s*\/?>/gi, ' ').replace(/\s+/g, ' ').trim();
  // Paragraph-only questions are self-contained. Leave diagrams and tables in
  // the source view unless a complete question crop is available.
  return /[<>]|\b(?:figure|diagram|table|photograph|picture|shown|below|above|insert)\b/i.test(text) ? '' : text;
}

function hasReviewedSource(q) {
  if (q.provenance?.review_status === 'model_reviewed') return true;
  return q.subject_id === 'EDX_ALEVEL_SPAN_9SP0' &&
    q.provenance?.review_status === 'visually_reviewed' &&
    q.provenance.reviewer === 'Codex source-region visual review';
}

function verifiedContext(q) {
  const record = reviewedContext[q.question_id];
  if (!record || record.subject !== q.subject_id || q.marks !== record.marks ||
      record.questionSource !== q.provenance?.question_source_sha256 ||
      record.schemeSource !== q.provenance?.scheme_source_sha256) return null;
  if (record.partLabel && (q.paper_id !== record.paper || q.part_label !== record.partLabel ||
      q.scheme_question_number !== record.partLabel || q.scheme_scope !== 'part' ||
      q.content?.question_image_url !== record.questionPath || q.content?.mark_scheme_image_url !== record.schemePath ||
      q.depends_on_question_ids?.length ||
      JSON.stringify((q.context?.intros || []).map(item => item.image_url)) !== JSON.stringify(record.introPaths))) return null;
  if (record.requiredFigure && !(q.context?.figures || []).some(figure =>
    figure.image_url === record.requiredFigure && figure.source === 'question_paper')) return null;
  const links = q.context?.mark_scheme_resources || [];
  if (record.additionalSchemeLink &&
      (links.length !== 1 || links[0].url !== record.additionalSchemeLink)) return null;
  return record;
}

function scienceReview(q) {
  if (!Object.hasOwn(reviewedScienceBanks, q?.subject_id)) return null;
  const { bank, code } = reviewedScienceBanks[q.subject_id];
  if (typeof q.paper_id !== 'string' || !q.paper_id.startsWith(`AQA_${code}_`) ||
      !Object.hasOwn(reviewedSciencePapers, q.paper_id)) return null;
  const paper = reviewedSciencePapers[q.paper_id];
  if (!Object.hasOwn(paper.parts, q.question_id)) return null;
  return { bank, code, paper, part: paper.parts[q.question_id] };
}

function verifiedScienceCrops(q, review = scienceReview(q)) {
  if (!review) return null;
  const { bank, code, paper, part } = review;
  if (q.level !== 'GCSE' || q.qualification_code !== code || q.source_type !== 'real_past_paper' ||
      q.marks !== part.marks || q.scheme_scope !== 'part' || q.part_label !== part.label ||
      q.scheme_question_number !== part.label || q.question_number !== String(Number(part.label.split('.')[0])) ||
      q.depends_on_question_ids?.length || q.response_type ||
      q.provenance?.printed_tariffs?.length !== 1 || q.provenance.printed_tariffs[0] !== part.marks ||
      q.provenance.question_source_sha256 !== paper.questionSource ||
      q.provenance.scheme_source_sha256 !== paper.schemeSource) return null;
  const context = q.context || {};
  if (Object.keys(context).some(field => !['full_question_pdf_url', 'full_scheme_pdf_url',
    'official_scheme_required', 'stem_image_url'].includes(field))) return null;
  const base = `assets/${bank}/${q.paper_id}/`;
  const name = `Q${part.label.replace('.', '_')}`;
  const question = part.questionAsset ?? `${name}.webp`;
  const scheme = part.schemeAsset ?? `${name}_scheme.webp`;
  if (q.content?.question_image_url !== base + question || q.content?.mark_scheme_image_url !== base + scheme) return null;
  const stem = context.stem_image_url;
  if (stem != null && (typeof stem !== 'string' || !stem.startsWith(base) ||
      !/^CTX_[a-f0-9]+\.webp$/.test(stem.slice(base.length)))) return null;
  const names = stem ? [question, scheme, stem.slice(base.length)] : [question, scheme];
  return Object.keys(part.assets).length === names.length && names.every(asset => Object.hasOwn(part.assets, asset))
    ? part.assets : null;
}

function reviewedAqaFurtherMathsCrops(q) {
  if (q.board !== 'AQA' || q.level !== 'A-Level' || q.qualification_code !== '7367' ||
      q.is_official_sample || q.depends_on_question_ids?.length || q.response_type ||
      !/^AQA_7367_202[2-5]_JUNE_0[12]$/.test(q.paper_id) ||
      !/^[1-9][0-9]?$/.test(q.question_number) || q.scheme_question_number !== q.question_number) return null;
  const paper = aqaFurtherMathsReview[q.paper_id];
  const part = paper?.parts[q.question_id];
  if (!part || q.marks !== part.marks || q.provenance?.printed_tariffs?.length !== 1 ||
      q.provenance.printed_tariffs[0] !== part.marks ||
      q.provenance.question_source_sha256 !== paper.questionSource ||
      q.provenance.scheme_source_sha256 !== paper.schemeSource ||
      q.provenance.question_source_url !== paper.questionUrl ||
      q.provenance.scheme_source_url !== paper.schemeUrl) return null;

  const number = `Q${q.question_number.padStart(2, '0')}`;
  const parent = `${q.paper_id}_${number}`;
  const base = number + '_U01';
  const path = `assets/aqaalfmath/${q.paper_id}/`;
  if (q.question_id !== parent + '_U01' ||
      q.scheme_scope !== (part.partLabel ? 'part' : 'full_question') ||
      q.part_label !== part.partLabel || q.scheme_part !== part.partLabel ||
      q.parent_question_id !== (part.partLabel ? parent : undefined) ||
      q.content?.question_image_url !== path + base + '.webp' ||
      q.content?.mark_scheme_image_url !== path + base + '_scheme.webp') return null;

  const context = q.context || {};
  const resources = context.official_resources;
  if (Object.keys(context).some(field => !['official_resources', 'full_scheme_pdf_url',
    'official_scheme_required', 'full_question_image_url', 'stem_image_url'].includes(field)) ||
      resources?.length !== 1 || resources[0].kind !== 'question_pdf' ||
      resources[0].url !== paper.questionUrl || context.full_scheme_pdf_url !== paper.schemeUrl ||
      context.official_scheme_required !== true ||
      context.stem_image_url !== (part.stem ? path + part.stem : undefined) ||
      context.full_question_image_url !== (part.partLabel ? path + number + '_full.webp' : undefined)) return null;
  return part.assets;
}

function reviewedAqaEnvironmentalScienceCrops(q) {
  if (q.board !== 'AQA' || q.level !== 'A-Level' || q.qualification_code !== '7447' ||
      q.source_type !== 'real_past_paper' || q.is_official_sample || q.scheme_part ||
      q.depends_on_question_ids?.length || q.response_type || q.extended_response) return null;
  const paper = Object.hasOwn(aqaEnvironmentalScienceReview, q.paper_id)
    ? aqaEnvironmentalScienceReview[q.paper_id] : null;
  const part = paper && Object.hasOwn(paper.parts, q.question_id) ? paper.parts[q.question_id] : null;
  if (!part || q.marks !== part.marks || q.provenance?.printed_tariffs?.length !== 1 ||
      q.provenance.printed_tariffs[0] !== part.marks ||
      q.provenance.question_source_sha256 !== paper.questionSource ||
      q.provenance.scheme_source_sha256 !== paper.schemeSource ||
      q.provenance.question_source_url !== paper.questionUrl + '#page=' + part.questionPage ||
      q.provenance.scheme_source_url !== paper.schemeUrl + '#page=' + part.schemePage) return null;

  const parent = part.label.split('.')[0];
  const multipart = part.label !== parent;
  const base = `Q${part.label.replace('.', '_')}`;
  const path = `assets/aqaalenvsci/${q.paper_id}/`;
  if (q.scheme_question_number !== part.label || q.question_number !== String(Number(parent)) ||
      q.scheme_scope !== (multipart ? 'part' : 'full_question') ||
      q.part_label !== (multipart ? part.label : undefined) ||
      q.parent_question_id !== (multipart ? `${q.paper_id}_Q${parent}` : undefined) ||
      q.question_id !== `${q.paper_id}_${base}` ||
      q.content?.question_image_url !== path + base + '.webp' ||
      q.content?.mark_scheme_image_url !== path + base + '_scheme.webp') return null;

  const context = q.context || {};
  const resources = context.official_resources;
  if (Object.keys(context).some(field => !['official_resources', 'full_question_pdf_url', 'full_scheme_pdf_url',
    'official_scheme_required', 'stem_image_url'].includes(field)) ||
      resources?.length !== 1 || resources[0].kind !== 'question_pdf' ||
      resources[0].url !== q.provenance.question_source_url ||
      context.full_question_pdf_url !== q.provenance.question_source_url ||
      context.full_scheme_pdf_url !== paper.schemeUrl ||
      context.official_scheme_required !== true ||
      context.stem_image_url !== (part.stem ? path + part.stem : undefined)) return null;
  return part.assets;
}

function reviewedAqaLevel2FurtherMathsCrops(q) {
  const paper = aqaLevel2FurtherMathsReview[q.paper_id];
  const part = paper && Object.hasOwn(paper.parts, q.question_id) ? paper.parts[q.question_id] : null;
  const provenance = q.provenance;
  if (!part || q.board !== 'AQA' || q.level !== 'GCSE' || q.qualification_code !== '8365' ||
      q.is_official_sample || q.depends_on_question_ids?.length || q.response_type ||
      q.scheme_scope !== 'part' || q.scheme_part || q.marks !== part.marks || q.part_label !== part.label ||
      provenance?.extractor !== 'aqa-written-bank-v1' ||
      provenance.question_paper_sha256 !== paper.questionSource ||
      provenance.mark_scheme_sha256 !== paper.schemeSource) return null;

  const number = part.label.split('(')[0];
  const parent = `${q.paper_id}_Q${number.padStart(2, '0')}`;
  const [prompt, rubric] = Object.keys(part.assets);
  const prefix = `assets/aqagcsefmath/${q.paper_id}/`;
  if (q.question_number !== number || q.parent_question_id !== parent ||
      !q.question_id.startsWith(parent + '_P') ||
      q.content?.question_image_url !== prefix + prompt ||
      q.content?.mark_scheme_image_url !== prefix + rubric ||
      q.content.question_html || q.content.mark_scheme_html) return null;

  // The selected prompts contain all their source context. The recorded
  // paper-wide insert is retained for paper navigation and is unused here.
  const context = q.context || {};
  const resources = context.official_resources;
  if (paper.insert
    ? Object.keys(context).length !== 1 || !Array.isArray(resources) || resources.length !== 1 ||
      resources[0]?.label !== 'Insert' || resources[0].url !== paper.insert ||
      Object.keys(resources[0]).length !== 2
    : Object.keys(context).length !== 0) return null;

  return part.assets;
}

export function reviewedOfficialCrops(q) {
  if (q?.subject_id === 'AQA_GCSE_FMATH_8365') return reviewedAqaLevel2FurtherMathsCrops(q);
  if (q?.subject_id === 'AQA_ALEVEL_ENVSCI_7447') return reviewedAqaEnvironmentalScienceCrops(q);
  if (q?.subject_id === 'AQA_ALEVEL_FMATH_7367') return reviewedAqaFurtherMathsCrops(q);
  return verifiedContext(q)?.assets || reviewedChemistryCrops(q) || verifiedScienceCrops(q);
}

// Some papers deliberately keep every part as one scoring unit. Its display
// label lists subparts, but the published crops and tariff cover the entire item.
export function isCombinedWholeQuestion(q) {
  if (q.scheme_scope !== 'full_question' || q.provenance?.context_basis !== 'grouped_dependency') return false;
  const { original_parts: parts, original_tariff_indices: tariffs } = q.provenance;
  if (!Array.isArray(parts) || parts.length < 2 || !Array.isArray(tariffs) ||
      tariffs.length !== parts.length || !tariffs.every((index, position) => index === position) ||
      q.part_label !== parts.join('–') || q.scheme_question_number !== q.question_number) return false;
  const parent = `${q.paper_id}_Q${String(q.question_number).padStart(2, '0')}`;
  const crop = parent.slice(q.paper_id.length + 1);
  return q.parent_question_id === parent && q.question_id === `${parent}_U01` &&
    q.content?.question_image_url?.endsWith(`/${crop}_full.webp`) &&
    q.content?.mark_scheme_image_url?.endsWith(`/${crop}_scheme.webp`);
}

export function aiMarkingEvidenceGap(q) {
  if (evidenceHolds.has(q?.question_id)) return 'specific source defect';
  if (selfMarkOnly.has(q?.question_id)) return 'selected scheme reviewed for self-marking only';
  if (stagedPearsonSpecimenHolds.has(q?.question_id)) {
    return q.depends_on_question_ids?.length
      ? 'learner prerequisite answer unavailable for reviewed follow-through'
      : 'specimen provider use and rubric pending verification';
  }
  if (q?.source_type !== 'real_past_paper') return 'no official question source';
  if ((q.response_type && q.response_type !== 'source_code') || q.provenance?.recording_archive_sha256) {
    return 'non-written evidence or automatic credit';
  }
  if (q.context?.required_stimulus_unavailable) return 'required stimulus unavailable';
  if ((!q.content?.question_image_url && !reviewedFoodPrompt(q)) || !q.content?.mark_scheme_image_url) return 'question or scheme crop missing';
  if (q.scheme_scope !== 'part' && !isCombinedWholeQuestion(q) &&
      (q.part_label || !['question', 'whole_question', 'full_question'].includes(q.scheme_scope))) {
    return 'scheme scope does not establish the selected part';
  }
  const sourceReview = scienceReview(q);
  if (sourceReview && !verifiedScienceCrops(q, sourceReview)) return 'reviewed shared evidence missing or changed';
  const furtherMaths = q.subject_id === 'AQA_ALEVEL_FMATH_7367';
  const reviewedMaths = furtherMaths && reviewedAqaFurtherMathsCrops(q);
  if (furtherMaths && !reviewedMaths) {
    return q.depends_on_question_ids?.length
      ? 'learner prerequisite answer unavailable for reviewed follow-through'
      : 'Further Mathematics question evidence has not passed source replay';
  }
  const environmentalScience = q.subject_id === 'AQA_ALEVEL_ENVSCI_7447';
  const reviewedEnvironmentalScience = environmentalScience && reviewedAqaEnvironmentalScienceCrops(q);
  if (environmentalScience && !reviewedEnvironmentalScience) {
    return 'Environmental Science question evidence has not passed source replay';
  }
  const level2FurtherMaths = q.subject_id === 'AQA_GCSE_FMATH_8365';
  const reviewedLevel2 = level2FurtherMaths && reviewedAqaLevel2FurtherMathsCrops(q);
  if (level2FurtherMaths && !reviewedLevel2) {
    return 'Level 2 Further Mathematics question evidence has not passed source replay';
  }
  if ((!sourceReview && !reviewedMaths && !reviewedEnvironmentalScience && !reviewedLevel2 && !hasReviewedSource(q)) || q.provenance.scheme_fallback ||
      q.provenance.scheme_document_kind || q.provenance.part_scheme_tariff_discrepancy ||
      (!reviewedLevel2 && !['question_source_sha256', 'scheme_source_sha256']
        .every(key => /^[a-f0-9]{64}$/i.test(q.provenance[key]))) ||
      !Number.isSafeInteger(q.marks) || q.marks < 1 || q.marks > 60) {
    return 'source review, provenance or tariff incomplete';
  }
  const contextReview = Object.hasOwn(reviewedContext, q.question_id) ? verifiedContext(q) : null;
  if ((q.subject_id === 'AQA_GCSE_STATS_8382' || Object.hasOwn(reviewedContext, q.question_id)) && !contextReview) return 'reviewed shared evidence missing or changed';
  if ((q.context?.mark_scheme_resources?.length && !contextReview?.additionalSchemeLink) ||
      ((q.context?.official_resources || []).some(resource => resource.kind !== 'question_pdf') && !reviewedLevel2 && !reviewedChemistryCrops(q))) {
    return 'additional source or scheme resource needed';
  }
  return null;
}

export function aiMarkingCandidate(q) {
  return aiMarkingEvidenceGap(q) === null;
}

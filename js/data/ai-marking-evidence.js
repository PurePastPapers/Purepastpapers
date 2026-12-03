import chemistryReview from './ai-marking-chemistry-review.js';

export const evidenceHolds = new Set([
  'AQA_7405_2019_JUNE_02_Q02_3', 'AQA_7405_2020_NOVEMBER_02_Q02_3',
  'AQA_7405_2023_JUNE_03_Q01_3', // scheme includes the next part
  'AQA_7357_2025_JUNE_01_Q09_U04', 'AQA_7408_2018_JUNE_3BA_Q01_3', // missing prerequisite
  'OCR_H645_2025_JUNE_Y436_Q01_U01', // missing answer-booklet axes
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

export function aiMarkingEvidenceGap(q) {
  if (evidenceHolds.has(q?.question_id)) return 'specific source defect';
  if (q?.source_type !== 'real_past_paper') return 'no official question source';
  if ((q.response_type && q.response_type !== 'source_code') || q.provenance?.recording_archive_sha256) {
    return 'non-written evidence or automatic credit';
  }
  if (q.context?.required_stimulus_unavailable) return 'required stimulus unavailable';
  if (!q.content?.question_image_url || !q.content?.mark_scheme_image_url) return 'question or scheme crop missing';
  if (q.scheme_scope !== 'part' && (q.part_label || !['question', 'whole_question', 'full_question'].includes(q.scheme_scope))) {
    return 'scheme scope does not establish the selected part';
  }
  if (q.provenance?.review_status !== 'model_reviewed' || q.provenance.scheme_fallback ||
      q.provenance.scheme_document_kind || q.provenance.part_scheme_tariff_discrepancy ||
      !['question_source_sha256', 'scheme_source_sha256'].every(key => /^[a-f0-9]{64}$/i.test(q.provenance[key])) ||
      !Number.isSafeInteger(q.marks) || q.marks < 1 || q.marks > 60) {
    return 'source review, provenance or tariff incomplete';
  }
  if (q.context?.mark_scheme_resources?.length ||
      ((q.context?.official_resources || []).some(resource => resource.kind !== 'question_pdf') && !reviewedChemistryCrops(q))) {
    return 'additional source or scheme resource needed';
  }
  return null;
}

export function aiMarkingCandidate(q) {
  return aiMarkingEvidenceGap(q) === null;
}

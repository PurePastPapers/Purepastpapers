export const evidenceHolds = new Set([
  'AQA_7405_2019_JUNE_02_Q02_3', 'AQA_7405_2020_NOVEMBER_02_Q02_3',
  'AQA_7405_2023_JUNE_03_Q01_3', // scheme includes the next part
  'AQA_7357_2025_JUNE_01_Q09_U04', 'AQA_7408_2018_JUNE_3BA_Q01_3', // missing prerequisite
  'OCR_H645_2025_JUNE_Y436_Q01_U01', // missing answer-booklet axes
]);

export function aiMarkingCandidate(q) {
  return q?.source_type === 'real_past_paper' && !evidenceHolds.has(q.question_id)
    && q.provenance?.review_status === 'model_reviewed'
    && ['question_source_sha256', 'scheme_source_sha256'].every(key => /^[a-f0-9]{64}$/i.test(q.provenance[key]))
    && !q.provenance.scheme_fallback && !q.provenance.scheme_document_kind
    && !q.provenance.part_scheme_tariff_discrepancy && !q.provenance.recording_archive_sha256
    && !(q.context?.official_resources || []).some(resource => resource.kind !== 'question_pdf') && !q.context?.mark_scheme_resources?.length
    && (q.scheme_scope === 'part' || (!q.part_label && ['question', 'whole_question', 'full_question'].includes(q.scheme_scope)))
    && (!q.response_type || q.response_type === 'source_code')
    && !q.context?.required_stimulus_unavailable && Number.isSafeInteger(q.marks) && q.marks > 0 && q.marks <= 60
    && Boolean(q.content?.question_image_url && q.content?.mark_scheme_image_url);
}


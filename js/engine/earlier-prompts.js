// Some OCR GCSE science crops start at the next part label, after a shared
// diagram or table. Expose earlier printed material without adding scoreable
// dependencies or changing the frozen prompt used to reopen saved tests.
const science = /^OCR_J(?:24[789]|25[0789]|260)_/;

export function attachEarlierPrompts(papersById, questionsById) {
  for (const paper of papersById.values()) {
    if (!science.test(paper.paper_id) || paper.choice_groups?.length) continue;
    const prior = new Map();
    for (const id of paper.question_ids) {
      const q = questionsById.get(id);
      const source = q?.provenance;
      if (!q || q.historical_only || q.paper_id !== paper.paper_id || !q.parent_question_id
          || source?.extractor !== 'ocr-written-bank-v1' || !source.question_paper_sha256
          || !q.content?.question_image_url) continue;
      const key = [q.parent_question_id, q.question_number, source.question_paper_sha256].join('/');
      const earlier = prior.get(key) || [];
      if (earlier.length) {
        const page = earlier[0].page;
        const pdf = paper.full_paper_pdf_url?.split('#')[0];
        const link = Number.isInteger(page) && page > 0 && /^https:\/\/www\.ocr\.org\.uk\/Images\/[^/?#]+\.pdf$/i.test(pdf)
          ? pdf + '#page=' + page : null;
        questionsById.set(id, { ...q, earlier_prompts: { key, source: link, items: earlier } });
      }
      prior.set(key, [...earlier, {
        id, label: q.part_label, url: q.content.question_image_url, page: source.question_regions?.[0]?.page,
      }]);
    }
  }
}

export function earlierPromptGroups(parts) {
  const selected = new Set(parts.map(q => q.question_id));
  const groups = new Map();
  for (const q of parts) {
    const prior = q.earlier_prompts;
    if (!prior) continue;
    const group = groups.get(prior.key);
    if (!group || group.items.length < prior.items.length) {
      groups.set(prior.key, { id: group?.id || q.question_id, number: q.question_number,
        source: prior.source, items: prior.items });
    }
  }
  return [...groups.values()].flatMap(group => {
    const items = group.items.filter(item => !selected.has(item.id));
    return items.length ? [{ ...group, items }] : [];
  });
}

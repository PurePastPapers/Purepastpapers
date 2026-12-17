// Some written questions start at the next part label, after a shared
// diagram or table. Expose earlier printed material without adding scoreable
// dependencies or changing the frozen prompt used to reopen saved tests.
const science = /^OCR_J(?:24[789]|25[0789]|260)_/;
const design = /^AQA_8552_/;

export function attachEarlierPrompts(papersById, questionsById) {
  for (const paper of papersById.values()) {
    const ocr = science.test(paper.paper_id);
    if ((!ocr && !design.test(paper.paper_id)) || paper.choice_groups?.length) continue;
    const extractor = ocr ? 'ocr-written-bank-v1' : 'aqa-written-bank-v1';
    const prior = new Map();
    for (const id of paper.question_ids) {
      const q = questionsById.get(id);
      const source = q?.provenance;
      if (!q || q.historical_only || q.paper_id !== paper.paper_id || !q.parent_question_id
          || q.context?.required_stimulus_unavailable
          || source?.extractor !== extractor || !source.question_paper_sha256
          || !q.content?.question_image_url) continue;
      const key = [q.parent_question_id, q.question_number, source.question_paper_sha256].join('/');
      const earlier = prior.get(key) || [];
      if (earlier.length) {
        const page = earlier[0].page;
        const pdf = paper.full_paper_pdf_url?.split('#')[0];
        const official = ocr ? /^https:\/\/www\.ocr\.org\.uk\/Images\/[^/?#]+\.pdf$/i
          : /^https:\/\/cdn\.sanity\.io\/files\/p28bar15\/green\/[a-f0-9]{40}\.pdf$/i;
        const link = Number.isInteger(page) && page > 0 && official.test(pdf)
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

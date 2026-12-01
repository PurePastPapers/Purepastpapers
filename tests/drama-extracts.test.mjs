import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';

const read = (path) => JSON.parse(readFileSync(new URL(`../${path}`, import.meta.url), 'utf8'));

test('Shakespeare questions include both pages of the official extract', () => {
  const cases = [
    ['gcsedrama', 'EDUQAS_C690QS_2025_JUNE_C3', ['1.1–1.5'], [5, 6]],
    ['gcsedrama', 'EDUQAS_C690QS_AEMS_2025_C3', ['1.1–1.5'], [18, 19]],
    ['drama', 'EDUQAS_A690QS_2027_AEMS_C3', ['1(a)', '1(b)'], [25, 26]],
  ];
  for (const [subject, paper, numbers, pages] of cases) {
    const pack = read(`data/packs/${subject}/${paper}.json`);
    for (const number of numbers) {
      const question = pack.questions.find(q => q.question_number === number);
      assert.ok(question, `${paper} ${number}`);
      assert.deepEqual(question.context.figures.map(f => f.image_url.split('/').pop()),
        pages.map(page => `extract_page_${page}.webp`));
      assert.ok(question.context.official_resources.some(r => r.kind === 'extract_pdf'));
    }
  }
});

test('2025 drama schemes have separate links for criteria and indicative guidance', () => {
  for (const [subject, paper] of [
    ['gcsedrama', 'EDUQAS_C690QS_2025_JUNE_C3'],
    ['drama', 'EDUQAS_A690QS_2025_JUNE_C3'],
  ]) {
    for (const q of read(`data/packs/${subject}/${paper}.json`).questions) {
      const links = q.context.mark_scheme_resources;
      assert.ok(links?.length, q.question_id);
      assert.ok(q.content.mark_scheme_image_url, `${q.question_id} needs an inline scheme`);
      assert.ok(q.provenance.scheme_pdf_pages?.length, `${q.question_id} needs source pages`);
      assert.ok(q.content.mark_scheme_html.includes(`${q.marks}-mark`), q.question_id);
      for (const link of links) {
        assert.match(link.url, /^https:\/\/pastpapers\.download\.wjec\.co\.uk\/.+\.pdf#page=\d+$/);
        assert.ok(!q.context.official_resources.some(r => r.url === link.url), 'scheme must not appear with question resources');
      }
    }
  }
});

test('drama question previews describe a printed task rather than only its topic', () => {
  const index = read('data/packs/index.json');
  const subjects = new Set(['EDUQAS_GCSE_DRAMA_C690QS', 'EDUQAS_ALEVEL_DRAMA_A690QS']);
  let count = 0;
  for (const entry of index.packs.filter(p => subjects.has(p.subject_id) && p.enabled !== false)) {
    for (const q of read(`data/packs/${entry.file}`).questions) {
      count++;
      assert.match(q.preview_text, /\b(discuss|explain|describe|analyse|evaluate|interpret|examine|consider|draw|choose|name|stage|perform|give|indicate)\b/i, q.question_id);
      assert.doesNotMatch(q.preview_text, /complete Section A route/i, q.question_id);
      if (q.question_id.includes('_ROUTE_')) assert.match(q.preview_text, /^Set-text route, including:/);
    }
  }
  assert.ok(count >= 239);
  const gcse = read('data/packs/gcsedrama/EDUQAS_C690QS_2025_JUNE_C3.json');
  assert.match(gcse.questions[0].preview_text, /rehearsal techniques.*WITCH 1/i);
  const alevel = read('data/packs/drama/EDUQAS_A690QS_2025_JUNE_C3.json');
  assert.match(alevel.questions[0].preview_text, /costume designer.*LEN/i);
  assert.match(alevel.questions[1].preview_text, /rehearsal technique.*PAM/i);
});

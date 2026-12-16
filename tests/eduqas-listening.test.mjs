import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { assessmentResourceLinks } from '../js/ui/assessment-resources.js';

const data = id => JSON.parse(readFileSync(new URL('../data/papers/EDUQAS_ALEVEL_' + id + '.json', import.meta.url)));
const records = [...data('FREN_A800QS'), ...data('GERM_A820QS')];
const papers = records.filter(p => p.paper_code === '2' && !p.historical_only);
const byId = id => records.find(p => p.paper_id === 'EDUQAS_' + id);

test('French and German have one real paper per sitting with the reading folder and no pre-test answers', () => {
  assert.equal(papers.length, 15);
  const bundled = {A800QS: {2020:16, 2021:17, 2022:21, 2023:21}, A820QS:{2020:16, 2022:21, 2023:17}};
  for (const p of papers) {
    const question = p.full_paper_pdf_url;
    const before = assessmentResourceLinks(p).join('');
    const after = assessmentResourceLinks(p, { review: true }).join('');
    assert.match(question, /\.pdf$/i);
    assert.doesNotMatch(before + question, /tapescript|-ms\.|A8[02]0U20-1D\.|B8[02]0U/i);
    assert.match(p.full_mark_scheme_pdf_url, /ms/i);
    const page = bundled[p.spec_code][p.year];
    const folder = p.assessment_resources.find(r => r.kind === 'reading_insert');
    assert.ok(before.includes(folder.url));
    if (page) assert.equal(folder.url, question + '#page=' + page);
    else assert.notEqual(folder.url, question);
    if (p.year === 2020 || p.year === 2021 || p.year === 2022 || p.year === 2024
      || p.spec_code === 'A820QS' && [2023, 2025].includes(p.year)) assert.match(after, /tapescript/i);
    assert.equal(p.duration_minutes, 150);
    assert.equal(p.total_marks, 100);
  }
  assert.match(byId('A800QS_2023_SUMMER_2').full_mark_scheme_pdf_url, /s23-A800U20-1-ms/);
  assert.match(byId('A820QS_2025_SUMMER_2').full_paper_pdf_url, /S25-A820U20-1\.pdf$/);
});

test('ten matching recordings are available once each and missing audio is stated', () => {
  const audio = papers.flatMap(p => p.assessment_resources.filter(r => r.kind === 'listening_audio'));
  assert.equal(audio.length, 10);
  assert.equal(new Set(audio.map(item => item.url)).size, audio.length);
  for (const p of papers) {
    const links = assessmentResourceLinks(p).join('');
    if (p.year >= 2024 || p.spec_code === 'A820QS' && p.year === 2023) {
      assert.doesNotMatch(links, /\.mp3/);
      assert.match(p.assessment_note, /recording.*unavailable/i);
    } else assert.match(links, new RegExp(p.spec_code.slice(0,4) + 'U20-1.*\\.mp3', 'i'));
  }
  const alias = byId('A800QS_2021_SUMMER_2');
  assert.equal(alias.historical_only, true);
  assert.ok(!alias.full_paper_pdf_url);
  assert.equal(alias.replaced_by, byId('A800QS_2021_AUTUMN_2').paper_id);
  assert.match(assessmentResourceLinks(byId('A800QS_2021_AUTUMN_2')).join(''), /a21-A800U20-1\.mp3/);
});

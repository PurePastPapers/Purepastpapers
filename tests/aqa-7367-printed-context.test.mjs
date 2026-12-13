import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';

const corePapers = [
  '2022_JUNE_01', '2023_JUNE_01', '2023_JUNE_02',
  '2024_JUNE_01', '2024_JUNE_02', '2025_JUNE_01', '2025_JUNE_02',
];
const paper = suffix => JSON.parse(readFileSync(new URL(
  '../data/packs/aqaalfmath/AQA_7367_' + suffix + '.json', import.meta.url), 'utf8'));
const part = (suffix, question) => paper(suffix).questions.find(q => q.question_id.endsWith('_' + question));

test('source-reviewed AQA 7367 core papers supply the required FMFB16 booklet', () => {
  for (const suffix of corePapers) {
    assert.deepEqual(paper(suffix).papers[0].assessment_resources.filter(r => r.kind === 'formulae_sheet'), [{
      kind: 'formulae_sheet',
      label: 'Formulae booklet (FMFB16)',
      url: 'https://filestore.aqa.org.uk/resources/mathematics/AQA-AS-A-FMATHS-FORMULAE.PDF',
    }], suffix);
  }
});

test('AQA 7367 shows the printed matrix and motion equation without an earlier scored prompt', () => {
  const matrix = part('2025_JUNE_01', 'Q12_U02');
  const motion = part('2025_JUNE_01', 'Q17_U02');
  assert.equal(matrix.marks, 2);
  assert.deepEqual(matrix.provenance.context_regions.map(r => r.page), [14]);
  assert.match(matrix.context.intros[0].image_url, /\/Q12_original_matrix_required\.webp$/);
  assert.ok(matrix.provenance.context_regions[0].bbox[2] - matrix.provenance.context_regions[0].bbox[0] < 0.2);
  assert.equal(motion.marks, 6);
  assert.deepEqual(motion.provenance.context_regions.map(r => r.page), [24, 25]);
  assert.match(motion.context.intros[1].image_url, /\/Q17_printed_motion_equation_required\.webp$/);
});

test('AQA 7367 keeps a single complete vector and the marked sketch workspaces', () => {
  const line = part('2023_JUNE_02', 'Q11_U02');
  assert.equal(line.provenance.context_regions.length, 2);
  assert.match(line.context.intros[1].image_url, /\/Q11_second_line_required\.webp$/);
  for (const [suffix, label, page, marks] of [
    ['2022_JUNE_01', 'Q09_U01', 12, 2],
    ['2024_JUNE_02', 'Q15_U01', 18, 3],
    ['2025_JUNE_02', 'Q08_U01', 8, 3],
    ['2025_JUNE_02', 'Q14_U01', 20, 2],
  ]) {
    const q = part(suffix, label);
    assert.equal(q.marks, marks, q.question_id);
    assert.equal(q.context.full_question_image_url.endsWith('_full.webp'), true, q.question_id);
    assert.equal(q.provenance.source_regions[0].page, page, q.question_id);
    assert.ok(q.provenance.source_regions[0].bbox[3] - q.provenance.source_regions[0].bbox[1] > 0.3, q.question_id);
    assert.equal(q.context.stem_image_url, undefined, q.question_id);
  }
});

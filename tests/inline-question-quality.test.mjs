import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import test from 'node:test';

const read = path => JSON.parse(readFileSync(new URL(`../${path}`, import.meta.url), 'utf8'));
const index = read('data/packs/index.json');
const targets = [
  'EDUQAS_ALEVEL_FILM_A670QS',
  'EDUQAS_ALEVEL_DRAMA_A690QS',
  'AQA_GCSE_RS_8062',
  'EDX_GCSE_SPAN_1SP1',
  'EDX_GCSE_FREN_1FR1',
  'EDX_GCSE_GERM_1GN1',
  'EDX_GCSE_ITAL_1IN0',
  'EDX_GCSE_CHIN_1CN0',
  'EDX_GCSE_ARAB_1AA0',
  'EDX_GCSE_URDU_1UR0',
  'EDX_GCSE_ENGLANG_1EN0',
  'EDX_GCSE_ENGLIT_1ET0',
  'AQA_GCSE_PSYCH_8182',
  'EDUQAS_GCSE_DRAMA_C690QS',
  'OCR_GCSE_PE_J587',
  'EDUQAS_GCSE_FOOD_C560P1',
];
const catalogues = new Map();
const checked = new Set();
const sourceImagePattern = /^assets\/([a-z]+)\/([A-Z0-9_]+)\/(\w+\.webp)$/;
const placeholder = /^(?:answer|open|see|use)\b.{0,110}\b(?:official|linked|original)\b.{0,50}\b(?:question paper|paper|PDF)\b/i;

function checkImage(url) {
  if (checked.has(url)) return;
  const match = sourceImagePattern.exec(url);
  assert.ok(match, `Unexpected source-image URL ${url}`);
  const [, slug, paper, name] = match;
  const path = `data/${slug}-assets/${paper}.json`;
  if (!catalogues.has(path)) catalogues.set(path, read(path));
  const asset = catalogues.get(path).assets[name];
  assert.ok(asset?.base64 && asset?.sha256, url);
  if (asset.width !== undefined || asset.height !== undefined) {
    assert.ok(asset.width > 0 && asset.height > 0, url);
  }
  const bytes = Buffer.from(asset.base64, 'base64');
  assert.equal(bytes.subarray(8, 12).toString(), 'WEBP', url);
  assert.equal(createHash('sha256').update(bytes).digest('hex'), asset.sha256, url);
  checked.add(url);
}

for (const subject of targets) {
  test(`${subject} eligible cards render a prompt and resolve their assets and scheme`, () => {
    const entries = index.packs.filter(pack => pack.subject_id === subject && pack.enabled !== false);
    assert.ok(entries.length > 0);
    let units = 0;
    for (const entry of entries) {
      for (const q of read(`data/packs/${entry.file}`).questions) {
        if (q.include_in_custom_pool === false || q.is_sample) continue;
        units++;
        const { question_image_url, question_html, mark_scheme_image_url, mark_scheme_html } = q.content;
        const prompt = (question_html || '').replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim();
        assert.ok(question_image_url || (prompt.length >= 12 && !placeholder.test(prompt)),
          `${q.question_id} has only a source link or placeholder`);
        assert.ok(mark_scheme_image_url || mark_scheme_html || q.provenance?.scheme_source_url?.startsWith('https://'),
          `${q.question_id} is missing its scheme`);
        const context = q.context || {};
        for (const url of [
          question_image_url, mark_scheme_image_url, context.stem_image_url,
          ...(context.intros || []).map(x => x.image_url), ...(context.figures || []).map(x => x.image_url),
        ].filter(Boolean)) {
          if (sourceImagePattern.test(url)) checkImage(url);
        }
        const extracts = (context.official_resources || []).filter(r => r.kind === 'extract_pdf');
        assert.equal(new Set(extracts.map(r => r.url)).size, extracts.length, q.question_id);
        for (const extract of extracts) {
          const url = new URL(extract.url);
          assert.equal(url.protocol, 'https:');
          assert.match(url.hash, /^#page=[1-9]\d*$/);
        }
      }
    }
    assert.ok(units > 0);
  });
}

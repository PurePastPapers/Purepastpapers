import test from 'node:test';
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';

const repo = fileURLToPath(new URL('../', import.meta.url));
const script = `
import base64, hashlib, io, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv[1]) / 'tools/history'))
from schemes import corrected_indicative_top
from PIL import Image

root = Path(sys.argv[1])
pack = json.loads((root / 'data/packs/history/EDX_9HI0_2025_JUNE_1H.json').read_text())
catalogue = json.loads((root / 'data/history-assets/EDX_9HI0_2025_JUNE_1H.json').read_text())
paper = pack['papers'][0]
q = next(q for q in pack['questions'] if q['question_id'] == 'EDX_9HI0_2025_JUNE_1H_Q03_U01')
item = catalogue['assets']['Q03_scheme.webp']
binary = base64.b64decode(item['base64'])
image = Image.open(io.BytesIO(binary)).convert('RGB')
level_bbox = q['provenance']['scheme_levels_regions'][0]['bbox']
p8_start = round(level_bbox[3] * 1347) - round(level_bbox[1] * 1347) + 12
row = [sum(image.getpixel((x, p8_start))) // 3 for x in range(image.width)]
frame = (0, 0.0, 595.44, 841.68)
expected_top = corrected_indicative_top(
    q['provenance']['scheme_source_sha256'], '3', 8, frame
)
print(json.dumps({
    'question_ids': paper['question_ids'],
    'total_marks': paper['total_marks'],
    'choice_groups': paper['choice_groups'],
    'question_id': q['question_id'],
    'marks': q['marks'],
    'question_source_sha256': q['provenance']['question_source_sha256'],
    'scheme_source_sha256': q['provenance']['scheme_source_sha256'],
    'scheme_region': q['provenance']['scheme_indicative_regions'][0],
    'expected_top': expected_top,
    'unmatched_source': corrected_indicative_top('0' * 64, '3', 8, frame),
    'unmatched_question': corrected_indicative_top(q['provenance']['scheme_source_sha256'], '99', 8, frame),
    'asset_sha256': hashlib.sha256(binary).hexdigest(),
    'declared_asset_sha256': item['sha256'],
    'asset_size': image.size,
    'p8_start': p8_start,
    'asset_p8_top_dark_count': sum(v < 128 for v in row),
    'asset_border_start': row[58],
    'asset_border_end': row[826],
    'asset_left_of_border': row[57],
    'asset_right_of_border': row[827],
}))
`;

test('2025 June Edexcel History 1H Q3 trims only the clipped scheme header remnant', (t) => {
  const run = spawnSync('python3', ['-c', script, repo], {encoding: 'utf8'});
  if (run.error || /ModuleNotFoundError/.test(run.stderr)) return t.skip('python3 with Pillow is not available');
  assert.equal(run.status, 0, run.stderr);
  const result = JSON.parse(run.stdout);

  assert.deepEqual(result.question_ids, [
    'EDX_9HI0_2025_JUNE_1H_Q01_U01',
    'EDX_9HI0_2025_JUNE_1H_Q02_U01',
    'EDX_9HI0_2025_JUNE_1H_Q03_U01',
    'EDX_9HI0_2025_JUNE_1H_Q04_U01',
    'EDX_9HI0_2025_JUNE_1H_Q05_U01',
  ]);
  assert.equal(result.total_marks, 60);
  assert.deepEqual(result.choice_groups, [
    ['EDX_9HI0_2025_JUNE_1H_Q01_U01', 'EDX_9HI0_2025_JUNE_1H_Q02_U01'],
    ['EDX_9HI0_2025_JUNE_1H_Q03_U01', 'EDX_9HI0_2025_JUNE_1H_Q04_U01'],
  ]);
  assert.equal(result.question_id, 'EDX_9HI0_2025_JUNE_1H_Q03_U01');
  assert.equal(result.marks, 20);
  assert.equal(result.question_source_sha256, '244b7a81644a894d565e4591490a9c51f6593afcd3e871d783cbdde35a32793d');
  assert.equal(result.scheme_source_sha256, 'd0d9ae833ef7e1551b0927686897dc185637b5d063f792fdb70b655f79d1b0a5');
  assert.equal(result.scheme_region.page, 8);
  assert.ok(Math.abs(result.scheme_region.bbox[1] - result.expected_top) < 1e-12);
  assert.ok(Math.abs(result.expected_top - 87.5 / 841.68) < 1e-12);
  assert.equal(result.unmatched_source, null);
  assert.equal(result.unmatched_question, null);

  assert.equal(result.asset_sha256, 'dfae6213d9860558a7d6a2d381f1acb4d0e209fe4c4160f65f500afd929dba39');
  assert.equal(result.declared_asset_sha256, result.asset_sha256);
  assert.deepEqual(result.asset_size, [905, 2101]);
  assert.equal(result.p8_start, 1203);
  assert.equal(result.asset_p8_top_dark_count, 769);
  assert.ok(result.asset_border_start < 128 && result.asset_border_end < 128);
  assert.ok(result.asset_left_of_border > 245 && result.asset_right_of_border > 245);
});

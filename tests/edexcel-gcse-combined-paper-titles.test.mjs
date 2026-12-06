import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { paperDisplayTitle } from '../js/ui/paper-title.js';

const subject = 'EDX_GCSE_COMBSCI_1SC0';
const read = (path) => JSON.parse(readFileSync(new URL('../data/' + path, import.meta.url)));
const sittingOrder = [
  ['1B', 'Biology 1'], ['1C', 'Chemistry 1'], ['1P', 'Physics 1'],
  ['2B', 'Biology 2'], ['2C', 'Chemistry 2'], ['2P', 'Physics 2'],
];

test('the verified 1SC0 June 2024 and 2025 paper titles use the numbers on Pearson’s covers', () => {
  const catalogue = new Map(read('papers/' + subject + '.json').map((paper) => [paper.paper_id, paper]));
  const index = read('packs/index.json').packs.filter((entry) => entry.subject_id === subject);
  for (const year of [2024, 2025]) {
    for (const [indexInOrder, [code, component]] of sittingOrder.entries()) {
      for (const [suffix, tier] of [['F', 'Foundation'], ['H', 'Higher']]) {
        const paperCode = code + suffix;
        const id = 'EDX_1SC0_' + year + '_JUNE_' + paperCode;
        const record = catalogue.get(id);
        const entry = index.find(({ file }) => file.endsWith('/' + id + '.json'));
        assert(entry, id);
        const [packPaper] = read('packs/' + entry.file).papers;
        const heading = 'Paper ' + (indexInOrder + 1) + ' – ' + component;
        assert.equal(paperDisplayTitle(record), heading + ' (' + tier + ')');
        assert(paperDisplayTitle(packPaper).startsWith(heading + ' (Topics '), id);
        assert(packPaper.title.endsWith(' (' + tier + ')'), id);
        assert.equal(packPaper.paper_id, id);
        assert.equal(packPaper.paper_code, paperCode);
        assert.equal(packPaper.year, year);
        assert.equal(packPaper.tier, tier);
        assert.equal(packPaper.full_paper_pdf_url?.split('/').at(-1)?.split('-').at(1)?.toUpperCase(), paperCode);
      }
    }
  }
});

import assert from 'node:assert/strict';
import { test } from 'node:test';
import { assessmentResourceLinks } from '../js/ui/assessment-resources.js';

test('separately indexed official resources are available while sitting, with transcripts reserved for review', () => {
  const paper = {
    insert_pdf_url: 'https://exam.example/insert.pdf#page=12',
    resource_booklet_pdf_url: 'https://exam.example/booklet.pdf',
    data_sheet_url: 'https://exam.example/data.pdf',
    assessment_resources: [
      { kind: 'insert', url: 'https://exam.example/insert.pdf#page=12', label: 'Pre-release insert' },
      { kind: 'transcript', url: 'https://exam.example/transcript.pdf', label: 'Transcript' },
      { kind: 'audio', url: 'javascript:invalid', label: 'Unsafe URL' },
    ],
  };
  const sitting = assessmentResourceLinks(paper).map(String);
  assert.equal(sitting.length, 3);
  assert.match(sitting[0], /insert\.pdf#page=12.*Pre-release insert/);
  assert.match(sitting[1], /booklet\.pdf.*Official resource booklet/);
  assert.match(sitting[2], /data\.pdf.*Official data sheet/);
  const marking = assessmentResourceLinks(paper, { review: true }).map(String);
  assert.equal(marking.length, 1);
  assert.match(marking[0], /transcript\.pdf.*Transcript/);
});

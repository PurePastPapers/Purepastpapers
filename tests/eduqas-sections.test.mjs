import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';
import test from 'node:test';

import { paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds } from '../js/engine/paper-choice.js';
import { questionSchemePdfLinks } from '../js/engine/question-resources.js';

function packs(bank, pattern) {
  const dir = new URL('../data/packs/' + bank + '/', import.meta.url);
  return readdirSync(dir).filter(f => pattern.test(f)).map(f => JSON.parse(readFileSync(new URL(f, dir))));
}

function combinations(length, count, from = 0) {
  if (!count) return [[]];
  return Array.from({ length: length - from }, (_, i) => i + from)
    .flatMap(i => combinations(length, count - 1, i + 1).map(rest => [i, ...rest]));
}

function checkChoices({ papers: [paper], questions }, expected, total) {
  const groups = paperChoiceGroups(paper);
  assert.deepEqual(groups.map(g => [g.options.length, g.count]), expected, paper.paper_id);
  assert.equal(paper.total_marks, total);
  assert.deepEqual(paper.question_ids, questions.map(q => q.question_id));
  const byId = new Map(questions.map(q => [q.question_id, q]));
  assert.equal(byId.size, questions.length);
  assert.equal(paperQuestionSelection(paper, groups, [], byId), null);
  let selections = [[]];
  groups.forEach(({ options, count }, i) => {
    assert.equal(new Set(options.map(ids => ids.join(','))).size, options.length);
    assert.ok(options.flat().every(id => byId.has(id)));
    assert.ok(paper.choice_group_labels[i]);
    if (paper.choice_option_labels) assert.equal(new Set(paper.choice_option_labels[i]).size, options.length);
    selections = selections.flatMap(list => combinations(options.length, count).map(selection => [...list, selection]));
  });
  const reachable = new Set();
  for (const selection of selections) {
    const ids = paperQuestionSelection(paper, groups, selection, byId);
    assert.deepEqual(ids, paper.question_ids.filter(id => ids.includes(id)));
    assert.equal(ids.reduce((n, id) => n + byId.get(id).marks, 0), total, paper.paper_id);
    assert.deepEqual(paperSessionQuestionIds(paper, ids, byId), ids);
    for (const id of ids) reachable.add(id);
  }
  assert.deepEqual(reachable, new Set(paper.question_ids));
}

test('Religious Studies has all five pairs, two sections and both assessment grids', () => {
  const papers = packs('eqalrs', /^EDUQAS_A120QS.*\.json$/);
  assert.ok(papers.length >= 59);
  for (const pack of papers) {
    checkChoices(pack, [[2, 1], [3, 1]], 100);
    pack.questions.forEach((q, i) => {
      assert.equal(q.question_number, String(1 + Math.floor(i / 2)));
      assert.equal(q.part_label, q.question_number + (i % 2 ? '(b)' : '(a)'));
      assert.equal(q.marks, i % 2 ? 30 : 20);
      assert.equal(q.estimated_minutes, i % 2 ? 36 : 24);
      assert.equal(q.scheme_question_number, q.part_label);
      assert.ok(!q.context.stem_image_url, q.question_id);
      const [grid, content] = questionSchemePdfLinks(q);
      assert.ok(grid.url.endsWith('#page=' + q.scheme_pdf_pages.grid));
      if (q.question_id.includes('2018_SUMMER_1F') && q.part_label === '4(b)') {
        assert.match(q.scheme_source_note, /festivals.*gurdwara/i);
        assert.ok(!q.content.mark_scheme_image_url);
      } else {
        assert.equal(q.provenance.scheme_regions[0].page, q.scheme_pdf_pages.indicative);
        assert.equal(q.provenance.scheme_regions.at(-1).page, q.scheme_pdf_pages.end);
        assert.ok(content.url.endsWith('#page=' + q.scheme_pdf_pages.indicative));
      }
    });
    assert.equal(pack.questions.length, 10);
  }
});

test('Sociology counts the shared compulsory item only once per selected option', () => {
  const papers = packs('eqalsoc', /^EDUQAS_A200QS.*_[13]\.json$/);
  assert.ok(papers.length >= 18);
  for (const pack of papers) {
    const first = pack.papers[0].paper_code === '1';
    checkChoices(pack, first ? [[4, 1], [6, 1]] : [[2, 1], [8, 1]], 120);
    const qs = pack.questions;
    assert.equal(qs.length, first ? 17 : 15);
    assert.equal(new Set(qs.map(q => q.part_label)).size, qs.length);
    if (first) {
      const item = q => q.context.stem_image_url || q.context.lead_in_image_url;
      assert.ok(item(qs[0]));
      assert.equal(item(qs[0]), item(qs[1]));
      assert.equal(item(qs[2]), undefined);
    }
    assert.deepEqual(qs.slice(first ? 2 : 0).map(q => q.marks), Array(5).fill(first ? [15, 35, 35] : [20, 40, 40]).flat());
  }
});

test('Psychology requires three applications and one controversy with actual marking guidance', () => {
  const papers = packs('eqalpsych', /^EDUQAS_A290QS.*_3\.json$/);
  assert.ok(papers.length >= 9);
  for (const pack of papers) {
    checkChoices(pack, [[6, 3], [2, 1]], 100);
    const [paper] = pack.papers;
    for (const q of pack.questions) {
      assert.ok(q.provenance.scheme_regions.length);
      if (paper.year === 2023) assert.ok(q.provenance.scheme_regions.every(r => r.page >= 4));
      if (paper.year === 2018 && q.part_label === '3(b)') {
        assert.deepEqual(q.provenance.scheme_regions.map(r => r.page), [10, 11]);
      }
    }
    assert.equal(paper.choice_option_labels[0][0], '1 · Addictive behaviours');
  }
});

test('Research methods supplies each personal investigation and avoids summary-only marking tables', () => {
  const papers = packs('eqalpsych', /^EDUQAS_A290QS.*_2\.json$/);
  assert.ok(papers.length >= 9);
  for (const { questions, papers: [paper] } of papers) {
    const byTask = new Map();
    for (const q of questions) {
      if (paper.year === 2023) assert.ok(q.provenance.scheme_regions.every(x => x.page >= 5));
      if (!q.context.lead_in_image_url?.includes('investigation_')) continue;
      assert.ok(q.provenance.lead_in_regions.length >= 2);
      byTask.set(q.question_number, q.context.lead_in_image_url);
    }
    assert.equal(byTask.size, 2);
    assert.equal(new Set(byTask.values()).size, 2);
    for (const q of questions.filter(q => byTask.has(q.question_number))) {
      assert.equal(q.context.lead_in_image_url, byTask.get(q.question_number));
    }
    if (paper.year === 2021) {
      const chart = questions.filter(q => q.part_label.startsWith('10(c)'));
      assert.deepEqual(chart.map(q => q.marks), [1, 1]);
      assert.ok(chart.every(q => q.context.lead_in_image_url.endsWith('/chart_lead.webp')));
    }
    if (paper.year === 2019) {
      const pair = questions.filter(q => q.question_number === '3');
      assert.deepEqual(pair.map(q => q.provenance.scheme_regions[0].page), [6, 7]);
      assert.ok(pair[0].provenance.source_regions[0].bbox[3] > 0.2);
    }
  }
});

test('Media choices retain set products and the per-sitting lists for compulsory online products', () => {
  const papers = packs('eqalmedia', /^EDUQAS_A680QS.*_2\.json$/);
  assert.ok(papers.length >= 7);
  for (const pack of papers) {
    const { papers: [paper], questions } = pack;
    checkChoices(pack, paper.year >= 2024 ? [[3, 1], [3, 1]] : [[3, 1], [3, 1], [2, 1]], 90);
    assert.equal(new Set(questions.map(q => q.part_label)).size, questions.length);
    for (const q of questions) {
      assert.ok(q.study_option && q.section);
      assert.equal(questionSchemePdfLinks(q).length, 2);
      assert.equal(q.provenance.scheme_regions[0].page, q.scheme_pdf_pages.grid);
      assert.equal(q.provenance.scheme_regions.at(-1).page, q.scheme_pdf_pages.end);
      if (q.part_label === '70') {
        assert.ok(q.provenance.source_regions[0].bbox[3] > 0.45);
        assert.match(q.preview_text, /Group 1.*Group 2/);
      } else {
        assert.ok(q.context.lead_in_image_url, q.question_id);
      }
      if (paper.year >= 2023) assert.match(q.part_label, /^\d[012]$/);
    }
    if (paper.year === 2020) {
      assert.deepEqual(questions.slice(-6).map(q => q.part_label), ['5', '6', '7(a)', '7(b)', '8(a)', '8(b)']);
    }
  }
});

test('Literature keeps each set-text pairing with its own tasks and points to the separate grid', () => {
  const papers = packs('eqalenglit', /^EDUQAS_A720QS.*_[12]\.json$/);
  assert.ok(papers.length >= 17);
  for (const pack of papers) {
    const { papers: [paper], questions } = pack;
    const poetry = paper.paper_code === '1';
    const extended = poetry && paper.year === 2022;
    const n = extended ? 6 : 5;
    checkChoices(pack, [[n, 1], [n * 2, 1]], 120);
    assert.equal(questions.length, n * 4);
    assert.equal(questions.filter(q => q.resit_only).length, extended ? 4 : 0);
    assert.equal(paper.choice_option_labels.flat().filter(name => /resit/i.test(name)).length, extended ? 3 : 0);
    for (let i = 0; i < questions.length; i++) {
      const q = questions[i];
      assert.deepEqual(q.primary_spec_points, questions[i ^ 1].primary_spec_points);
      assert.equal(q.study_option, questions[i ^ 1].study_option);
      assert.ok(q.study_option);
      assert.equal(q.context.lead_in_image_url, questions[i ^ 1].context.lead_in_image_url);
      assert.ok(q.provenance.lead_in_regions.length);
      assert.equal(q.marks, i >= 2 * n ? 60 : (poetry ? [20, 40] : [15, 45])[i % 2]);
      if (!poetry && i < n * 2) assert.ok(q.context.stem_image_url);
      assert.ok(q.scheme_pdf_pages.grid > q.scheme_pdf_pages.end);
      assert.equal(questionSchemePdfLinks(q).length, 2);
    }
    if (poetry) assert.ok(questions[n * 2].primary_spec_points[0].endsWith('_HARDY_ELIOT'));
    if (!poetry) assert.ok(questions[n * 2].primary_spec_points[0].endsWith('_FAUSTUS_ENRON'));
  }
});

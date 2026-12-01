import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { questionSchemePdfLinks } from '../../js/engine/question-resources.js';
import { createSpecIndex } from '../../js/engine/spec-index.js';
import { validateQuestion, validatePaper } from '../../js/data/schema.js';
import { paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds } from '../../js/engine/paper-choice.js';
const sid='EDUQAS_ALEVEL_FILM_A670QS';
const spec=JSON.parse(fs.readFileSync(`data/specs/${sid}.json`));
const index=createSpecIndex(); index.add(spec);
test('reviewed film packs validate and each section chooses one essay',()=>{
 let count=0;
 for(const name of fs.readdirSync('data/packs/film').filter(x=>x.endsWith('.json'))){
  const pack=JSON.parse(fs.readFileSync(`data/packs/film/${name}`)); const [paper]=pack.papers;
  const byId=new Map(pack.questions.map(q=>[q.question_id,q]));
  assert.deepEqual(validatePaper(paper,{questionsById:byId,subjectId:sid}),[]);
  for(const q of pack.questions){assert.deepEqual(validateQuestion(q,{specIndex:index,paperIds:new Set([paper.paper_id]),subjectId:sid}),[]); assert.ok(q.context.full_question_pdf_url); assert.equal(q.context.official_scheme_required, true); assert.match(q.provenance.scheme_source_url, /#page=\d+$/); assert.doesNotMatch(q.content.mark_scheme_html, /<a\b/i); assert.doesNotMatch(q.context.shared_stem_html, /<pre\b|style=/i); assert.match(q.context.shared_stem_html, /film/i); assert.match(q.content.mark_scheme_html, /AO1: (10|20) marks/); assert.match(q.content.mark_scheme_html, /<h4>Official indicative content<\/h4>/); assert.ok(q.content.mark_scheme_html.split('<h4>Official indicative content</h4>')[1].length > 100); assert.equal(q.context.mark_scheme_resources.length, 1); assert.match(q.context.mark_scheme_resources[0].url, /#page=\d+$/); assert.match(q.context.mark_scheme_resources[0].label, /indicative content/i); count++;}
  const groups=paperChoiceGroups(paper); assert.equal(groups.length,paper.paper_code==='C1'?3:4);
  const selected=paperQuestionSelection(paper,groups,groups.map(()=>[0]),byId);
  assert.equal(selected.length,groups.length); assert.deepEqual(paperSessionQuestionIds(paper,selected,byId),selected);
 }
 assert.equal(count,126);
});

test('film choices link to the applicable set-film list for every printed section', () => {
  const pageOrder = new Map(Object.entries({
    '2019_JUNE_C1': [2, 3, 4],
    '2025_JUNE_C2': [2, 2, 3, 3],
    SAM2017_C1: [8, 8, 9],
    SAM2017_C2: [24, 24, 25, 25],
    SAM2023_C1: [3, 4, 5],
    SAM2023_C2: [3, 3, 4, 4],
  }));
  for (const name of fs.readdirSync('data/packs/film').filter(name => name.endsWith('.json'))) {
    const { papers: [paper], questions } = JSON.parse(fs.readFileSync(`data/packs/film/${name}`));
    const pages = pageOrder.get(paper.paper_id.replace('EDUQAS_A670QS_', ''))
      || (paper.paper_code === 'C1' ? [2, 2, 3] : [2, 3, 3, 4]);
    for (const q of questions) {
      const section = Number(q.question_number[0]) - 1;
      const page = pages[section];
      assert.deepEqual(q.context.official_resources, [{
        kind: 'set_film_pdf',
        url: `${paper.full_paper_pdf_url}#page=${page}`,
        label: `Section ${'ABCD'[section]} set-film list and choice instructions (PDF page ${page})`,
      }], q.question_id);
    }
  }
});


test('film scheme links open each question’s level grid and indicative content', () => {
  const reviewed = {
    EDUQAS_A670QS_2025_JUNE_C1_Q11: [5, 8, 9],
    EDUQAS_A670QS_2020_AUTUMN_C2_Q22: [10, 11, 11],
    EDUQAS_A670QS_2021_AUTUMN_C2_Q22: [10, 12, 12],
    EDUQAS_A670QS_SAM2017_C2_Q22: [33, 34, 34],
    EDUQAS_A670QS_SAM2023_C1_Q12: [9, 10, 10],
  };
  let count = 0;
  for (const name of fs.readdirSync('data/packs/film').filter(name => name.endsWith('.json'))) {
    const { papers: [paper], questions } = JSON.parse(fs.readFileSync(`data/packs/film/${name}`));
    const source = paper.full_mark_scheme_pdf_url.split('#')[0];
    for (const [index, question] of questions.entries()) {
      const { grid, indicative, end } = question.scheme_pdf_pages;
      assert.ok(grid < indicative && indicative <= end, question.question_id);
      if (questions[index + 1]) assert.equal(end + 1, questions[index + 1].scheme_pdf_pages.grid);
      if (reviewed[question.question_id]) assert.deepEqual([grid, indicative, end], reviewed[question.question_id]);
      const links = questionSchemePdfLinks(question);
      assert.deepEqual(links.map(({ url }) => url), [`${source}#page=${grid}`, `${source}#page=${indicative}`]);
      assert.ok(links.every(({ label }) => label.includes(`question ${question.question_number}`)));
      count++;
    }
  }
  assert.equal(count, 126);
});

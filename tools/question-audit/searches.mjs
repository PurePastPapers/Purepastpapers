// From the checkout root, with Node 24: node tools/question-audit/searches.mjs ../private/searches
// No AI, network or account. Persist exact IDs for student examples, hashes for
// the full matrix, and just the first differences on failure. Safe to restart.
import { existsSync, writeFileSync, renameSync } from 'node:fs';
import { ruleDigest, hash, read, revision, privateDirectory, useLocalFiles } from './local-bank.mjs';
import { getSubjects, getBundle, specIndex, invalidateContent } from '../../js/data/content-repository.js';
import { practiceModes, practicePool, scopeBundle } from '../../js/ui/student.js';
import { filterQuestionCards, filterQuestions, countByNode } from '../../js/engine/filter-engine.js';
import { createStudyFilters } from '../../js/engine/study-filters.js';
import { testPool, testEntries } from '../../js/engine/practice-modes.js';
import { filterPaperLibrary } from '../../js/engine/paper-filters.js';
import { buildTest } from '../../js/engine/test-builder.js';
import { setTextConfig, slotPick } from '../../js/engine/set-texts.js';
import { mandatoryModules } from '../../js/engine/module-routes.js';
import { canSitPaper } from '../../js/engine/paper-choice.js';

useLocalFiles();
const target = privateDirectory(process.argv[2]);
const only = new Set(process.argv.slice(3));
const sha = revision();
const rule = ruleDigest(import.meta.filename);
const unique = items => [...new Set(items.filter(v => v !== undefined && v !== null && v !== ''))];
const ids = rows => rows.map(q => q.question_id);
const labels = list => list.map(p => p.paper_id);
const sum = rows => rows.reduce((n,q) => n+q.marks,0);
const digest = list => hash(JSON.stringify(list));
const same = (a,b) => a.length===b.length && a.every((id,i) => id === b[i]);
const byId = (a,b) => a.localeCompare(b,undefined,{numeric:true});
function save(file, object) {
  writeFileSync(file+'.tmp',JSON.stringify(object));
  renameSync(file+'.tmp',file);
}
const poolOf = b => testPool(practicePool(b).filter(q => !q.is_sample && q.source_type === 'real_past_paper'),b.papersById);
const series = 'january february march april may june july august september october november december'.split(' ');
const month = p => ({spring:4,summer:6,autumn:10,winter:12})[p?.series?.toLowerCase()] ||
  1 + series.indexOf(p?.series?.toLowerCase());

// Reference order is derived once from actual catalogue paper IDs and the
// printed sequence, independently of the UI sorting and grouping code.
function inPrintOrder(qs, papers) {
  const groups = Map.groupBy(qs,q=>q.paper_id);
  return [...groups.keys()].sort((a,b) => {
    const x = papers.get(a), y = papers.get(b);
    return (y.year || 0)-(x.year || 0) || month(y)-month(x) || byId(a,b);
  }).flatMap(pid => {
    const rows = groups.get(pid), order = new Map((papers.get(pid).question_ids || []).map((v,i)=>[v,i]));
    return rows.every(q => order.has(q.question_id)) ? rows.sort((a,b)=>order.get(a.question_id)-order.get(b.question_id)) : rows;
  });
}

// Use the dependency closure from the imported row. A branched question has
// separate practice endpoints sharing only the genuinely necessary earlier work.
function expectedCards(rows, source, allowed) {
  const out = new Map(), omitted = new Set(rows.flatMap(q =>
    (q.linked_group?.prerequisite_question_ids || []).filter(id => id !== q.question_id)));
  for (const q of rows) {
    const id = q.question_id;
    if (omitted.has(id)) continue;
    const group = q.linked_group;
    const parts = (group?.branches ? group.prerequisite_question_ids : group?.question_ids) || [id];
    const key = group?.branches ? parts.length > 1 ? 'LINKED_BRANCH_'+id : id : group?.id || id;
    if (out.has(key) || !parts.every(part => allowed.has(part))) continue;
    out.set(key,[key, parts, sum(parts.map(part=>source.get(part)))]);
  }
  return [...out.values()];
}
function cards(rows) {
  return rows.map(q => [q.question_id,q.part_ids || [q.question_id],q.marks]);
}
function optionIds(q,slot) {
  const points = [...q.primary_spec_points || [], ...q.crossover_spec_points || []];
  return slot.options.filter(o => points.some(id => o.points?.includes(id) || o.prefixes?.some(p => id.startsWith(p))) ||
    (q.route_title && o.route_titles?.includes(q.route_title)) || (q.work?.id && o.work_ids?.includes(q.work.id))).map(o=>o.id);
}

async function audit(subject) {
  const sid = subject.subject_id;
  const path = target+'/'+sid+'.json';
  const bundle = await getBundle(sid);
  const all = scopeBundle(bundle,{preferences:{moduleRoutes:{[sid]:{showAll:true}}}});
  const pool = poolOf(all);
  const byQuestion = bundle.questionsById, byPaper = bundle.papersById;
  const stamp = digest([rule,subject,bundle.spec,bundle.papers,bundle.questions]);
  if (existsSync(path) && read(path).stamp===stamp) return read(path);
  const modes = practiceModes(all).modes;
  const papers = all.papers.filter(p=>!p.is_sample && p.paper_type==='real_past_paper');
  const report = {sid,sha,stamp,modes,units:pool.length,papers:papers.length,examples:[],checks:[],issues:[],notes:[],
    choices:[],library:[],filters:{},coverage:{}};
  const fail = (test, ...data) => report.issues.push([test,...data]);
  function compare(test,expected,actual) {
    if (same(expected,actual)) return;
    const i = expected.findIndex((v,i)=>actual[i]!==v);
    fail(test,expected.length,actual.length,expected.slice(Math.max(i,0),Math.max(i,0)+3),actual.slice(Math.max(i,0),Math.max(i,0)+3));
  }
  const print = inPrintOrder(pool,byPaper);
  const allowed = new Set(ids(pool));
  const expected = expectedCards(print,byQuestion,allowed);
  report.cards = expected.length;
  report.marks = expected.reduce((n,row)=>n+row[2],0);
  const addExample = (name,expected,extra={}) => report.examples.push({name,expected,...extra});
  const samples = new Set(papers.filter(p => p.is_official_sample ||
    (!p.year && (p.series || p.title || '').toLowerCase().match(/sample|specimen/))).map(p=>p.paper_id));
  const libraryTest = (name,filters,predicate,library=papers) => {
    const results = labels(filterPaperLibrary(library,filters,subject,p=>p.resources_only?'resources':'todo'));
    const expected = labels(library.filter(predicate));
    compare('library '+name,expected,results);
    report.library.push([name,results.length,digest(results)]);
    if (!pool.length && report.examples.length < 2 && results.length) addExample(name,expected,{kind:'library'});
  };
  for (const code of unique(papers.map(p=>p.paper_code))) libraryTest('Paper '+code,{code},p=>p.paper_code===code);
  for (const year of unique(papers.map(p=>p.year))) libraryTest('Year '+year,{year:String(year)},p=>p.year===year && !samples.has(p.paper_id));
  for (const tier of unique(papers.map(p=>p.tier))) libraryTest(tier,{tier},p=>p.tier===tier);
  for (const term of unique(papers.map(p=>p.series))) libraryTest(term+' series',{series:term},p=>p.series===term);
  if (samples.size) libraryTest('Official specimens',{year:'specimens'},p=>samples.has(p.paper_id));
  const editions = all.papers.filter(p=>!p.is_sample && p.paper_type==='ai_past_paper');
  if (editions.length) {
    for (const code of unique(editions.map(p=>p.paper_code))) libraryTest('AI paper '+code,{code},p=>p.paper_code===code,editions);
    for (const year of unique(editions.map(p=>p.year))) libraryTest('AI year '+year,{year:String(year)},p=>p.year===year,editions);
    for (const tier of unique(editions.map(p=>p.tier))) libraryTest('AI '+tier,{tier},p=>p.tier===tier,editions);
    const combined = testPool(practicePool(all,{includeAi:true}).filter(q=>!q.is_sample),byPaper);
    const scope = {specIndex,subject,study:createStudyFilters(combined,byPaper,specIndex,subject),papersById:byPaper};
    for (const [type,collection] of [['real_past_paper',papers],['ai_past_paper',editions]]) {
      const selected = new Set(labels(collection));
      const source = type==='real_past_paper' ? print : inPrintOrder(combined.filter(q=>selected.has(q.paper_id)),byPaper);
      const criteria = {sourceTypes:[type],learnedOnly:false,sortBy:'newest'};
      const found = filterQuestions(combined,criteria,scope).matches;
      compare(type+' · source',ids(source),ids(found));
      const wanted = expectedCards(source,byQuestion,new Set(ids(source))).map(x=>JSON.stringify(x));
      const practice = filterQuestionCards(combined,criteria,scope,byQuestion).matches;
      compare(type+' · Practice',wanted,cards(practice).map(x=>JSON.stringify(x)));
      compare(type+' · Build',wanted,cards(testEntries(found,combined,byQuestion)).map(x=>JSON.stringify(x)));
      report.library.push([type+' · selectable',found.length,digest(ids(found))]);
      if (type==='ai_past_paper') {
        compare('AI printed inventory',editions.flatMap(p=>p.question_ids).sort(),ids(source).sort());
        report.ai = {papers:editions.length,units:source.length,cards:practice.length};
      }
    }
  }
  if (!pool.length) {
    libraryTest('Source resources',{status:'resources'},p=>p.resources_only);
    if (modes.length) fail('empty bank has practice modes',modes);
    for (const p of papers) if (p.resources_only && canSitPaper(p,{hasQuestions:false,hasPaperPdf:true})) fail('resource opened as a sitting',p.paper_id);
    if (report.examples.length<2) addExample('Find original papers for '+subject.subject,labels(papers),{kind:'library'});
    if (report.examples.length<2) addExample('Find practice questions for '+subject.subject,[],{kind:'unavailable'});
    addExample('Exclude resources from question practice',ids(pool),{kind:'exclusion'});
    report.filters.decision = papers.length ? 'Keep the official library. Hide empty question controls.' :
      'No selectable inventory. Hide question controls and check the course notice.';
    save(path,report);
    return report;
  }
  if (!modes.length) fail('pool without practice mode');
  const study = createStudyFilters(pool,byPaper,specIndex,subject);
  const primary = new Map(), required = new Map(), allTopics = new Set(), members = new Map();
  for (const q of print) {
    const keys = specIndex.expand(q.practice_work_options?.map(o => o.point) || q.primary_spec_points);
    primary.set(q,keys);
    required.set(q,specIndex.expand([...keys,...q.crossover_spec_points || [],...q.dependency_spec_points || []]));
    const parents = new Set();
    for (const id of keys) {
      const chain = specIndex.lineage(id);
      if (!chain.length || new Set(chain.map(n=>n.id)).size!==chain.length) fail('invalid topic path',q.question_id,id);
      for (const node of chain) parents.add(node.id);
    }
    for (const id of parents) {
      if (!members.has(id)) members.set(id,[]);
      members.get(id).push(q);
    }
    for (const id of required.get(q)) allTopics.add(id);
  }
  const coverage = countByNode(pool,specIndex);
  for (const [id,rows] of members) {
    const predicted = expectedCards(rows,byQuestion,allowed).length;
    if (coverage.get(id)!==predicted) fail('topic count',id,coverage.get(id),predicted);
  }
  const leaves = specIndex.subjectLeaves(sid);
  report.coverage = {leafCount:leaves.length,primary:leaves.filter(k=>members.has(k)).length,
    requiredOnly:leaves.filter(k=>!members.has(k) && allTopics.has(k)),
    unused:leaves.filter(k=>!allTopics.has(k))};
  const context = {specIndex,subject,study,papersById:byPaper,learned:allTopics};
  function check(name,criteria,keep,kind='',learned=allTopics) {
    const wanted = print.filter(q=>keep(q,byPaper.get(q.paper_id)));
    const scope = {...context,learned};
    const rules = {learnedOnly:true,learnedNamespace:'official',sortBy:'newest', ...criteria};
    const raw = filterQuestions(pool,rules,scope);
    compare(name+' · ids',ids(wanted),ids(raw.matches));
    const ref = expectedCards(wanted,byQuestion,allowed);
    const practice = filterQuestionCards(pool,rules,scope,byQuestion).matches;
    const build = testEntries(raw.matches,pool,byQuestion);
    const wantedCards = ref.map(x=>JSON.stringify(x));
    compare(name+' · Practice',wantedCards,cards(practice).map(x=>JSON.stringify(x)));
    compare(name+' · Build',wantedCards,cards(build).map(x=>JSON.stringify(x)));
    if (kind) {
      const test = buildTest(build,{marks:40,seed:1107});
      const picked = new Set(test.question_ids);
      const testMarks = ref.filter(([key])=>picked.has(key)).reduce((n,row)=>n+row[2],0);
      if (test.total_marks!==testMarks || test.candidate_count!==build.length || test.question_ids.length!==picked.size ||
        test.question_ids.some(id=>!build.some(row=>row.question_id===id))) fail('selected totals',name,testMarks,test.total_marks);
      if (kind==='example' && !ref.length) fail('empty student example',name);
      if (kind==='exclusion' && pool.length>1 && wanted.length===pool.length) fail('exclusion did not narrow',name);
      addExample(name,ids(wanted),{criteria,kind,cardIds:ref.map(x=>x[0]),cards:ref.length,marks:sum(practice),
        test:test.question_ids,testMarks});
    }
    report.checks.push([name,wanted.length,ref.length,sum(practice),digest([ids(wanted),ref])]);
    return ref;
  }

  check('All official questions',{},()=>true);
  const tiers = unique(pool.map(q=>q.tier!==undefined?q.tier:byPaper.get(q.paper_id)?.tier));
  const quals = q => q.eligible_qualification_codes || [q.qualification_code || q.spec_code];
  const codes = unique(pool.flatMap(quals));
  for (const code of codes) check('Qualification '+code,{qualificationCodes:[code]},q=>quals(q).includes(code));
  for (const tier of tiers) check(tier+' tier',{tiers:[tier]},(q,p)=>(q.tier!==undefined?q.tier:p.tier)===tier);
  const ps = unique(pool.map(q=>byPaper.get(q.paper_id)));
  for (const year of unique(ps.map(p=>p.year))) check('Year '+year,{years:[year]},(_,p)=>p.year===year);
  for (const term of unique(ps.map(p=>p.series))) check(term+' series',{series:[term]},(_,p)=>p.series===term);
  for (const p of ps) check(p.paper_id,{paperIds:[p.paper_id]},q=>q.paper_id===p.paper_id);

  // Two ordinary student searches, then an actual negative control with
  // strict topic and coverage gates. Exercise both singleton and repeated topics.
  const ranked = leaves.filter(id=>members.has(id)).sort((a,b)=>members.get(b).length-members.get(a).length);
  const chosen = ranked.find(id=>members.get(id).length<pool.length*.5) || ranked[0];
  const label = id => specIndex.label(id,{code:false}).trim();
  const allOf = (set,q) => q.practice_work_options
    ? q.practice_work_options.some(o => set.has(o.point)) : [...required.get(q)].every(id=>set.has(id));
  if (chosen) {
    const candidates = members.get(chosen);
    const tier = candidates.find(q=>q.tier)?.tier;
    check(label(chosen)+(tier?' · '+tier:''),{focus:[chosen],selectionMode:'crossover',...(tier?{tiers:[tier]}:{})},
      (q,p)=>primary.get(q).has(chosen) && (!tier || (q.tier!==undefined?q.tier:p.tier)===tier),'example');
    const crossing = ranked.find(id=>members.get(id).some(q=>required.get(q).size>1));
    const focus = crossing || chosen;
    const selected = new Set([focus]);
    const strict = q=>primary.get(q).has(focus)&&allOf(selected,q);
    check('Only '+label(focus),{focus:[focus],selectionMode:'strict'},strict,
      pool.some(q=>!strict(q))?'exclusion':'');
    check('Covered '+label(focus),{},q=>allOf(selected,q),'',selected);
    check('Build with '+label(focus),{focus:[focus],testTopicSelectionOnly:true,selectionMode:'crossover'},strict,'',new Set());
  }
  const each = study.controls();
  const field = key=>each.find(f=>f.key===key);
  const work = field('work')?.options.find(o=>pool.some(q=>q.practice_work===o.value || q.study_option===o.value || q.work?.title===o.value));
  const route = field('route')?.options.find(o=>pool.some(q=>q.route_title===o.value));
  if (sid === 'EDX_ALEVEL_MUSIC_9MU0') {
    for (const o of field('work').options) {
      check(o.label,{study:{work:o.value}},q => q.practice_work_options.some(w => w.title === o.value),'example');
    }
  } else if (study.isEnglish) {
    for (const p of [1,2]) for (let n=1;n<=5;n++) {
      check('Paper '+p+' Q'+n,{study:{skill:p+'.'+n}},q=>q.component==='8700/'+p && Number(q.question_number)===n,
        n===2?'example':'');
    }
  } else if (work) {
    const direct = q=>q.practice_work===work.value || q.study_option===work.value || q.work?.title===work.value;
    if (same(ids(pool.filter(direct)),ids(pool.filter(study.compile({work:work.value}).matches)))) {
      check(work.label,{study:{work:work.value}},direct,'example');
    }
  } else if (route) {
    const direct = q=>q.route_title===route.value;
    if (same(ids(pool.filter(direct)),ids(pool.filter(study.compile({route:route.value}).matches)))) {
      check(route.label,{study:{route:route.value}},direct,'example');
    }
  } else if (field('calculator')) {
    check('Non-calculator',{study:{calculator:'no'}},(q,p)=> q.calculator===false ||
      (sid.endsWith('J560') && ['02','05'].includes(p.paper_code)) || (sid.endsWith('8365') && p.paper_code==='1'),'example');
  } else if (sid.endsWith('7042')) {
    check('Interpretations',{study:{task:'Interpretations'}},q=>q.section==='Section A'&&q.option.startsWith('1'),'example');
  }
  const second = ranked.find(id=>id!==chosen && members.get(id).length < pool.length && !same(ids(members.get(id)),ids(members.get(chosen))));
  if (report.examples.filter(x=>x.kind==='example').length<2 && second) {
    check(label(second),{focus:[second],selectionMode:'crossover'},q=>primary.get(q).has(second),'example');
  }
  if (report.examples.filter(x=>x.kind==='example').length<2) {
    const p=byPaper.get(print[0].paper_id);
    check(p.title,{paperIds:[p.paper_id]},q=>q.paper_id===p.paper_id,'example');
  }
  if (!report.examples.some(x=>x.kind==='exclusion')) {
    const min=Math.min(...expected.map(x=>x[2]));
    const result=filterQuestionCards(pool,{learnedOnly:false,markBands:[{min:0,max:min-1}]},context,byQuestion);
    if (result.matches.length) fail('impossible tariff');
    addExample('Below smallest available tariff ('+min+')',[],{kind:'exclusion'});
  }

  // Check every displayed study option against the actual selectable rows
  // and group it independently. The exact semantic assertions are in tests/.
  const sets = new Map();
  for (const f of each) {
    const titles = new Set();
    report.filters[f.key]={name:f.label,options:f.options.length,decision:'Offer only where this narrows the course'};
    for (const opt of f.options) {
      const label = opt.label.trim().replaceAll('–','-').toLowerCase();
      if (titles.has(label)) fail('duplicate label',f.key,opt.value);
      titles.add(label);
      const request = {[f.key]:opt.value};
      const {matches} = study.compile(request);
      const ref = check(f.key+' · '+opt.value,{study:request},matches);
      if (!ref.length) fail('empty field',f.key,opt.value);
      const signature = digest(ref.map(r=>r[0]));
      if (sets.has(signature)) report.notes.push(['coincident cards',f.key,opt.value,...sets.get(signature)]);
      else sets.set(signature,[f.key,opt.value]);
      if (ref.length===expected.length && same(ref.map(x=>x[0]),expected.map(x=>x[0]))) report.notes.push(['whole pool',f.key,opt.value]);
      const cleared = study.change(request,f.key,'');
      if (Object.keys(cleared).length) fail('clear',f.key,opt.value);
    }
  }
  report.filters.general = {tiers,qualifications:codes,decision:'Keep topics, marks, progress and applicable exam filters. Suppress unavailable branches.'};

  // Repeat with each registered option and every official route.
  function scoped(name,preferences,keep) {
    const filtered=scopeBundle(bundle,{preferences});
    const qs=poolOf(filtered);
    const ref=pool.filter(q=>keep(q,byPaper.get(q.paper_id)));
    compare(name+' eligibility',ids(ref),ids(qs));
    const allowed=new Set(ids(qs));
    const scopedStudy=createStudyFilters(qs,byPaper,specIndex,subject);
    const results=filterQuestionCards(qs,{learnedOnly:false}, {...context,study:scopedStudy},byQuestion).matches;
    const picks=testEntries(qs,qs,byQuestion);
    compare(name+' selection',ids(picks),ids(results));
    for(const q of results) if ((q.part_ids||[q.question_id]).some(id=>!allowed.has(id))) fail('outside chosen option',name,q.question_id);
    report.choices.push([name,qs.length,results.length,digest(cards(results))]);
    if(!qs.length) report.notes.push(['empty route',name]);
  }
  for(const slot of setTextConfig(subject)?.slots || []) {
    const assigned=new Map(pool.map(q=>[q,optionIds(q,slot)]));
    for(const option of slot.options){
      const value=slotPick(slot)>1?[option.id]:option.id;
      scoped(slot.title+' · '+option.title,{setTexts:{[sid]:{[slot.id]:value}}},q=>{
        const ids=assigned.get(q);return !ids.length || ids.includes(option.id);
      });
      if (![...assigned.values()].some(options=>options.includes(option.id))) report.notes.push(['no specific tasks',slot.id,option.id]);
    }
  }
  for(const [level,routes] of Object.entries(subject.module_routes?.routes || {})) for (const route of routes) {
    const raw={levels:[level],routes:{[level]:route.code}};
    const set=new Set([...mandatoryModules(subject),...route.modules]);
    const sections=new Set(subject.module_routes.modules.filter(m=>set.has(m.id)).map(m=>m.sections?.[level]));
    scoped(level+' · '+route.code,{moduleRoutes:{[sid]:raw}},(q,p)=>{
      if ((q.qualification_code || p.qualification_code || q.spec_code || p.spec_code)!==level) return false;
      const module=q.module_id || (p.module_ids?.length===1?p.module_ids[0]:null);
      return module?set.has(module):q.primary_spec_points.length && q.primary_spec_points.every(id=>sections.has(specIndex.lineage(id).at(-1)?.id));
    });
  }
  save(path,report);
  return report;
}

const summary={sha,rule,courses:{},errors:0,checks:0};
for (const course of await getSubjects()) {
  const sid=course.subject_id;
  if (only.size && !only.has(sid) && !only.has(sid.split('_').at(-1))) continue;
  try {
    const r=await audit(course);
    summary.courses[sid]=[r.cards||0,r.examples.length,r.checks.length,r.library.length,r.choices.length,r.issues.length];
    summary.errors+=r.issues.length;
    summary.checks+=r.checks.length+r.library.length+r.choices.length;
    if(r.issues.length) console.log(sid,r.issues.length,JSON.stringify(r.issues[0]).slice(0,180));
  } catch(e) {
    console.error(sid,e.stack.slice(0,480));
    summary.errors++;
  } finally { invalidateContent(); }
}
if(!only.size) save(target+'/summary.json',summary);
console.log({courses:Object.keys(summary.courses).length,checks:summary.checks,errors:summary.errors});
if (summary.errors) process.exitCode=1;

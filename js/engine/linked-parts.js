// Linked parts: the parts of one printed question that build on each other's answers
// ("Use your graph to ...", "Hence ..."). They are offered as ONE question: one card, the
// question's introduction once, then every part with its own answer box and its own marks.
// Each part keeps its own record, attempts and mark scheme; only the display is grouped.
// Pure functions: no DOM, no storage.

const BRANCH_PREFIX = 'LINKED_BRANCH_';

// These published groups were retired after checking the printed context.
// Preserve their selected parts in drafts saved before the dependency correction.
const retiredGroups = new Map([
  ['LINKED_BRANCH_OCR_H556_2024_JUNE_01_Q18_a_ii', [
    'OCR_H556_2024_JUNE_01_Q18_a_i', 'OCR_H556_2024_JUNE_01_Q18_a_ii',
  ]],
  ['LINKED_OCR_H556_2024_JUNE_01_Q18_a_i', [
    'OCR_H556_2024_JUNE_01_Q18_a_i', 'OCR_H556_2024_JUNE_01_Q18_a_ii', 'OCR_H556_2024_JUNE_01_Q18_a_iii',
    'OCR_H556_2024_JUNE_01_Q18_a_iv_1', 'OCR_H556_2024_JUNE_01_Q18_a_iv_2',
  ]],
  ['LINKED_AQA_7367_2024_JUNE_01_Q18_U02', [
    'AQA_7367_2024_JUNE_01_Q18_U02', 'AQA_7367_2024_JUNE_01_Q18_U03', 'AQA_7367_2024_JUNE_01_Q18_U04',
  ]],
  ['LINKED_AQA_7367_2025_JUNE_01_Q12_U03', [
    'AQA_7367_2025_JUNE_01_Q12_U03', 'AQA_7367_2025_JUNE_01_Q12_U04',
  ]],
  ['LINKED_AQA_7367_2025_JUNE_3D_Q07_U02', [
    'AQA_7367_2025_JUNE_3D_Q07_U02',
    'AQA_7367_2025_JUNE_3D_Q07_U03',
  ]],
  ['LINKED_AQA_7367_2025_JUNE_3D_Q07_U04', [
    'AQA_7367_2025_JUNE_3D_Q07_U04',
    'AQA_7367_2025_JUNE_3D_Q07_U05',
  ]],
  ['LINKED_EDX_4PM1_2025_JUNE_01_Q09_U02', ['EDX_4PM1_2025_JUNE_01_Q09_U02', 'EDX_4PM1_2025_JUNE_01_Q09_U03']],
  ['LINKED_AQA_7402_2025_JUNE_03_Q01_1', [
    'AQA_7402_2025_JUNE_03_Q01_1',
    'AQA_7402_2025_JUNE_03_Q01_2',
  ]],
  ['LINKED_EDX_9MA0_2020_OCTOBER_01_Q11_U01', ['EDX_9MA0_2020_OCTOBER_01_Q11_U01', 'EDX_9MA0_2020_OCTOBER_01_Q11_U02']],
  ['LINKED_EDX_9MA0_2022_JUNE_32_Q04_U02', [
    'EDX_9MA0_2022_JUNE_32_Q04_U02', 'EDX_9MA0_2022_JUNE_32_Q04_U03', 'EDX_9MA0_2022_JUNE_32_Q04_U04',
  ]],
  ['LINKED_EDX_9FM0_2022_JUNE_P3D_Q03_U02', ['EDX_9FM0_2022_JUNE_P3D_Q03_U02', 'EDX_9FM0_2022_JUNE_P3D_Q03_U03']],
  ['LINKED_EDX_9FM0_2023_JUNE_P4D_Q08_U02', ['EDX_9FM0_2023_JUNE_P4D_Q08_U02', 'EDX_9FM0_2023_JUNE_P4D_Q08_U03']],
]);

// Old drafts can still name a group whose calculation and prior task
// are now resolved on their own. Retain exactly those formerly selected IDs.
for (const [paper, ...selections] of [
  ['EDX_1ST0_2019_JUNE_2H', 'Q08_P29 Q08_P30'],
  ['EDX_1ST0_2023_JUNE_1H', 'Q06_P22 Q06_P23'],
  ['EDX_4MA1_2020_NOVEMBER_1HR', 'Q11_U02 Q11_U03'],
  ['EDX_4MA1_2020_NOVEMBER_2H', 'Q10_U02 Q10_U03 Q10_U04'],
  ['EDX_4MA1_2021_JANUARY_1HR', 'Q11_U02 Q11_U03 Q11_U04'],
  ['EDX_4MA1_2022_JANUARY_1H', 'Q12_U02 Q12_U03 Q12_U04'],
  ['EDX_4MA1_2022_JUNE_2H', 'Q13_U02 Q13_U03 Q13_U04'],
  ['EDX_4MA1_2024_JUNE_2H', 'Q13_U02 Q13_U03 Q13_U04'],
  ['EDX_4MA1_2024_NOVEMBER_2H', 'Q13_U02 Q13_U03 Q13_U04'],
  ['EDX_4MA1_2025_JUNE_1HR', 'Q12_U02 Q12_U03'],
  ['EDX_4MA1_2025_JUNE_2H', 'Q13_U02 Q13_U03 Q13_U04'],
  ['EDX_4PM1_2020_JANUARY_01', 'Q09_U02 Q09_U03'],
  ['EDX_4PM1_2020_NOVEMBER_01R', 'Q05_U02 Q05_U03'],
  ['EDX_4PM1_2023_JUNE_02', 'Q07_U02 Q07_U04'],
  ['OCR_H433_2021_NOVEMBER_01', 'Q34_d Q34_e_i'],
  ['OCR_H557_2024_JUNE_03', 'Q01_b_ii Q01_b_iii Q01_c_ii'],
  ['AQA_7402_2017_JUNE_01', 'Q09_2 Q09_3'],
  ['AQA_7402_2018_JUNE_01', 'Q04_1 Q04_2'],
  ['AQA_7402_2018_JUNE_03', 'Q02_2 Q02_3', 'Q04_1 Q04_2'],
  ['AQA_7402_2023_JUNE_03', 'Q02_1 Q02_2', 'Q03_1 Q03_2 Q03_3'],
  ['AQA_7402_2024_JUNE_02', 'Q08_1 Q08_2'],
  ['AQA_7402_2025_JUNE_02', 'Q06_3 Q06_4'],
  ['AQA_7405_2025_JUNE_01', 'Q08_5 Q08_6'],
  ['AQA_8461_2018_JUNE_1H', 'Q02_2 Q02_3'],
  ['AQA_8461_2020_NOVEMBER_2H', 'Q04_2 Q04_3'],
  ['AQA_8461_2021_NOVEMBER_1F', 'Q09_1 Q09_2'],
  ['AQA_8461_2021_NOVEMBER_1H', 'Q03_1 Q03_2'],
  ['AQA_8461_2021_NOVEMBER_2F', 'Q03_3 Q03_4'],
  ['AQA_8461_2021_NOVEMBER_2H', 'Q05_2 Q05_3', 'Q07_5 Q07_6'],
  ['AQA_8461_2022_JUNE_1F', 'Q05_2 Q05_3'],
  ['AQA_8461_2022_JUNE_1H', 'Q03_2 Q03_3', 'Q07_3 Q07_4'],
  ['AQA_8461_2022_JUNE_2H', 'Q06_3 Q06_4', 'Q08_4 Q08_5'],
  ['AQA_8461_2023_JUNE_1F', 'Q04_6 Q04_7', 'Q06_4 Q06_5'],
  ['AQA_8461_2023_JUNE_1H', 'Q01_4 Q01_5'],
  ['AQA_8461_2023_JUNE_2H', 'Q07_1 Q07_2'],
  ['AQA_8461_SAMPLE_1F', 'Q09_4 Q09_5'],
  ['AQA_8461_SAMPLE_1H', 'Q01_4 Q01_5', 'Q09_3 Q09_4'],
  ['AQA_8461_SAMPLE_2H', 'Q06_2 Q06_3', 'Q09_2 Q09_3'],
  ['AQA_8462_2018_JUNE_1F', 'Q03_1 Q03_2', 'Q03_3 Q03_4', 'Q09_4 Q09_5'],
  ['AQA_8462_2018_JUNE_1H', 'Q02_4 Q02_5'],
  ['AQA_8462_2020_NOVEMBER_1F', 'Q05_7 Q05_8', 'Q09_3 Q09_4', 'Q10_4 Q10_5'],
  ['AQA_8462_2020_NOVEMBER_1H', 'Q02_3 Q02_4', 'Q03_4 Q03_5'],
  ['AQA_8462_2020_NOVEMBER_2F', 'Q09_3 Q09_4'],
  ['AQA_8462_2020_NOVEMBER_2H', 'Q02_3 Q02_4'],
  ['AQA_8462_2021_NOVEMBER_1F', 'Q01_6 Q01_7', 'Q09_1 Q09_2'],
  ['AQA_8462_2021_NOVEMBER_1H', 'Q02_1 Q02_2', 'Q07_7 Q07_8'],
  ['AQA_8462_2021_NOVEMBER_2F', 'Q06_3 Q06_4'],
  ['AQA_8462_2021_NOVEMBER_2H', 'Q09_3 Q09_4'],
  ['AQA_8462_2022_JUNE_1H', 'Q05_4 Q05_5'],
  ['AQA_8462_2022_JUNE_2F', 'Q04_4 Q04_5', 'Q09_3 Q09_4'],
  ['AQA_8462_2022_JUNE_2H', 'Q02_3 Q02_4'],
  ['AQA_8462_2023_JUNE_1F', 'Q09_4 Q09_5'],
  ['AQA_8462_2023_JUNE_1H', 'Q01_4 Q01_5', 'Q05_4 Q05_5'],
  ['AQA_8462_2023_JUNE_2F', 'Q05_4 Q05_5'],
  ['AQA_8462_2023_JUNE_2H', 'Q07_2 Q07_3'],
  ['AQA_8462_2024_JUNE_1F', 'Q03_1 Q03_2'],
  ['AQA_8462_SAMPLE_1F', 'Q07_4 Q07_5'],
  ['AQA_8462_SAMPLE_2F', 'Q04_2 Q04_3'],
  ['AQA_8462_SAMPLE_2H', 'Q03_1 Q03_2', 'Q07_1 Q07_2', 'Q09_5 Q09_6'],
  ['AQA_8463_2018_JUNE_2H', 'Q06_1 Q06_2'],
  ['AQA_8463_2020_NOVEMBER_1H', 'Q07_1 Q07_2'],
  ['AQA_8463_2021_NOVEMBER_1F', 'Q03_3 Q03_4'],
  ['AQA_8463_2021_NOVEMBER_2H', 'Q06_1 Q06_2'],
  ['AQA_8463_2023_JUNE_1H', 'Q04_1 Q04_2'],
  ['AQA_8463_2023_JUNE_2F', 'Q07_2 Q07_3'],
  ['AQA_8463_2023_JUNE_2H', 'Q06_1 Q06_2'],
  ['AQA_8463_2024_JUNE_1H', 'Q07_4 Q07_5'],
  ['AQA_8463_2024_JUNE_2F', 'Q07_7 Q07_8'],
  ['AQA_8463_2025_JUNE_2H', 'Q08_1 Q08_2', 'Q09_1 Q09_2'],
  ['AQA_8463_SAMPLE_2H', 'Q07_2 Q07_3', 'Q09_5 Q09_6', 'Q10_1 Q10_2'],
  ['AQA_8465_2018_JUNE_3F', 'Q04_2 Q04_3'],
  ['AQA_8465_2018_JUNE_3H', 'Q06_4 Q06_5'],
  ['AQA_8465_2020_NOVEMBER_1H', 'Q04_5 Q04_6'],
  ['AQA_8465_2020_NOVEMBER_2F', 'Q08_6 Q08_7'],
  ['AQA_8465_2020_NOVEMBER_2H', 'Q01_6 Q01_7'],
  ['AQA_8465_2020_NOVEMBER_3H', 'Q07_1 Q07_2'],
  ['AQA_8465_2020_NOVEMBER_4F', 'Q08_2 Q08_3'],
  ['AQA_8465_2020_NOVEMBER_4H', 'Q01_2 Q01_3'],
  ['AQA_8465_2021_NOVEMBER_1F', 'Q08_5 Q08_6'],
  ['AQA_8465_2021_NOVEMBER_1H', 'Q01_5 Q01_6', 'Q04_1 Q04_2'],
  ['AQA_8465_2022_JUNE_1F', 'Q03_2 Q03_3'],
  ['AQA_8465_2022_JUNE_2F', 'Q09_4 Q09_5'],
  ['AQA_8465_2022_JUNE_2H', 'Q02_4 Q02_5'],
  ['AQA_8465_2022_JUNE_4F', 'Q03_6 Q03_7'],
  ['AQA_8465_2023_JUNE_2H', 'Q04_2 Q04_3'],
  ['AQA_8465_2023_JUNE_4H', 'Q08_1 Q08_2'],
  ['AQA_8465_2024_JUNE_1H', 'Q05_3 Q05_4', 'Q09_2 Q09_3'],
  ['AQA_8465_2024_JUNE_4F', 'Q07_5 Q07_6'],
  ['AQA_8465_2025_JUNE_1H', 'Q06_1 Q06_2'],
  ['AQA_8465_2025_JUNE_2H', 'Q07_2 Q07_3'],
  ['AQA_8465_2025_JUNE_3F', 'Q09_4 Q09_5'],
  ['AQA_8465_2025_JUNE_3H', 'Q02_4 Q02_5'],
  ['AQA_8465_SAMPLE_1F', 'Q03_4 Q03_5'],
  ['AQA_8465_SAMPLE_2F', 'Q08_1 Q08_2'],
  ['AQA_8465_SAMPLE_2H', 'Q01_1 Q01_2'],
  ['AQA_8465_SAMPLE_3H', 'Q06_4 Q06_5'],
  ['AQA_8465_SAMPLE_4F', 'Q05_3 Q05_4'],
  ['AQA_8465_SAMPLE_4H', 'Q04_2 Q04_3'],
  ['AQA_8464_2018_JUNE_B1H', 'Q06_2 Q06_3'],
  ['AQA_8464_2018_JUNE_B2H', 'Q04_3 Q04_4'],
  ['AQA_8464_2018_JUNE_C2H', 'Q04_1 Q04_2', 'Q05_7 Q05_8'],
  ['AQA_8464_2018_JUNE_P2H', 'Q05_1 Q05_2'],
  ['AQA_8464_2019_JUNE_B1H', 'Q01_3 Q01_4'],
  ['AQA_8464_2019_JUNE_B2H', 'Q05_1 Q05_2'],
  ['AQA_8464_2019_JUNE_C1F', 'Q05_2 Q05_3'],
  ['AQA_8464_2019_JUNE_C2H', 'Q05_4 Q05_5'],
  ['AQA_8464_2019_JUNE_P1F', 'Q02_6 Q02_7'],
  ['AQA_8464_2019_JUNE_P1H', 'Q05_4 Q05_5'],
  ['AQA_8464_2020_NOVEMBER_C1H', 'Q06_1 Q06_2 Q06_3'],
  ['AQA_8464_2020_NOVEMBER_C2H', 'Q04_4 Q04_5'],
  ['AQA_8464_2020_NOVEMBER_P1H', 'Q05_4 Q05_5'],
  ['AQA_8464_2021_NOVEMBER_B2F', 'Q07_1 Q07_2'],
  ['AQA_8464_2021_NOVEMBER_B2H', 'Q02_1 Q02_2'],
  ['AQA_8464_2021_NOVEMBER_C1F', 'Q01_6 Q01_7', 'Q06_4 Q06_5'],
  ['AQA_8464_2021_NOVEMBER_C1H', 'Q01_4 Q01_5', 'Q06_2 Q06_3'],
  ['AQA_8464_2021_NOVEMBER_C2F', 'Q04_5 Q04_6'],
  ['AQA_8464_2021_NOVEMBER_C2H', 'Q04_5 Q04_6'],
  ['AQA_8464_2021_NOVEMBER_P1H', 'Q04_5 Q04_6', 'Q06_4 Q06_5'],
  ['AQA_8464_2021_NOVEMBER_P2H', 'Q06_1 Q06_2'],
  ['AQA_8464_2022_JUNE_B1H', 'Q05_5 Q05_6'],
  ['AQA_8464_2022_JUNE_B2F', 'Q05_2 Q05_3'],
  ['AQA_8464_2022_JUNE_B2H', 'Q01_2 Q01_3'],
  ['AQA_8464_2022_JUNE_C2H', 'Q03_4 Q03_5', 'Q05_4 Q05_5'],
  ['AQA_8464_2022_JUNE_P1H', 'Q05_1 Q05_2'],
  ['AQA_8464_2023_JUNE_B2H', 'Q06_3 Q06_4'],
  ['AQA_8464_2023_JUNE_C1H', 'Q04_4 Q04_5'],
  ['AQA_8464_2023_JUNE_C2F', 'Q01_6 Q01_7', 'Q02_2 Q02_3'],
  ['AQA_8464_2023_JUNE_C2H', 'Q06_6 Q06_7'],
  ['AQA_8464_2023_JUNE_P1H', 'Q05_1 Q05_2'],
  ['AQA_8464_2024_JUNE_B1F', 'Q07_2 Q07_3'],
  ['AQA_8464_2024_JUNE_B1H', 'Q02_2 Q02_3'],
  ['AQA_8464_2024_JUNE_C1F', 'Q06_2 Q06_3'],
  ['AQA_8464_2024_JUNE_C1H', 'Q01_2 Q01_3'],
  ['AQA_8464_2024_JUNE_C2H', 'Q04_1 Q04_2', 'Q06_6 Q06_7'],
  ['AQA_8464_2024_JUNE_P1H', 'Q06_2 Q06_3'],
  ['AQA_8464_2024_JUNE_P2H', 'Q03_5 Q03_6'],
]) {
  for (const selection of selections) {
    const ids = selection.split(' ').map(part => paper + '_' + part);
    retiredGroups.set('LINKED_' + ids[0], ids);
  }
}

export function retiredLinkedMembers(id, questionsById) {
  const parts = retiredGroups.get(id);
  return parts?.every((part) => questionsById.has(part)) ? parts : null;
}

/** Seed new branch drafts from the work originally saved against its individual parts. */
export function restoreBranchDrafts(drafts, questionsById) {
  for (const [partId, draft] of Object.entries(drafts)) {
    const branches = questionsById.get(partId)?.linked_group?.branches || [];
    for (const branch of branches) {
      if (branch.question_ids.includes(partId)) drafts[`${branch.id}:${partId}`] ??= { ...draft };
    }
  }
}

/**
 * Finds the linked groups in a subject's questions and marks every member.
 * A group contains only units connected by answer dependencies, including links between
 * printed question numbers on the same paper (e.g. AQA Psychology questions 21 and 22).
 * Each member gets `linked_group = { id, question_ids, position }` and
 * `dependency_spec_points` holding the other members' topics, so with "only topics I've
 * learned" the group is offered only when every one of its parts is learned.
 *
 * @param {Map<string, object>} questionsById  in printed order; replaced entries are written back
 * @param {Map<string, object>} papersById  holds the official alternative-answer groups
 * @returns {Map<string, string[]>} group id → member ids in printed order
 */
export function linkGroups(questionsById, papersById = new Map(), { includeSiblingParts = false } = {}) {
  const order = new Map([...questionsById.keys()].map((id, index) => [id, index]));
  const options = new Map();
  for (const paper of papersById.values()) {
    const choices = Array.isArray(paper.choice_groups) ? paper.choice_groups : [];
    choices.forEach((group, groupIndex) => {
      if (!Array.isArray(group)) return;
      group.forEach((option, optionIndex) => {
        for (const id of Array.isArray(option) ? option : [option]) {
          options.set(id, `${options.get(id) || ''}/${groupIndex}:${optionIndex}`);
        }
      });
    });
  }
  const parent = new Map();
  const dependencies = new Map();
  const find = (id) => {
    while (parent.get(id) !== id) {
      parent.set(id, parent.get(parent.get(id)));
      id = parent.get(id);
    }
    return id;
  };
  const union = (a, b) => {
    for (const id of [a, b]) if (!parent.has(id)) parent.set(id, id);
    const [ra, rb] = [find(a), find(b)];
    if (ra !== rb) parent.set(order.get(ra) < order.get(rb) ? rb : ra, order.get(ra) < order.get(rb) ? ra : rb);
  };
  for (const question of questionsById.values()) {
    const id = question.question_id;
    for (const dependencyId of question.depends_on_question_ids || []) {
      const dependency = questionsById.get(dependencyId);
      const validLink = dependency && dependency.paper_id === question.paper_id
        && order.get(dependencyId) < order.get(id) && options.get(id) === options.get(dependencyId);
      if (includeSiblingParts ? dependency : validLink) {
        union(id, dependencyId);
        if (!dependencies.has(id)) dependencies.set(id, []);
        dependencies.get(id).push(dependencyId);
      }
    }
  }
  if (!parent.size) return new Map();

  // Older saved selections used groups that included every sibling.
  if (includeSiblingParts) {
    const siblingsByParent = new Map();
    for (const question of questionsById.values()) {
      if (!question.parent_question_id) continue;
      const siblings = siblingsByParent.get(question.parent_question_id) || [];
      siblings.push(question.question_id);
      siblingsByParent.set(question.parent_question_id, siblings);
    }
    for (const id of [...parent.keys()]) {
      for (const sibling of siblingsByParent.get(questionsById.get(id).parent_question_id) || []) {
        union(id, sibling);
      }
    }
  }

  const groups = new Map();
  for (const id of parent.keys()) {
    const root = find(id);
    if (!groups.has(root)) groups.set(root, []);
    groups.get(root).push(id);
  }
  const result = new Map();
  const prerequisitesOfOtherParts = new Set([...dependencies.values()].flat());
  for (const members of groups.values()) {
    if (members.length < 2) continue;
    members.sort((a, b) => order.get(a) - order.get(b));
    const groupId = `LINKED_${members[0]}`;
    const contiguous = order.get(members.at(-1)) - order.get(members[0]) === members.length - 1;
    result.set(groupId, members);
    if (includeSiblingParts) continue;
    // Multiple terminal parts have independent follow-ups. Offer each with its own
    // prerequisite chain, preserving the component ID for saved and full-paper sessions.
    // A full paper can follow a coding question with a separately marked
    // screenshot from a local program. Keep the original group for the paper
    // and old attempts, but offer the program alone in custom practice.
    const split = members.filter((id) => !prerequisitesOfOtherParts.has(id)).length > 1
      || members.some(id => {
        const q = questionsById.get(id);
        return q.response_type === 'external_execution_evidence' && q.include_in_custom_pool === false;
      });
    const choices = [];
    const closures = new Map();
    if (split) {
      // Members are in printed order, so each dependency's closure is already known.
      for (const id of members) {
        const required = new Set([id]);
        for (const dependency of dependencies.get(id) || []) {
          for (const ancestor of closures.get(dependency)) required.add(ancestor);
        }
        const ids = members.filter((member) => required.has(member));
        closures.set(id, ids);
        if (ids.length > 1) choices.push({
          id: `${BRANCH_PREFIX}${id}`, root_id: groupId, target_id: id, question_ids: ids,
          contiguous: order.get(ids.at(-1)) - order.get(ids[0]) === ids.length - 1,
        });
      }
    }
    const sourceParts = new Map(members.map((id) => [id, questionsById.get(id)]));
    members.forEach((id, position) => {
      const question = questionsById.get(id);
      const prerequisites = closures.get(id);
      const points = new Set(question.dependency_spec_points || []);
      const requirements = { ...(question.textbook_requirements || {}) };
      for (const other of prerequisites || members) {
        if (other === id) continue;
        const sibling = sourceParts.get(other);
        for (const point of [...(sibling.primary_spec_points || []), ...(sibling.crossover_spec_points || [])]) points.add(point);
        for (const [point, requirement] of Object.entries(sibling.textbook_requirements || {})) requirements[point] ??= requirement;
      }
      questionsById.set(id, {
        ...question,
        linked_group: {
          id: groupId, question_ids: members, position, contiguous,
          ...(prerequisites ? { prerequisite_question_ids: prerequisites, branches: choices } : {}),
        },
        dependency_spec_points: [...points],
        ...(Object.keys(requirements).length ? { textbook_requirements: requirements } : {}),
      });
    });
  }
  return result;
}

const DIFFICULTY_ORDER = ['easy', 'medium', 'hard', 'extra_hard'];

/**
 * One entry standing for a whole linked group: the first part's paper details, the parts
 * in printed order, and their marks and time added together.
 */
const entries = new WeakMap();
export function groupEntry(groupId, questionsById) {
  if (!entries.has(questionsById)) entries.set(questionsById, new Map());
  const cache = entries.get(questionsById);
  if (!cache.has(groupId)) cache.set(groupId, buildEntry(groupId, questionsById));
  return cache.get(groupId);
}

function buildEntry(groupId, questionsById) {
  if (!String(groupId).startsWith('LINKED_')) return null;
  const isBranch = groupId.startsWith(BRANCH_PREFIX);
  const anchor = questionsById.get(groupId.slice(isBranch ? BRANCH_PREFIX.length : 'LINKED_'.length));
  const group = isBranch ? anchor?.linked_group?.branches?.find((choice) => choice.id === groupId) : anchor?.linked_group;
  if (group?.id !== groupId) return null;
  const parts = group.question_ids.map((id) => questionsById.get(id));
  if (parts.some((part) => !part)) return null;
  const first = parts[0];
  const hardest = parts.map((part) => part.difficulty).filter((d) => DIFFICULTY_ORDER.includes(d))
    .sort((a, b) => DIFFICULTY_ORDER.indexOf(b) - DIFFICULTY_ORDER.indexOf(a))[0] || first.difficulty;
  const union = (key) => [...new Set(parts.flatMap((part) => part[key] || []))];
  return {
    ...parts[0],
    question_id: groupId,
    linked_group: group,
    is_linked_group: true,
    parts,
    part_ids: parts.map((part) => part.question_id),
    marks: parts.reduce((total, part) => total + (part.marks || 0), 0),
    estimated_minutes: parts.reduce((total, part) => total + (part.estimated_minutes || Math.max(1, Math.round((part.marks || 1) * 1.2))), 0),
    difficulty: hardest,
    primary_spec_points: union('primary_spec_points'),
    crossover_spec_points: union('crossover_spec_points'),
    textbook_references: union('textbook_references'),
    part_label: partRange(parts, group.contiguous),
  };
}

function includedPrerequisites(questions) {
  const included = new Set();
  for (const question of questions) {
    for (const id of question.linked_group?.prerequisite_question_ids || []) {
      if (id !== question.question_id) included.add(id);
    }
  }
  return included;
}

function practiceGroup(question) {
  const group = question.linked_group;
  return group?.branches ? group.branches.find((choice) => choice.target_id === question.question_id) : group;
}

// A result card, an old full-group selection and a single score ID are not
// interchangeable when one prompt has several independent follow-ups.
export function restorePracticeSelection(ids, questionsById, pool) {
  const allowed = new Set(pool.map(q => q.question_id));
  const selected = new Set();
  for (const id of ids) {
    const q = questionsById.get(id);
    const key = q ? practiceGroup(q)?.id || id : id;
    const entry = questionsById.get(key) || groupEntry(key, questionsById);
    if (!entry) continue;
    if ((entry.part_ids || [key]).every(part => allowed.has(part))) selected.add(key);
    else if (entry.parts?.some(p => p.response_type === 'external_execution_evidence' && p.include_in_custom_pool === false)) {
      for (const part of entry.parts) {
        if (part.response_type === 'source_code' && allowed.has(part.question_id)) selected.add(part.question_id);
      }
    }
  }
  return [...selected];
}

/** "(a)–(d)" from the first and last part labels. */
export function partRange(parts, contiguous = true) {
  if (!contiguous) return parts.map((part) => part.part_label).filter(Boolean).join(', ');
  const first = String(parts[0]?.part_label || '').split(/[–-]/)[0].trim();
  const last = String(parts.at(-1)?.part_label || '').split(/[–-]/).at(-1).trim();
  if (!first) return '';
  return first === last ? first : `${first}–${last}`;
}

// Counts and results must pick the same representatives. In a branching
// question the shared prerequisite can also be practised on its own.
function forEachCard(questions, visit) {
  const seen = new Set();
  const prerequisites = includedPrerequisites(questions);
  for (const question of questions) {
    if (prerequisites.has(question.question_id)) continue;
    const group = practiceGroup(question);
    if (group && seen.has(group.id)) continue;
    if (group) seen.add(group.id);
    visit(question, group);
  }
}

export function countPracticeCards(questions) {
  let count = 0;
  forEachCard(questions, () => count++);
  return count;
}

/** Replace each group at its first matching position and keep independent questions. */
export function collapseLinked(questions, questionsById) {
  const out = [];
  forEachCard(questions, (question, group) => {
    out.push(group ? groupEntry(group.id, questionsById) || question : question);
  });
  return out;
}

/**
 * Collapses the filter engine's `locked` list the same way: a group is locked when any
 * part is, and it lists what each locked part still needs.
 */
export function collapseLocked(locked, questionsById) {
  const out = [];
  const index = new Map();
  const prerequisites = includedPrerequisites(locked.map((entry) => entry.question));
  for (const entry of locked) {
    if (prerequisites.has(entry.question.question_id)) continue;
    const group = practiceGroup(entry.question);
    if (!group) { out.push(entry); continue; }
    if (!index.has(group.id)) {
      const item = { question: groupEntry(group.id, questionsById) || entry.question, missing: [], partsMissing: new Map() };
      index.set(group.id, item);
      out.push(item);
    }
    const item = index.get(group.id);
    for (const id of group.target_id ? group.question_ids : [entry.question.question_id]) {
      item.partsMissing.set(id, entry.missing);
    }
    for (const id of entry.missing) if (!item.missing.includes(id)) item.missing.push(id);
  }
  return out;
}

/**
 * Question ids with every linked group completed and kept together in printed order, at
 * the position of its first member. Used when a set or test is started.
 */
export function expandLinkedIds(ids, questionsById) {
  const out = [];
  const seen = new Set();
  for (const id of ids) {
    const question = questionsById.get(id) || groupEntry(id, questionsById);
    // A saved whole-group ID refers to every printed member. The first
    // member's own (possibly one-part) prerequisite path is only for a raw ID.
    const members = question?.part_ids || question?.linked_group?.prerequisite_question_ids || question?.linked_group?.question_ids || [id];
    for (const member of members) {
      if (seen.has(member)) continue;
      seen.add(member);
      out.push(member);
    }
  }
  return out;
}

/**
 * Groups a session's questions into what the runner shows: a linked group whose members
 * follow each other is one item; everything else is an item of one question.
 * @returns {{ questions: object[], start: number, group: object|null }[]}
 */
export function runnerItems(questions) {
  const items = [];
  questions.forEach((question, index) => {
    const previous = items.at(-1);
    const groupId = question.linked_group?.id;
    if (groupId && previous?.group?.id === groupId) {
      previous.questions.push(question);
      return;
    }
    items.push({ questions: [question], start: index, group: groupId ? question.linked_group : null });
  });
  // Older sessions and full papers may have a partial group or a different order.
  return items.flatMap((item) => {
    if (!item.group || item.group.question_ids.every((id, index) => item.questions[index]?.question_id === id)) return [item];
    const branch = item.group.branches?.find((choice) => choice.question_ids.length === item.questions.length
      && choice.question_ids.every((id, index) => item.questions[index].question_id === id));
    if (branch) return [{ ...item, group: branch }];
    return item.questions.map((question, index) => ({ questions: [question], start: item.start + index, group: null }));
  });
}

# GPT-6.3 Astra GIGA AUDIT

## First review checkpoint · 17 December 2026

This is the first review copy of the PurePastPapers question and filter audit. It covers the work through [a80d5eaf](https://github.com/PurePastPapers/Purepastpapers/commit/a80d5eaf6c743851425d12083339b825e764d546) plus the audit tools and this report. The branch is `codex/question-bank-repair`. The production site remains unchanged by this checkpoint.

The audit began at `6da33076`. The branch incorporated upstream changes through `941699f1`. Comparing that version of main with the repair checkpoint gives the following file counts. Each pack can contain many questions and each asset file can hold many images. These are file counts, so they do not measure how many individual defects were found.

| Area | Changes through a80d5eaf |
| --- | ---: |
| Question packs | 3,382 across 145 bank folders |
| Asset catalogues | 3,260 across 130 bank folders |
| Report files | 160 |
| JavaScript files | 40 |
| Test files | 79 |
| Import, rendering and other tool files | 220 |
| All files including additional data, styles and documentation | 7,234 |

## What changed for students

| Practice task | Change and example |
| --- | --- |
| Find a specific question across years | AQA GCSE English Language 8700 has paper and question positions, skills, series and specimen handling. Paper 1 Q2 and Paper 2 Q3 support language analysis. Paper 2 Q2 is summary. |
| Practise a film comparison | Film Studies separates titles printed in a task from films eligible under the sitting's rules. In Eduqas A670QS June 2024 Component 1 Section A, Casablanca with Bonnie and Clyde qualifies. Casablanca with Vertigo fails the two-group rule. GCSE and OCR H410 have their own rules. |
| Revise a studied option | Search by set work, named poem, section, History route, skill, assessment format or practical where supported. Keep full components for paper revision. Clear incompatible sittings and preserve valid choices. Reduce duplicate controls. |
| Know what will appear in a test | Linked parts count as one activity with their combined marks. Support mutually exclusive options, full-paper routes, selected content, tiers, retakes and incomplete papers. Show omissions or source restrictions. |
| Start a later part independently | Supply printed tables, figures, formulae, data, extracts or passages when needed. Link genuine student work in question order and keep separate mark limits. Avoid treating every earlier sibling as compulsory. |
| Mark and review an answer | Restore lost response spaces, full methods, alternative approaches, examiner guidance, graphs and level descriptors. Separate marking material from prompts. Use verified report anchors and distinguish broader feedback from question-specific comments. |
| Return to previous work | Retain historical versions and check source and crop changes against saved test snapshots. Preserve previous group membership when linked tasks split. Protect published identifiers, totals and exclusions, with targeted corrections for confirmed errors. |

## Repair details by area

* **Maths, Further Maths and Statistics** — restored data sheets, earlier calculations, plotting space, legible indices and fractions, grouped methods, notes and appendix exemplars. A recent Pearson Maths and Further Maths batch covered 530 IDs in 133 papers. This included 59 cases of misplaced marking notes and removal of 124 publisher-address pages. Rebuilds of those papers and 149 focused tests passed.
* **Science** — restored missing scored parts, diagrams, multiple-choice options, working fields, units, practical references and formula sheets. Repaired numbering, examiner anchors, mark boundaries and handling of automatic awards. OCR and AQA corrections cover individual sciences and combined routes. The source checks distinguish a supplied value from a result the student must work out.
* **English, languages and humanities** — recovered writing and comparison choices, extracts, missing tasks, source material, reading ranges, resit labels, translation, audio references, essay grids and separate spelling, punctuation and grammar marks. Restored History options, Geography maps and reference booklets, Religious Studies assessment grids and Classics routes.
* **Creative and practical subjects** — restored set-text extracts and stage plans, listening scores and manuscripts, Media source links, Dance stimulus choices, PE supporting material, design drawings and worked examples. Preserved restrictions where a required public resource is unavailable.
* **Economics, Business, computing and vocational courses** — corrected topic selection, earlier calculations, charts, accounts, tables, networks, response headings, choice boundaries and shared instructions. In OCR H460, the topic review covered 240 tasks, with 78 corrected classifications, 14 crossovers and two required earlier parts.
* **Most recent OCR batch** — 976 corrected marking crops across 83 papers in Chemistry, Computer Science, Food and D&T. The changes include 941 stray heading strips and eight publisher pages. Other examples include the June 2025 H432/03 Q1(b) table and Q2(a)(i) structure, the June 2022 H446/02 Dijkstra table and the J310 drawing examples. Some crops needed more than one correction. The 83 rebuilds, 176 focused tests and 1,025 checks of saved versions passed.

## Evidence and limits

The pinned public inventory, checks of source references, decoded image checks, question and mark geometry, practice selections, saved versions, source review and importer replays are separate checks. An earlier full search run recorded **15,340 checks across 236 courses with zero search mismatches**. That was an intermediate run. Recheck the combined branch after the remaining changes. Automated screening cannot establish that every diagram, topic or answer is correct.

Three bounded delegated jobs were used during the initial sweep. Local scripts performed the bulk comparisons. Suggestions required source verification before repair. The private checklist, local evidence, PDF cache and working files stay outside the website.

The [audit scripts](../tools/question-audit/) cover catalogue structure, choices, searches, runtime cards, source references, image integrity, ink, order, gaps, illustrations, geometry, last pages and follow-up signals. The [printed row regression tests](../tests/printed-row-boundaries.test.mjs) give concrete examples. The handlers under [tools/boards](../tools/boards/) reproduce reviewed source regions. [Snapshot revisions](../js/engine/source-audit-snapshot-revisions.js) describe verified compatibility with earlier attempts.

## Open at this checkpoint

1. Check the standalone introductions and insert links for OCR J309 and J310, including the product-choice instructions for each sitting. Assign the June 2023 J310 Q3(e) continuation to its own prompt.
2. Reconcile the remaining OCR marking continuations, diagrams and cross-board image flags against the source pages. Record specific unresolved evidence where the source does not settle a case.
3. Refresh the combined catalogue, course results, search and choice comparisons, source and image checks, saved-work replay, public build, validation and full tests. Exercise answering, marking, saving, reopening and PDF export on phone, tablet and desktop.
4. Publish the final per-course findings in this branch after verification. This checkpoint does not certify the live site or authorize deployment.

## Change index

The following first-parent history lists each repair and upstream integration in order. Follow a commit to inspect its exact files and tests. The descriptions come from the individual commits.

| Commit | Change |
| --- | --- |
| [b8500ecd](https://github.com/PurePastPapers/Purepastpapers/commit/b8500ecd352fd838593883954595d6113d6a057b) | Find 8700 skills and eligible Film Studies combinations across sittings |
| [9cb5d027](https://github.com/PurePastPapers/Purepastpapers/commit/9cb5d027345445d91f05bb10858291c44d04fb81) | Restore AQA Further Maths Core and Mechanics context |
| [bb42ec2c](https://github.com/PurePastPapers/Purepastpapers/commit/bb42ec2c3c04e7c7a658a06d6a612f990c8c6e94) | Include complete Geography rubrics, feedback pages and shared responses |
| [b84b1bda](https://github.com/PurePastPapers/Purepastpapers/commit/b84b1bda9ee53b9544048ddd1de12f5489fe144d) | Keep both approved Biology 02.6 versions available to older exports |
| [ca9c3173](https://github.com/PurePastPapers/Purepastpapers/commit/ca9c3173786e6122fcc18b9424ec8f93d1acf628) | Restore Statistics data, grids and response dependencies, including the 1H data booklet |
| [a4ce87e0](https://github.com/PurePastPapers/Purepastpapers/commit/a4ce87e063d1fd3ab338b3ea04f545e4442cf05e) | Distinguish required working from printed context on seven AQA Further Maths papers |
| [ff0ccaaa](https://github.com/PurePastPapers/Purepastpapers/commit/ff0ccaaa6b0b6ba5755170f55cbb922a4688cbff) | Reopen verified Spanish specimen and Physics exports across two reviewed edits |
| [c249ac60](https://github.com/PurePastPapers/Purepastpapers/commit/c249ac60d7d1d1b4ac8ee7ad96b23c40de8e33f1) | Restore verified OCR science reference sheets and point J260/08 to the right paper |
| [5483818a](https://github.com/PurePastPapers/Purepastpapers/commit/5483818ab45b4e912f8da7dfa789782407550f3f) | Keep answer material in review and carry paper references into practice and PDF export |
| [6801a11b](https://github.com/PurePastPapers/Purepastpapers/commit/6801a11b9031d9b6fc9dd20ce400d27437b4ad08) | Place overlaid parts in declared paper order before linking or filtering |
| [63465f39](https://github.com/PurePastPapers/Purepastpapers/commit/63465f39b5b2d1a55527f5d177b16e57d5bca701) | Check the linked SPaG page in exported Geography mark schemes |
| [6fa53495](https://github.com/PurePastPapers/Purepastpapers/commit/6fa53495256b56a8ebdc46d6b00bb0b4847955a7) | Retain instructions below 361 Eduqas tariffs and keep unrelated prompts separate |
| [123a8964](https://github.com/PurePastPapers/Purepastpapers/commit/123a8964fa3742f98047e45771c7244dcec583af) | Recover Eduqas creative writing choices, separate reading extracts and match Section B rubrics |
| [194fe309](https://github.com/PurePastPapers/Purepastpapers/commit/194fe309b8b32c5d4fd5e0fc0a7e6da420a65009) | Keep four geography SPaG marks with the essay, restore choices and repair verified scheme and table boundaries |
| [d93a1405](https://github.com/PurePastPapers/Purepastpapers/commit/d93a1405862865612a6a9e3053343993b81df351) | Score both unseen literature sections, restore texts and include the shared assessment grids |
| [aa893d37](https://github.com/PurePastPapers/Purepastpapers/commit/aa893d3770338d99d285ab84fedc44df8aec7c9e) | Keep OCR Chemistry J248/02 available without an answer-leaking paper download |
| [96f6a882](https://github.com/PurePastPapers/Purepastpapers/commit/96f6a8829412ae076124ccf034ecd2ae8aca3753) | Match Eduqas language papers with reading folders, recordings and post-test transcripts |
| [3259d50c](https://github.com/PurePastPapers/Purepastpapers/commit/3259d50c2a8be93d97b9baccfebee582057eb850) | Restore OCR GCSE science numbering, full prompts and distinct marking rows |
| [ae710381](https://github.com/PurePastPapers/Purepastpapers/commit/ae7103812236900bfd2fd6e41b795effce272ce9) | Provide unscored OCR diagrams for standalone parts and pin new PDF context separately |
| [4759a43d](https://github.com/PurePastPapers/Purepastpapers/commit/4759a43d08085477f6d765f3e4a52b28aa7b4fda) | Link reviewed OCR science calculations and graph work without changing old selections |
| [50efa792](https://github.com/PurePastPapers/Purepastpapers/commit/50efa79261a1e1e24299226b37bac5fcf4d0ed11) | Reinstate Religious Studies options and general grids, restore five omitted tasks and flag an inconsistent official key |
| [d0d3f928](https://github.com/PurePastPapers/Purepastpapers/commit/d0d3f92880c0fb90aa84f653bd399b1a99375572) | Keep publisher warnings in exported schemes and allow grids after the marking notes |
| [61f21745](https://github.com/PurePastPapers/Purepastpapers/commit/61f21745a7d5d55bf6e24fd7f1d7381d1400f171) | Restore Sociology items, printed numbering and mutually exclusive section choices |
| [84ea3c55](https://github.com/PurePastPapers/Purepastpapers/commit/84ea3c55ca034a31ee1caa2437295322e04622d4) | Link Psychology marking pages instead of the tariff table and enforce three applications plus one controversy |
| [c049b232](https://github.com/PurePastPapers/Purepastpapers/commit/c049b232eca0286b71bc4a8664557b86734c5eff) | Pin boxed Sociology crops during regeneration before full-section fallback |
| [6cfc183b](https://github.com/PurePastPapers/Purepastpapers/commit/6cfc183b8b4d8369dbc344ace0581830422d516a) | Recover research methods marking guidance, personal investigation briefs and omitted chart or formula context |
| [ed9ebecb](https://github.com/PurePastPapers/Purepastpapers/commit/ed9ebecb80a1053a12e4c7e589af94ac38590685) | Match Media Studies options, online product lists, printed numbers and shared assessment grids to each sitting |
| [b399aeaf](https://github.com/PurePastPapers/Purepastpapers/commit/b399aeafcb1b74991fb54565b629e3701109856c) | Correct Literature set-text pairs, resit labels, essay choices and missing Shakespeare task |
| [05c9b3ca](https://github.com/PurePastPapers/Purepastpapers/commit/05c9b3ca947691885838a9dfa66730283b04be83) | Restore Pearson French and German translation, set works and written response choices across twelve editions |
| [ec2badad](https://github.com/PurePastPapers/Purepastpapers/commit/ec2badad238b7568f39b243e1c3fccadf03ca2bd) | Restore missing Pearson questions, separate marking tables and share Psychology formulae |
| [2838d06f](https://github.com/PurePastPapers/Purepastpapers/commit/2838d06f8acfa2df2601ed587ff15daa2123cb86) | Keep AQA Literature essays with writing marks, correct works and attach complete marking grids |
| [65a35023](https://github.com/PurePastPapers/Purepastpapers/commit/65a3502329a619651c45d95d81cec184478dc903) | Separate OCR Literature tasks and grids, share Latin passages and keep linked writing marks |
| [fe150ef7](https://github.com/PurePastPapers/Purepastpapers/commit/fe150ef70a5faf84d250b376eace7f50f4fe8a1d) | Prevent parent lookup cycles and preserve all scored point IDs on ten courses |
| [2eac2966](https://github.com/PurePastPapers/Purepastpapers/commit/2eac29664b9f66489b32fc65414e0e359d2b1f42) | Restore written responses on Pearson totals and reserve choice boxes for verified items |
| [7ee0c70e](https://github.com/PurePastPapers/Purepastpapers/commit/7ee0c70e5ac5cbf12d591ae9f28d877b829dbef3) | Identify the poems actually set in AQA and OCR comparison tasks |
| [7595defb](https://github.com/PurePastPapers/Purepastpapers/commit/7595defb92eb029f5c77937176f3590349e6fc1c) | Find tasks by work, skill, option, assessment format and repeated paper across years |
| [c80b6c46](https://github.com/PurePastPapers/Purepastpapers/commit/c80b6c465e37ee06a6c8dc6ada0d61368bd70fd9) | Count linked cards and combined marks in Practice and hide empty topic branches |
| [c982e5dd](https://github.com/PurePastPapers/Purepastpapers/commit/c982e5dd8e573ec612f19756fc4da14ef7ef5c2e) | Keep saved practice groups intact and separate full-paper programming evidence |
| [e5f2296b](https://github.com/PurePastPapers/Purepastpapers/commit/e5f2296b0fbc492f59d6df392d0ba896c48425e7) | Search the paper library by named option, series or specimen and restore selections |
| [e8ad7df3](https://github.com/PurePastPapers/Purepastpapers/commit/e8ad7df331213ab03e369bb3be74567bff935b06) | Count linked activities once in course option settings |
| [440c94d4](https://github.com/PurePastPapers/Purepastpapers/commit/440c94d484d3d6d3bdc5b7f095ca5c9a97981ce1) | Require a complete route before offering interactive papers or homework |
| [db4a06b9](https://github.com/PurePastPapers/Purepastpapers/commit/db4a06b97671af7116dfc22d1bc2c6c870c5d7bb) | Include both tiers of cross-discipline J260 practice in the science selector |
| [55ab210c](https://github.com/PurePastPapers/Purepastpapers/commit/55ab210c2c645db5ab8016969deddd577e69fc3b) | Recover OCR June 2025 editions, align marking grids and preserve duplicate-paper attempts |
| [8263dc58](https://github.com/PurePastPapers/Purepastpapers/commit/8263dc587686ee5b5a986e6cc667be14b29ecaee) | Require the missing public source before offering dependent tasks on 69 papers |
| [92d11b2b](https://github.com/PurePastPapers/Purepastpapers/commit/92d11b2b262f0081ec52f419f210a1ebaf0b37d6) | Catch truncated source notices and blacked-out tables, passages and images |
| [9ff33cd8](https://github.com/PurePastPapers/Purepastpapers/commit/9ff33cd8a1b368f57aa646e09941a60ffe578721) | Restore plotting grids, earlier calculations and printed specimen labels in AQA Statistics |
| [1dd8b47f](https://github.com/PurePastPapers/Purepastpapers/commit/1dd8b47f54cc0beeb9b10c2ed8bd51a9f65f5df4) | Restore four missing OCR History options and pair each response with its own evidence and level grid |
| [93deac27](https://github.com/PurePastPapers/Purepastpapers/commit/93deac270c46802279aa7807d83f0854ccc659d8) | Keep OCR extracts, choice lists and grading grids with the relevant literature and classics tasks |
| [b0ff60a4](https://github.com/PurePastPapers/Purepastpapers/commit/b0ff60a4eec65bd561e774daa5c4fd0248edbd65) | Link three dependent calculations and carry the residual graph and modelling context into standalone practice |
| [054b6a94](https://github.com/PurePastPapers/Purepastpapers/commit/054b6a94e9a3da3ef8a68d3fa36ed13e4c3719c2) | Format printed part labels once across practice, linked groups and new PDF references |
| [0f765438](https://github.com/PurePastPapers/Purepastpapers/commit/0f765438844532528b573888ac7a6db8e347a8ce) | Restore AQA GCSE language specimen exercises, matching mark rows, task filters and listening playback |
| [a82203f5](https://github.com/PurePastPapers/Purepastpapers/commit/a82203f5978e25c7f460501fa7c79e4b91ef5cf0) | Keep science response options, working diagrams and unit labels on their printed tasks |
| [440ee3b7](https://github.com/PurePastPapers/Purepastpapers/commit/440ee3b70dceb0760f4473146f64c7748184a9b5) | Separate precision and unit instructions from requests for earlier student work |
| [bfdcb102](https://github.com/PurePastPapers/Purepastpapers/commit/bfdcb102e3844fedb8af6db97bace81c0f6b23ec) | Keep all Economics choices together and isolate each official key cell |
| [198192f5](https://github.com/PurePastPapers/Purepastpapers/commit/198192f56794b594c6ef9b2351c4a977d989552c) | Restore printed science answer fields and keep preceding responses out of shared introductions |
| [e6c4bf31](https://github.com/PurePastPapers/Purepastpapers/commit/e6c4bf312aaa65746fc8b9a0d4cc7f937dbd423a) | Keep all four sets of Statistics specimen choices and the shared survey with their questions |
| [ab4996ff](https://github.com/PurePastPapers/Purepastpapers/commit/ab4996ff36a2d65c682d0a9134d8276b687a3dfc) | Keep the full A–D run with the Business tariff and stop before the next case |
| [278e2f25](https://github.com/PurePastPapers/Purepastpapers/commit/278e2f250a02e7beceb64e3e37bfd719fd667694) | Find printed choice tasks across boards without changing answer modes or marking |
| [a3d4997d](https://github.com/PurePastPapers/Purepastpapers/commit/a3d4997dcea70ab6f3b05b96ec028e2b4474e8dd) | Recover Geography graphs, scales, maps and photographs and isolate crops by document |
| [5c19e8f8](https://github.com/PurePastPapers/Purepastpapers/commit/5c19e8f85d83c4cb9fadcfb6f98062f342aec983) | Keep Pearson Geography and History marking rows, turns, diagrams and printed mark columns intact |
| [13e96b30](https://github.com/PurePastPapers/Purepastpapers/commit/13e96b30fb8427ca4cf8daf3919cec2270f79940) | Restore 59 printed tasks, link 122 writing scales and reconcile 166 Pearson paper choices |
| [b53b6fd5](https://github.com/PurePastPapers/Purepastpapers/commit/b53b6fd5423335257e16ad12a7f61d2bb76ab536) | Pace single Pearson History booklets from the printed shared time |
| [969324bc](https://github.com/PurePastPapers/Purepastpapers/commit/969324bc9c4cbb0500f3cac2914535f84277c7d8) | Supply the printed History sources and open Geography booklets at the correct PDF page |
| [9a07d378](https://github.com/PurePastPapers/Purepastpapers/commit/9a07d3788117948f86a4a2c43fad7c781c33a35f) | Separate four standalone Pearson parts while retaining the combined saved cards and correct History option tags |
| [52476cd3](https://github.com/PurePastPapers/Purepastpapers/commit/52476cd36053be8f7e088c68c6574d08f741ca19) | Reconcile Eduqas full-course RS tasks, Route B subparts, themes, grids and separate writing marks |
| [eb0deb84](https://github.com/PurePastPapers/Purepastpapers/commit/eb0deb844973d82f5aff7f6a9434ec51cb8c10ed) | Recover 518 AQA science parts, restore examiner anchors and complete 141 previously partial papers |
| [5728c4c8](https://github.com/PurePastPapers/Purepastpapers/commit/5728c4c86e91e2dd451c3bd1205a42887ee388fa) | Match fourteen electricity, matter, radiation and gas questions to the current AQA specification leaves |
| [93595f78](https://github.com/PurePastPapers/Purepastpapers/commit/93595f78dca370ae81e1345d309f7346a0a446b2) | Separate 56 missing tasks with split number glyphs, including graphs and linked calculations |
| [b30885fe](https://github.com/PurePastPapers/Purepastpapers/commit/b30885fe95aa1a62a0ed533530e7c7bb5d72ca7f) | Recover the complete 2018 Chemistry 2F paper using matching label and tariff outlines |
| [69f664b8](https://github.com/PurePastPapers/Purepastpapers/commit/69f664b891a4dd091d1c50ece2b72e94a8cd5515) | Anchor GCSE science examiner feedback to verified component, printed part or whole question headings |
| [5e3a6392](https://github.com/PurePastPapers/Purepastpapers/commit/5e3a6392657253f2b3578f91f9ee040f78bc4b03) | Respect publisher full-credit decisions in 20 papers and protect separate topic mastery and saved scores |
| [c4b87319](https://github.com/PurePastPapers/Purepastpapers/commit/c4b87319fb35b01ed2ce592f8587ec3f408827a0) | Keep science report source kinds and hosts in sync with the shared index builder |
| [b891b689](https://github.com/PurePastPapers/Purepastpapers/commit/b891b6891064196480f30b6cb96a978c3c7d2a71) | Fit course filters and search on the same row when space allows |
| [39abdbc2](https://github.com/PurePastPapers/Purepastpapers/commit/39abdbc2a9db4e3e3d9385586a1b214c69f67bfe) | Test saved revisions, explicit rights exclusions, group membership and the scope of SPaG feedback |
| [52c22565](https://github.com/PurePastPapers/Purepastpapers/commit/52c225656af0bb29640178d05d8c5d85b3d60c34) | Refresh reviewed choice searches for restored science tasks and withheld scoring items |
| [05130e5f](https://github.com/PurePastPapers/Purepastpapers/commit/05130e5f550b982bb3fc66df329a4c6b8655b43e) | Separate printed science tasks, restore clipped labels and supply the correct shared illustrations |
| [40ce1321](https://github.com/PurePastPapers/Purepastpapers/commit/40ce1321573f602ac06b31f886a163b9cbd98a98) | Isolate equation marking from the calculation and scope withdrawal and examiner notices to their own tasks |
| [8b5dd73e](https://github.com/PurePastPapers/Purepastpapers/commit/8b5dd73e7bf3a0f5448c293ee3dc9ecedfbcba19) | Find named AQA practicals and detailed Synergy topics by edition without changing mastery |
| [28625658](https://github.com/PurePastPapers/Purepastpapers/commit/28625658041a5b8098a7da9aca5b7108b251c05a) | Remove unrelated source pages from Environmental Science and replay each marking decision |
| [dc3b08b5](https://github.com/PurePastPapers/Purepastpapers/commit/dc3b08b57b31f7a1df196f2b0e39195339988bc4) | Restore the second El Niño task and name each source exclusion on five partial papers |
| [95e300da](https://github.com/PurePastPapers/Purepastpapers/commit/95e300da2cd3ba6cd984582fe1558962e00d96fb) | Keep Pearson RS descriptors with their essays and restore the printed part schemes for 216 papers |
| [5d91950f](https://github.com/PurePastPapers/Purepastpapers/commit/5d91950f9f85b566ee421cbbe209637939e034ff) | Restore Electronics marking columns, correct task boundaries and supply missing circuit and graph pages |
| [e9c2928b](https://github.com/PurePastPapers/Purepastpapers/commit/e9c2928bc9ebe542bca2e095730bc552e0f0f06a) | Show AQA Drama extracts and level grids in every written part without carrying the next task |
| [52752161](https://github.com/PurePastPapers/Purepastpapers/commit/52752161471f99b45a1ecf2772358bc42d6e7ece) | Pair every OCR Religious Studies essay with its own guidance and both complete assessment grids |
| [541407af](https://github.com/PurePastPapers/Purepastpapers/commit/541407afea5309382b0bd04e4f1fc12b530a71a4) | Keep OCR GCSE Maths guidance through the closing table rule and remove adjacent row fragments |
| [5186c289](https://github.com/PurePastPapers/Purepastpapers/commit/5186c2890cf7aae63edc974d5abc4ac6c0e4079b) | Restore the chart and brain diagram tasks in GCSE Psychology and separate neighbouring marking rows |
| [f11144f9](https://github.com/PurePastPapers/Purepastpapers/commit/f11144f9b33022d0e37bea1bb2228cff40664d23) | Recover Printed Applied Science equations, option rows, labelled answer spaces and the preceding context |
| [6b5db5c8](https://github.com/PurePastPapers/Purepastpapers/commit/6b5db5c88c4eb2d6017c77de0785d5a6a8ed693b) | Keep PE diagrams, answer options and marking rows with the right task and link excluded movements |
| [a3723f40](https://github.com/PurePastPapers/Purepastpapers/commit/a3723f40b04873e3f0dac203106879ba13dbb862) | Attach Pearson Citizenship source booklets and restore wrapped options and essay instructions |
| [07907806](https://github.com/PurePastPapers/Purepastpapers/commit/07907806652513ae7aac539f988b030d917ea1e5) | Show missing computer science tables, flowchart and trace grids on the right question |
| [4b6e02d0](https://github.com/PurePastPapers/Purepastpapers/commit/4b6e02d0e728580e5a5a319312c43f0fcabf06f5) | Preserve reviewed vocational groupings, historical IDs and marks across source-checked rebuilds |
| [705199e5](https://github.com/PurePastPapers/Purepastpapers/commit/705199e51b216599dc3936e2b4e27a465db50015) | Keep Business accounts and graphs with the tasks using them and name whole table questions |
| [f452e89f](https://github.com/PurePastPapers/Purepastpapers/commit/f452e89fdf31c13801d7e63f24cfb3bb0ca2fb52) | Restore paired IT response headings and let Sport students write diagram labels |
| [0a9b6208](https://github.com/PurePastPapers/Purepastpapers/commit/0a9b620877c4abee3d12b1965fa7fc657201ce4c) | Restore Design and Technology drawing grids and full tables and reconcile the 2021 timber tariff |
| [aa8cf306](https://github.com/PurePastPapers/Purepastpapers/commit/aa8cf306bb21a83cc0a2eefd933a72ac472cbf02) | Open the official question at the first displayed page after a crop moves |
| [59ab724a](https://github.com/PurePastPapers/Purepastpapers/commit/59ab724a0d6df5aabd5bf23b3b9d68c1d6431cec) | Pair all Drama set texts with their printed extracts and isolate the marking guidance for each part |
| [d1e14649](https://github.com/PurePastPapers/Purepastpapers/commit/d1e14649009eba0ff7193cf5f6dc33045ca3cdd1) | Bring scores, dictation manuscripts, response tables and correct listening guidance to GCSE Music |
| [b632b915](https://github.com/PurePastPapers/Purepastpapers/commit/b632b915e7ba6ff1d48bf5dfdc90081b6225a172) | Supply both Astronomy reference pages and restore the missing astronomical objects and diagrams |
| [fa024c74](https://github.com/PurePastPapers/Purepastpapers/commit/fa024c74630df980ab84aac67ff28900474d6f17) | Restore PE tables, diagrams and assessment rows with distinct labels and mark limits |
| [403da408](https://github.com/PurePastPapers/Purepastpapers/commit/403da408f687e5ad0d6bc8fd8584f3f7f231d4e5) | Map GCSE Statistics to numbered answers and bring forward the data each part needs |
| [f824dddf](https://github.com/PurePastPapers/Purepastpapers/commit/f824dddfb65c62abc3e179ea898af94722fcf057) | Carry referenced Psychology tables, star patterns, grids and labelling diagrams through page turns |
| [c2298292](https://github.com/PurePastPapers/Purepastpapers/commit/c229829275eed901ac5e01248cf7cce95b523ddd) | Bring OCR Science plotting grids and response diagrams to the first part needing them |
| [676ba35d](https://github.com/PurePastPapers/Purepastpapers/commit/676ba35d5f147efe9d834cb1c9a239e3d5d46084) | Show the Economics case studies and Drama stage plans alongside each standalone task |
| [cb932630](https://github.com/PurePastPapers/Purepastpapers/commit/cb932630735151f89276c8a1f3659fb2275fef5e) | Restore Dance options and stimulus links and reproduce individual Economics answers |
| [93f99a71](https://github.com/PurePastPapers/Purepastpapers/commit/93f99a71144662cc843665d89ccec64945551fe4) | Recover D&T diagrams, marking illustrations and supporting tables with printed part boundaries |
| [d3fef07f](https://github.com/PurePastPapers/Purepastpapers/commit/d3fef07f298f29eceba17fdf09a73bf5c3b4593b) | Restore OCR worked designs, PE levels and science rows through their printed ends |
| [c9b47cfe](https://github.com/PurePastPapers/Purepastpapers/commit/c9b47cfed4dc37422ff8bf4cd44efb7462b1cade) | Include Pearson’s example network with the IT 3(a) marking grid |
| [478a70ca](https://github.com/PurePastPapers/Purepastpapers/commit/478a70ca4541dded8dfc7883533ed865c553be8e) | Keep Further Pure solutions with their own rows, worked graphs and alternate methods |
| [46a9dc74](https://github.com/PurePastPapers/Purepastpapers/commit/46a9dc7467808cc595dd196934c19f132ab4665c) | Show shared roman-numbered tasks and provide the graph before asking students to use it |
| [939f3cec](https://github.com/PurePastPapers/Purepastpapers/commit/939f3cecefbb17ba65fea01c4faa24f08fdc1e2a) | Return missing subrows, diagrams and alternative methods to Pearson Maths schemes |
| [d10b79a3](https://github.com/PurePastPapers/Purepastpapers/commit/d10b79a384d585d329cfffcbc56ddc764e3cf345) | Recover worked decision tables and complete alternatives in Further Maths |
| [dc99162e](https://github.com/PurePastPapers/Purepastpapers/commit/dc99162e4625dc2f18554b17eccf8f50e2724302) | Reattach GCSE Maths alternatives, Venn diagram and final awards across page breaks |
| [975f6d0e](https://github.com/PurePastPapers/Purepastpapers/commit/975f6d0ed484bffa6e1c6ba66fe7c403921a134d) | Clarify scheme totals and give standalone Maths parts the earlier result they use |
| [2d893da5](https://github.com/PurePastPapers/Purepastpapers/commit/2d893da530619b0b2d9df0be0e4d32b107074aa4) | Show the plotted examples, calculation awards and alternative comparison in GCSE science |
| [8cd05d77](https://github.com/PurePastPapers/Purepastpapers/commit/8cd05d772ef3697266b3dff82af44ac905e0dfbc) | Remove following Biology answers from full schemes and restore high first lines |
| [4f9f060e](https://github.com/PurePastPapers/Purepastpapers/commit/4f9f060efbf8e64b0ffeeeda314a51001dcb642c) | Align Physics multiple-choice keys to table rules and keep the first calculation step |
| [52eb7242](https://github.com/PurePastPapers/Purepastpapers/commit/52eb724242eaf6e6708b17bf4abd34b8fa9bc0b1) | Keep Media definitions available while holding tasks with no required extract |
| [50e86d98](https://github.com/PurePastPapers/Purepastpapers/commit/50e86d98318d0c564458a33de9da4b4a12915379) | Give GCSE Media the missing covers and spreads, separate specimen marking grids |
| [dd9b99fe](https://github.com/PurePastPapers/Purepastpapers/commit/dd9b99fe3cf72f3b7994850381192e96439eb667) | Include the official Figure 1 reference for A-level Media analysis and comparison |
| [0fbee247](https://github.com/PurePastPapers/Purepastpapers/commit/0fbee247c351ba042cb45e6128dc59c0c7950ce6) | Integrate upstream whole-test marking before combined bank verification |
| [2cd2e7c5](https://github.com/PurePastPapers/Purepastpapers/commit/2cd2e7c5ae599642732380687c858522548b6360) | Anchor Ancient History marking grids to printed headings instead of level numbers |
| [729cffbb](https://github.com/PurePastPapers/Purepastpapers/commit/729cffbbc6592efe76df28708d3269146cd1491c) | Return Classical Civilisation answers and guidance to the correct section |
| [542dca3a](https://github.com/PurePastPapers/Purepastpapers/commit/542dca3a2d7485148bfb5ccfe9962f2b7488d0e8) | Carry the printed OCR insert and shared question introductions into standalone practice |
| [205791d1](https://github.com/PurePastPapers/Purepastpapers/commit/205791d1e525b029446ab138ce8ee2051d70ac37) | Put Eduqas tick boxes and reading line ranges inside their own questions |
| [d760e76c](https://github.com/PurePastPapers/Purepastpapers/commit/d760e76cae9b9a3928f208747b70c17de2f05dcc) | Keep the complete Statistics work area on the required earlier part |
| [897baeda](https://github.com/PurePastPapers/Purepastpapers/commit/897baedac9a7031f6a0f11ede9df37331ad0e444) | Keep complete fractions, integral limits and printed method conditions in Maths practice |
| [69c9fbe0](https://github.com/PurePastPapers/Purepastpapers/commit/69c9fbe0e412d288f20f7ba0f63ba66142fbda6b) | Keep Further Maths notation intact across shared setups, lead-ins and scoring boundaries |
| [1c047559](https://github.com/PurePastPapers/Purepastpapers/commit/1c047559e0c8af206433fde7db1f396c09babe4d) | Render International GCSE reviews from the page box used for measurement |
| [99b58922](https://github.com/PurePastPapers/Purepastpapers/commit/99b58922e3f04d69014ab6c5ae5c68b3fb17a95f) | Cover every scored Roman numeral and restore the complete shape marking rows |
| [c76467d0](https://github.com/PurePastPapers/Purepastpapers/commit/c76467d01b7fdd18f98615ee5b3e74c7ac7ea129) | Preserve shared printed information when moving scored instructions into the task |
| [7eb70ddf](https://github.com/PurePastPapers/Purepastpapers/commit/7eb70ddf6f821448969b1a76af01f930d0f418d2) | Restore new printed setups and keep adjacent International Maths tasks separate |
| [611d0ef2](https://github.com/PurePastPapers/Purepastpapers/commit/611d0ef238e224793cda45816cb36bb3403b9e10) | Give each graph reading its own route from the completed table and restore facing-page setups |
| [07fe85c8](https://github.com/PurePastPapers/Purepastpapers/commit/07fe85c82ff77c42b60f16df607be69ae0ffcee3) | Separate successive transformation grids and keep graph tails with their axes |
| [861d7154](https://github.com/PurePastPapers/Purepastpapers/commit/861d7154c705084f2dac500ff44eb52934b66a08) | Carry original vectors, curves and figures into standalone Further Pure tasks |
| [5af872d1](https://github.com/PurePastPapers/Purepastpapers/commit/5af872d146cda34fd32935047f1a4920a5022abb) | Give Further Pure tasks the printed figures, intermediate functions and required calculations |
| [b0af9bc2](https://github.com/PurePastPapers/Purepastpapers/commit/b0af9bc2d742df618fb5ed388791ac67f6c6bd2a) | Keep one usable grid per Further Pure graph and carry point and curve data through the calculation |
| [e992c586](https://github.com/PurePastPapers/Purepastpapers/commit/e992c5866332e81d041d9cdfb53ca6dbc7a457e8) | Supply the formula sheet section cited by Further Pure trigonometry tasks |
| [6381072f](https://github.com/PurePastPapers/Purepastpapers/commit/6381072f1f9b0bffdff57036b7a7bf609fc172a9) | Follow explicit frequency tables, factorisations and plotted curves through International Maths |
| [d41cd31e](https://github.com/PurePastPapers/Purepastpapers/commit/d41cd31e98745da0f8fca32a5b67c766773c3f5b) | Match nested Further Pure labels to the distinct worked answers and alternatives |
| [e5ae095e](https://github.com/PurePastPapers/Purepastpapers/commit/e5ae095e2a334f0fed97bd08433a4c915b8d4b9f) | Integrate main’s AI practice editions with official filters, paper choices and earlier context |
| [28ba04f0](https://github.com/PurePastPapers/Purepastpapers/commit/28ba04f06c13589b28f829dbb2216a137c8583bb) | Clear only incompatible exam sittings when switching question sources |
| [b1074f52](https://github.com/PurePastPapers/Purepastpapers/commit/b1074f52276706b0d49fb15481f2570d5d4c4d40) | Restore the printed data, grids and linked calculations for GCSE Maths tasks |
| [e04a322c](https://github.com/PurePastPapers/Purepastpapers/commit/e04a322cd5cac0d8d60256793921b3ed5ebe6848) | Preserve numerators, superscripts and vector notation in closely spaced GCSE Maths parts |
| [8c336223](https://github.com/PurePastPapers/Purepastpapers/commit/8c3362236d0babaceac32b9b264f3b2b81403119) | Preserve essay choices and account for withheld AQA source tasks on partial papers |
| [343b85a8](https://github.com/PurePastPapers/Purepastpapers/commit/343b85a82a15decb1246a48148a9e938b8cb7256) | Offer the printed Appraising routes, timing and set-work filters in Eduqas Music |
| [2228c419](https://github.com/PurePastPapers/Purepastpapers/commit/2228c419b36f51607591fbe6ddd298a8828ab809) | Restore two German tasks and separate 14 reading, translation and transcript sections |
| [8e317598](https://github.com/PurePastPapers/Purepastpapers/commit/8e31759841828c3f9c225be07d962b6a72401fd1) | Match Pearson Music essays to the printed set work and its area of study |
| [dfb88702](https://github.com/PurePastPapers/Purepastpapers/commit/dfb88702223a87ae343ee4d7922896238da8a8b0) | Recover 36 printed OCR tasks, repair displaced solutions and exclude two missing business cases |
| [aba60e40](https://github.com/PurePastPapers/Purepastpapers/commit/aba60e40df77b9e28d2c01aceb9a879cfaaa7955) | Include current paper timer and flashcard changes before final bank checks |
| [75eb4d94](https://github.com/PurePastPapers/Purepastpapers/commit/75eb4d94d8ee0cf6b1fc5f7cd7c5808983c49e74) | Attach matching OCR Maths exemplars, alternative methods and page-turn guidance |
| [6741200b](https://github.com/PurePastPapers/Purepastpapers/commit/6741200b92a6dc838ef6ee2a234e385ba2b9d535) | Show omitted paper questions, curriculum changes and source limits before practice |
| [262d7958](https://github.com/PurePastPapers/Purepastpapers/commit/262d79582c1ef708e0eface79bf6ef8d28b51efc) | Restore the 2022 Music scores and match AQA analysis questions to works, pages and exam tracks |
| [117f47a3](https://github.com/PurePastPapers/Purepastpapers/commit/117f47a346b5bac7d041db2dd86118c8a891bc48) | Complete both OCR Geography option banks with the printed SPaG grids and case study endings |
| [add4be89](https://github.com/PurePastPapers/Purepastpapers/commit/add4be898e4a9647db50c5e6c38bcddada0d30bc) | Put verified formulae, Chemistry tables and data sheets into practice and PDF exports |
| [5aa5df9d](https://github.com/PurePastPapers/Purepastpapers/commit/5aa5df9d3627d19583ef816593bfd6b6879e2479) | Open Eduqas embedded maps and resource booklets and escape literal plus signs in WJEC scheme URLs |
| [a9028361](https://github.com/PurePastPapers/Purepastpapers/commit/a90283616482956ae7045622baf308ba67ebcaa8) | Merge remote-tracking branch 'origin/main' into codex/question-bank-repair |
| [3a7842a5](https://github.com/PurePastPapers/Purepastpapers/commit/3a7842a5a62f2953c3bce3e62ab23341c13c4070) | Restore AQA Media tasks with verified Figure 1 links and count only accessible marks |
| [d85c24f3](https://github.com/PurePastPapers/Purepastpapers/commit/d85c24f38cbf4b8ce878df73e06a10a626ea4496) | Restore 47 full OCR Classics routes and label each depth study from the printed cover |
| [cfbb6f2e](https://github.com/PurePastPapers/Purepastpapers/commit/cfbb6f2ef6555f5c2c4f33d829e60d3528ad7683) | Explain missing questions on source-restricted and partially reviewed papers |
| [66d81111](https://github.com/PurePastPapers/Purepastpapers/commit/66d81111dd0393667b6efcef52331eaa52f74d05) | Keep both carried answers and stop OCR Business marking rows at the printed rules |
| [38dc2b37](https://github.com/PurePastPapers/Purepastpapers/commit/38dc2b37259bb368af6c32dc7f7f75ed7c114832) | Restore cropped OCR diagrams and remove duplicate stems across six courses |
| [cb9c6ed4](https://github.com/PurePastPapers/Purepastpapers/commit/cb9c6ed4a08d2fcb55f6a701063db00c578de3bb) | Restore OCR instructions, standalone graphs and complete mathematical notation in six courses |
| [f42e2b35](https://github.com/PurePastPapers/Purepastpapers/commit/f42e2b355424e109c5515e51661939dc218fd3f7) | Correct 127 OCR maths topics against tasks and schemes and reject off-tier predictions |
| [65a94cdd](https://github.com/PurePastPapers/Purepastpapers/commit/65a94cdd4ea64db04c6d36ce612925e6dc33cc49) | Keep complete AQA maths method rows and stop Politics schemes at the last marking line |
| [e5d2de7b](https://github.com/PurePastPapers/Purepastpapers/commit/e5d2de7b9b7086fa66edf75a271e3682c1d191ad) | Refresh OCR Sociology specimens against the current combined booklets |
| [6b5ae579](https://github.com/PurePastPapers/Purepastpapers/commit/6b5ae579e90fceb4973568e37d1f90c950af7911) | Restore OCR B lab data, shared diagrams, graph grids and calculation prerequisites |
| [e20bce37](https://github.com/PurePastPapers/Purepastpapers/commit/e20bce379efe74f91d114ecc29cd2ce345b0d50c) | Keep earlier selections when a group splits or starts at a different prerequisite |
| [dbf1f62f](https://github.com/PurePastPapers/Purepastpapers/commit/dbf1f62fbbc1b126a3c51832125e9b7d046e4c17) | Restore OCR practical grids, PE photographs, geology maps, statistics tables and design tasks |
| [6ec36572](https://github.com/PurePastPapers/Purepastpapers/commit/6ec36572eb78ae17a45f39d9bc5d17485ffc51b5) | Keep the Biology table caption and remove adjacent text at eight printed boundaries |
| [a61a7c3a](https://github.com/PurePastPapers/Purepastpapers/commit/a61a7c3a12dedd1440b63bfd289d1d2fe5b577b9) | Keep full Pearson answers, notes, elevations and table headers with the correct part |
| [9ed730f5](https://github.com/PurePastPapers/Purepastpapers/commit/9ed730f5996db4b93817965eb005066fae5f08ef) | Keep complete method notes, shared networks and worked matrices in their printed marking rows |
| [b43b851e](https://github.com/PurePastPapers/Purepastpapers/commit/b43b851e4ae61c23467aa1b6058a527472202efe) | Use the true beginnings of AQA Further Maths rows for geometry and mark accounting |
| [892a994c](https://github.com/PurePastPapers/Purepastpapers/commit/892a994c54b9e1ee8c8377c85328dd73c51014cc) | Isolate AQA Level 2 worked solutions, restore both quadratic steps and drop orphan headings |
| [92588c62](https://github.com/PurePastPapers/Purepastpapers/commit/92588c6244838619b6283c3a46954a8b1cac3df1) | Validate J560 prompt and topic reviews separately from scheme rows |
| [0c1aabe5](https://github.com/PurePastPapers/Purepastpapers/commit/0c1aabe5d18de262e018fa1bb28e8082c0016e4d) | Keep full OCR Maths methods and attach exemplar guidance to its printed response |
| [2b449255](https://github.com/PurePastPapers/Purepastpapers/commit/2b4492552ed4181ed55eca8892137783c14e2f18) | Merge remote-tracking branch 'origin/main' into codex/question-bank-repair |
| [687680e9](https://github.com/PurePastPapers/Purepastpapers/commit/687680e98cb8ce94f1f70d001bbde1e159dcc024) | Finish AQA Statistics diagrams, mark rows and notes, and restore four Further Maths methods |
| [2a46c529](https://github.com/PurePastPapers/Purepastpapers/commit/2a46c5298e16b2611507c3eb61ad81791d9e8e97) | Restore AQA science continuations and include the scheme in A-level rebuilds |
| [9e753fbb](https://github.com/PurePastPapers/Purepastpapers/commit/9e753fbbe560c4b8e07db89218c2647b84f2f03c) | Include Pearson Further Pure Maths marking notes and alternatives beyond the final total |
| [51cb6d3d](https://github.com/PurePastPapers/Purepastpapers/commit/51cb6d3df2165897d3c4da4d7c5215fc5c8022cc) | Restore AQA science graphs, structures and circuit diagrams for standalone practice |
| [dce8a66f](https://github.com/PurePastPapers/Purepastpapers/commit/dce8a66f1b2c078f5d0816eddfa098e81aa001c7) | Retain OCR specimen structures and maps, isolate shared introductions and link the rate calculation |
| [c0dfdb28](https://github.com/PurePastPapers/Purepastpapers/commit/c0dfdb283b210b8d68fc3b8874f987d928e0de4c) | Keep Pearson example designs, feedback loops and charts with their marking criteria |
| [6f4fb6ac](https://github.com/PurePastPapers/Purepastpapers/commit/6f4fb6ac003bab918d26d84443f9956d482d3b25) | Separate Product Design tasks and retain their data, tariffs, topics and worked graphs |
| [4281d448](https://github.com/PurePastPapers/Purepastpapers/commit/4281d4489b581aba81725adbb5d6bf81e7ce45cf) | Keep Synergy answer labels and equations with the right task and remove stray writing spaces |
| [e4245d18](https://github.com/PurePastPapers/Purepastpapers/commit/e4245d183c8db5eab18828fec0b2059964a4370f) | Restore incomplete science equations, worked steps and units for standalone practice |
| [a35f48cb](https://github.com/PurePastPapers/Purepastpapers/commit/a35f48cbb98432cfce9ad1b0aa379a2aaf6ebf95) | Attach PE data and diagrams to the printed question and keep completed graph examples |
| [bbddb961](https://github.com/PurePastPapers/Purepastpapers/commit/bbddb9613bc71e88d50ce25efeff8c0b3ff2028b) | Restore GCSE Economics graph paper and calculation fields, separating question 20 from 21 |
| [60669ff9](https://github.com/PurePastPapers/Purepastpapers/commit/60669ff9b3cbcba922de5f4da902336f8c336248) | Keep the Boston Matrix, four options and both break-even charts in Business practice |
| [db8bd4f4](https://github.com/PurePastPapers/Purepastpapers/commit/db8bd4f4433c1c5a4a8fde4e67c5b93f1e80307c) | Restore A-level solution diagrams and retain reviewed Further Maths prompts on regeneration |
| [02c5265a](https://github.com/PurePastPapers/Purepastpapers/commit/02c5265a44f3b9fbe3d5b74fd95dba09e682ee81) | Reunite printed maths workspaces with their questions and preserve matrix headers |
| [f44068d2](https://github.com/PurePastPapers/Purepastpapers/commit/f44068d2f5427884d62eea7ce752cae132fb788c) | Restore worked illustrations and music notation in thirteen AQA mark schemes |
| [5a1e1e79](https://github.com/PurePastPapers/Purepastpapers/commit/5a1e1e795093739979d076bf3c92d731217dbf27) | Recover nineteen OCR science figures and remove contact pages and orphan table headings |
| [af1e1172](https://github.com/PurePastPapers/Purepastpapers/commit/af1e11721985d706ff157cbc40eee69050cc00e1) | Separate OCR Economics options and pair each essay with its printed guidance and common levels |
| [16639853](https://github.com/PurePastPapers/Purepastpapers/commit/1663985389d8541d2fc6347490cb2bc6eb5c9056) | Correct OCR Economics topics from the task and link the relationship analysis |
| [0b2133a0](https://github.com/PurePastPapers/Purepastpapers/commit/0b2133a0325b9b1532711a7851533c1f14d5bb43) | Keep Pearson Economics and Business diagrams, allocations and continuation guidance with their own tasks |
| [1decc4f3](https://github.com/PurePastPapers/Purepastpapers/commit/1decc4f3c228b6c89e15f7946217d8c17492946c) | Restore International Maths appendix graphs, separate transformation answers and include alternative methods |
| [7532bb57](https://github.com/PurePastPapers/Purepastpapers/commit/7532bb57c1df090c76ee3659c404518f97252dc0) | Restore OCR Further Maths shaded alternatives and attach each examiner example to its named part |
| [d6c12914](https://github.com/PurePastPapers/Purepastpapers/commit/d6c1291444a0383f9bf607ceb80165306c52688a) | Match GCSE Maths appendix exemplars to the correct parts and explain the misnumbered factor trees |
| [d80cf9ba](https://github.com/PurePastPapers/Purepastpapers/commit/d80cf9ba2fa52c9696e6f3aaebf1309c7cef1090) | Return the finite series example to its proof and recover the labour market diagram |
| [a3daa565](https://github.com/PurePastPapers/Purepastpapers/commit/a3daa565aef397724bc119dd9bffe6a6eef566f1) | Match Further Maths notes to the printed part letters and restore complete networks and charts |
| [a80d5eaf](https://github.com/PurePastPapers/Purepastpapers/commit/a80d5eaf6c743851425d12083339b825e764d546) | Restore the printed OCR answer rows for Chemistry, Computer Science, D&T and Food |

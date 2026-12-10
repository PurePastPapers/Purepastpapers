# International GCSE History 4HI1, Cambridge IGCSE and OxfordAQA catalogues: handover

Added 9 December 2026 on the owner's request (site board-request form: Pearson Edexcel International
GCSE History, OxfordAQA English (both Language and Literature, owner's choice), Cambridge French and Drama).

## Pearson Edexcel International GCSE History (`EDX_IGCSE_HIST_4HI1`, slug `edxighist`)

All 42 public booklets, June 2019 to November 2025, including variant R sittings and the 2021-22
split booklets (1A/1B/2A/2B; the "B" Paper 1 booklets are adapted, one question for 30 marks).
1,491 scored parts, each with its own crop and its own mark scheme (the part's indicative content plus
the paper's generic level descriptors for that part). June and November 2026 are gated by Pearson.

Left out: November 2020 Paper 1R Question 4 (its scheme prints "(c)(i)" over both essays; now read as
(c)(ii), so it builds) and June 2023 Paper 1R Question 8 (the published scheme stops after 8(a));
recorded in the paper's `excluded_questions`.

Specification: `data/specs/EDX_IGCSE_HIST_4HI1.json` from `tools/igcsehist/build_spec.py SPEC_PDF`
(Issue 5, February 2026): 21 options (D1-D8 depth studies, A1-A5 investigations, B1-B8 breadth
studies), 105 key topics, ids `EDX_IGCSE_HIST_<option>_<n>`.

Tags are rule-based (no model): option from the printed heading; key topic by date overlap with the
key topic's dates plus wording overlap with its title and content ("You may use" bullets weigh more).
Dated (c) essays keep the other key topics their dates cover as crossover points. Lead check of a
random 30 parts: 29 right (the miss, an Ostpolitik question, was fixed by weighting title words).

Choices: Paper 1 is two options (choice_choose 2; 1 for the adapted B booklets); Paper 2 one
investigation and one breadth study. Options with a (c) choice are listed twice in the choice group,
once per essay, sharing (a) and (b). Option picker in `js/config/set-texts.config.js` (pick two depth
studies, one investigation, one breadth study).

    python3 tools/boards/edexcel/intl_inventory.py --only 4HI1
    python3 tools/igcsehist/inventory.py --cache SOURCES
    python3 tools/igcsehist/build.py --sources SOURCES
    python3 tools/igcsehist/package.py
    python3 tools/assets/compact.py --slug edxighist
    python3 tools/boards/apply_fragments.py data/imports/edxighist

## Cambridge IGCSE French 0520, Cambridge IGCSE Drama 0411, OxfordAQA 9270 and 9275

Catalogue subjects (`tools/intlcatalogue/register.py`): specs are the syllabus skill and topic areas,
papers are the boards' public PDFs to sit whole, with mark schemes. Cambridge's public pages list only
the June 2024 series and specimens (the archive is on the School Support Hub, behind a login, not
used); OxfordAQA's page lists only November 2021 English Language Paper 1, and no Literature paper.
French: June 2024 Papers 11, 21, 41 and the 2021 specimens 1, 2, 4 (listening audio is on Cambridge's
page). Drama: June 2024 Paper 11 and the 2022 specimen, with the pre-release material linked.
Split into Practice questions on the owner's rule (9 Dec: every subject added goes into Practice)
by `tools/intlcatalogue/build_banks.py --sources DIR`: 7 papers, 48 whole-question units with their
own scheme crops; French Listening stays a whole paper (needs the recording). Drama questions link the
pre-release PDF; OxfordAQA Q5 shows the earlier passage lines. The 2021 French specimen schemes are
turned upright first (`<name>-rot90.pdf`, pypdf rotate 90). Hosts www.cambridgeinternational.org
and www.oxfordaqa.com were added to the cloud environment's allowed hosts.

Board values: `Cambridge`, `OxfordAQA` (display names in `js/ui/views/landing.js` and the waitlist).
Course map migration: `supabase/migrations/20261209160000_course_subjects_sync.sql` (apply to the live database).

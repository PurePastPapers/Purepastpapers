# Paper and Practice remediation — lane 3

Priority PR #91 is merged in main at 6f1452f76b7282911f8b2712cf0a14bdc33c0376 (branch head 43fe215c805c931a3891c4de022a1001b17ffbe2). Feature branch: `audit/03-student-experience-timing`. Grade dependency: #94 (`a67fde5bc196c906559deecc9a1c3bcfd9efd1fe`). Lane 1 owns serial merge and deployment. No production verification is claimed here.

## Implemented

- One anchored title rule removes only a recognised leading month/series and the actual paper year plus adjacent separator. Both page heading and board-source fallback use it. Source identity is unchanged. Inventory found zero leading separator artefacts after this rule.
- Practice modes depend on usable official scoring entries, including required resources, linked dependencies and positive marks. Catalogue availability loads asynchronously with distinct loading/error states; empty subjects keep their identity. Written empty banks show a subject/board/level-prefilled waitlist. Art shows its no-written-exam explanation and official resources. Existing papers and specifications remain reachable. A scoped tier/module/science with no entries gets selection guidance.
- Partial papers with explicit partial metadata or unresolved exclusions cannot start a full sitting. A choice-aware assessment release can supply `coverage_status: complete` plus an accurate `available_marks >= total_marks`. Retry/restart is guarded. Old attempts/resumes/reviews remain accessible. Manual score logging explicitly refers to a complete paper sat externally.
- Mobile DOM/tab order places official paper resources before long question lists. Desktop columns remain. Long multipart labels stay together and action rows wrap on phones.
- Standard/+25%/+50% time allowances snapshot base minutes, adjustment, effective milliseconds and backward-compatible effective minutes. Retry keeps the allowance without applying it twice. Countdown/overtime uses the adjusted exact deadline. Custom-test question selection and exported source duration remain unchanged.
- Subject and Data Hub mistake shortcuts use latest valid lost-mark attempts and eligible linked entries. Hub all-subject view gives scoped subject choices. Mistake routes use their own Practice storage key, preserving normal saved filters.
- `paperGrade` and `boundaryMarks` from #94 drive new session results, complete external logs and displayed boundary marks. Grade basis/source/notional flag is saved. History uses saved basis and never promotes an older grade when today's paper data changes. Raw-only subjects remain raw-only without a matching table.
- Problem-report integration uses only public board/qualification/subject/paper/question/ref and public reproduction URL. Single, grouped, demo and review displays are wired. Links remain hidden until lane 2 supplies a verified `links.contact(params)` route.

## Dependencies and limits

- Lane 2: expose `links.contact(params)` only after a usable contact form/inbox is verified. Params: `kind=question`, `board`, `qualification`, `subject`, `paper`, `question`, `reference`, `url`. Receiving form must allow the student to describe wrong question/crop/scheme/missing context. No private session identifier, answer, ink, mark or email is sent automatically. Add the shared privacy collection notice beside submit in `js/ui/board-waitlist.js`.
- Lane 4: no verified real raw boundary rows are populated yet in #94. This branch integrates its tested API, not invented source thresholds. New sessions and manual logs show a grade only when the raw boundary source matches the exact paper. Previously stored grades without board evidence remain in saved data and the views show their marks. Its source-access blocker remains theirs.
- Recorded local full test run before the final review corrections: 507 tests; 474 pass, 32 fail at browser startup, 1 optional skip. Playwright's binary is absent; `/usr/bin/chromium` exists but its target `/usr/lib/chromium/chromium` does not. No browser installation or alternate browser automation is used. Managed preview is occupied by another session and was left running. Desktop/mobile/zoom and production workflows are pending.
- GitHub CI at 03c1f9d76047201bdb01e5be78e9c2ecd5537abc passed npm test and npm run validate; its optional browser checks do not replace the remaining browser acceptance journeys.
- Production check after #91 merged: the live GCSE History Practice deep link still showed the previous empty-bank screen. The deployed commit is not established and #91 is not yet production-verified. No learner marks or answers were changed.
- Data validation: 38 subjects, 1,562 catalogue papers, 22,619 total question records; zero errors, 75 inherited coverage warnings. See `AUDIT-STUDENT-INVENTORY.md` for distinct official/eligible counts. Optional hidden demo records are not eligible official practice.

## Remaining acceptance checks

1. Guest → subject → paper → Practice; populated, official specimens, empty bank and both Art subjects. Simulate a failed content fetch and verify it is not labelled empty. Submit a disposable waitlist request with Edexcel/Eduqas prefill once collection notice is integrated.
2. Keep Practice individual/test mode across subjects. Check Foundation/Higher, Further Maths modules, AS selection, grouped marks and a filter with zero matches. No cross-subject filters or question IDs may leak.
3. Compare full, sample/resource-only, choice-heavy and real AQA GCSE Geography / Edexcel GCSE Business partial papers. Deep links and retries must not create unsupported new sittings; historical review and external score logs stay usable.
4. At 320, 390 and 1280 px plus zoom: long Q2(b)(i)–(ii) labels, no horizontal overflow, resources first in narrow reading/tab order, desktop columns preserved.
5. Start a 75-minute paper at 0/25/50%; effective limits 75:00 / 93:45 / 112:30. Pause/resume, refresh, background, exact expiry, overtime, restart and retry. Check original PDF timing stays unchanged.
6. Make several marked mistakes, correct one by retaking, leave one unmarked, and answer an unrelated subject. Subject and Hub shortcuts show only the correct latest lost-mark entries. Normal saved Practice filters survive the shortcut.
7. Match a verified raw-grade row at the exact threshold and one mark below in manual log, completed session and Hub. Notional/indicative/legacy/raw-only labels remain distinct. Reopen an old attempt without grade_basis: it stays unverified.
8. Once contact is integrated, report a single and multipart question from guest/mobile/review; confirm only the listed public fields enter the form and typed answers/ink/marks/private identifiers are absent.
9. Lane 1: merge dependencies serially, run CI, record the actual Cloudflare production SHA and repeat the changed journeys there before marking release verified.

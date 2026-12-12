# AQA Synergy marking evidence, June 2025

This review covers 17 existing written parts in five GCSE Combined Science: Synergy papers. The verifier checks all eight June 2025 Foundation and Higher papers. Re-extraction and visual review matched each admitted part to the official prompt, tariff and scheme row. Published WebP bytes are pinned individually, and the verifier checks the rerendered pixels, exact asset roles, required context and model image limits. It only counts complete sets.

| Paper | Admitted parts |
| --- | ---: |
| 8465/1F | 2 |
| 8465/1H | 1 |
| 8465/2F | 0 |
| 8465/2H | 0 |
| 8465/3F | 5 |
| 8465/3H | 4 |
| 8465/4F | 0 |
| 8465/4H | 5 |

On base bb97ba0f, Synergy rises from zero to 17 eligible indexed parts out of 2,755. Sitewide the catalogue rises from 39,748 to 39,765 eligible parts out of 119,231. Individual Questions, Build a Test and paper review use the same exact evidence.

Visual review rejected cropped-out statements, an omitted multiple-choice answer, missing comparisons and shared context that included text from the preceding part. For example, 1F Q05.4 lacks the statement being completed, 1H Q05.4 lacks the correct option, and 2H Q04.5 needs the earlier graph. These remain available for self-marking where the site offers it. Existing holds for other subjects stay in force.

Reproduce the evidence using the [AQA assessment archive](https://www.aqa.org.uk/subjects/science/gcse/science-8465/assessment-resources) and the canonical image bundles:

    python tools/ai-marking-review-synergy.py /tmp/ppp-synergy-pdf-cache --fetch > /tmp/ppp-synergy-review.js
    cmp /tmp/ppp-synergy-review.js js/data/ai-marking-synergy-review.js
    node tools/ai-marking-catalogue.mjs > /dev/null
    node --test tests/ai-marking-synergy.test.mjs

The resolved question, scheme and context hashes are checked server-side before provider use. Leave the existing authorization, model and usage controls in place. After Verify, stage the Edge and frontend changes together using the established release process and use a synthetic entitled account to test one exact reviewed part in each user flow. The local browser regression uses simulated scores. For rollback, restore the previous Edge bundle and revert the frontend commit. Existing accepted marks are retained.

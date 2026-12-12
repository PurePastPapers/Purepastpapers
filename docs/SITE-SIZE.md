# Site size and image catalogues

PurePastPapers deploys through Cloudflare Workers Builds using `wrangler.jsonc` and
`.assetsignore`. Run `node --test tests/site-size.test.mjs` to check the static asset count
against the 20,000-file Free plan limit and the largest asset against the 25 MiB per-file limit.
See [Cloudflare Workers limits](https://developers.cloudflare.com/workers/platform/limits/).

## Audit measurement (12 December 2026)

- **Tracked published assets:** **15,282 files** (`6,325,219,853 bytes` / `6,032.20 MiB`), down from 15,508 files (`6,185.75 MiB`) after deleting 12 orphaned examiner-report `.webp` images and excluding `.agents/`, `assets/references/`, Node-only `js/vendor/flashcards/sql-wasm-node.cjs`, staged `EDX_IAL_MATH_YMA01` (`edxialmaths`), and 24 unindexed `edxurdu` (`1F`) / `ocrgcselatin` (`03`/`04`) files in `.assetsignore`.
- **Build-time data cache (`tools/perf/build-data-cache.mjs`):** adds **690 files** (`689` hashed files in `data/cache/` + `data/cache-manifest.json`, ~`275.7 MiB` total; heaviest subject pack bundle `EDX_IGCSE_MATH_4MA1` at `10.58 MiB`).
- **Total deployed to Cloudflare Workers:** **15,972 files** (`4,028` files of headroom under the `20,000`-file cap enforced by `tests/site-size.test.mjs`).
- **Largest single file:** `data/gcsegeog-assets/AQA_8035_2023_JUNE_01.json` (`10,400,790 bytes` / `9.92 MiB`), well below Cloudflare's `25 MiB` per-file limit.
- **Image catalogues:** all `5,689` published `data/*-assets/*.json` catalogues use lossless WebP (`VP8L`, 0 PNGs). Newer text-heavy/humanities subjects with >45 KiB/image averages remain candidates for `python3 tools/assets/compact.py --slug <subject>`.

## Previous audit measurement (28 November 2026)

The combined release plus explicit deployment-metadata exclusions measures
3,420 deployable asset files and 1,432,754,437 bytes. The largest file remains
`data/gcsegeog-assets/AQA_8035_2023_JUNE_01.json` (10,400,789 bytes), below 25 MiB.
These measurements include the local Supabase SDK and its distribution notices,
and exclude build/review inputs. Wrangler consumes `_headers` and `_redirects` as
configuration; explicit exclusions keep the repository budget count aligned with
that behavior. Build state and local environment inputs are also excluded.
`npx wrangler deploy --dry-run --outdir /tmp/ppp-wrangler-dryrun` passed with
Wrangler 4.169.0 without uploading. Its “Read 5724 files” line counts the recursive
filesystem listing before ignore filtering, not published assets. These are
checkout/dry-run results, not a Cloudflare production deployment confirmation.

`data/imports/` is excluded except `maths/textbook-question-links.json`, which is
still fetched by textbook mode through `data/subjects.json`. The regression test
asserts that declared textbook runtime files, the SDK and licence notices exist
and are deployable, and that representative review inputs stay excluded. The
server-side `/supabase` rule is root-anchored so it cannot hide the browser SDK
under `js/vendor/supabase`. Import inputs remain tracked in Git.

## Previous GitHub Pages deployment

GitHub Pages published reliably up to **1 GB**. From the GCSE science deploy on 17 November 2026 the upload was 1.33 to 1.40 GB, and every
deploy log warned "Uploaded artifact size ... exceeds the allowed size of 1 GB. Deployment
might fail." Questions then showed blank on the live site (reported for A-level and GCSE
Maths), although every pack and catalogue in the repository was intact and rendered locally.

`tools/assets/compact.py` brings the site back under the limit:

- black-and-white crops are re-encoded as lossless WebP with 8 grey levels (16 where a crop
  has shaded areas); text and diagrams look the same as the source render;
- colour crops, photographs and micrographs are left byte-for-byte;
- empty "introduction" crops (`context.stem_image_url` with no ink) are removed, with their
  catalogue entries; they showed as an empty box above 353 parts;
- each asset's `sha256` and the `image_assets` counts in `data/imports/*/coverage.json` are
  updated, so the bank tests keep checking every crop.

Result: catalogues 1.84 GB down to 1.06 GB of JSON, about 0.83 GB as uploaded to Pages.

**After an import or a `tools/parts/refine.py` run that rewrites catalogues, compact its
assets with `python3 tools/assets/compact.py --slug SUBJECT`.** This keeps catalogue downloads
small and removes empty introduction crops. Check the published assets after deployment.

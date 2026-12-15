# Worker build settings and a separate storage proposal

## What was verified

The [production check on 8176aa14](https://github.com/PurePastPapers/Purepastpapers/commit/8176aa14c3b5f433cb2c0b5290981f84c531e8b6/checks) reports a successful Workers Builds job for `purepastpapers` on `main`. The Worker name and branch agree with `wrangler.jsonc` and `PROJECT_NOTES.md`. This establishes the observed build, without certifying the live branch dropdown or current deployment.

The available GitHub rules and check contexts showed no requirement for a preview check. The direct protection endpoint was unavailable to this reviewer. A new main commit, `0147baee`, also triggered a check named `Workers Builds: purepastpapers`. This was an unrelated navigation update. The two jobs in [Verify](../../../.github/workflows/verify.yml) use local servers and do not consume preview URLs. Both succeeded on this **baseline**. Recheck protection before disabling previews. If Workers Builds becomes a required status, resolve the dependency with the owner first. Keep all GitHub validation and Supabase automation enabled.

No authenticated Cloudflare API or dashboard controls were available. No settings were applied, no preview was triggered and no deployment was requested.

## Settings to apply with dashboard access

1. In Workers & Pages, open **purepastpapers**. Under **Settings → Build**, verify the connected repository is **PurePastPapers/Purepastpapers**, root directory is the repository root, and **Branch control → Production branch** is **main**. Stop if the project or branch differs.
2. In **Branch control**, clear **Enable Preview Builds**. Save. Leave the production deploy command, existing preview model and Wrangler configuration intact. If a **Set up Worker Previews** banner appears, skip it. That flow can change the preview model irreversibly.
3. In **Build watch paths**, keep **Include** at `*`. Enter these **Exclude** patterns separately.

   ```text
   docs/*
   tests/*
   supabase/*
   .github/*
   .claude/*
   designs/*
   tools/boards/*
   tools/seed/*
   tools/reports/*
   tools/parts/*
   README.md
   PROJECT_NOTES.md
   PPP MANIFESTO.md
   Ideas 4 humans.md
   ```

The named folders and root notes are excluded from published output by [the asset rules](../../../.assetsignore). The [cache command](../../../tools/perf/build-data-cache.mjs) reads those rules and the registered JSON, curriculum, textbook and pack files. It imports `tools/perf/assets-ignore.mjs`, `tools/perf/landing-totals.mjs`, the content repository and student modules, including their JS dependencies. Keep all of `tools/perf/`, `js/`, `data/`, assets, public pages, CSS, fonts, package and lock files, `_headers`, `_redirects`, Wrangler and ignore files watched. In particular, `data/imports/maths/textbook-question-links.json` is a live input and `js/vendor/supabase/` ships to the browser. Do not exclude `tools/*` or `*.md` globally. The site ships a Markdown licence.

With these settings a docs-only push to main skips a build. A change to a watched path in the same push still builds. A non-main push should keep Verify active without a Worker preview. Observe the next ordinary events without artificial pushes. Cloudflare documents exceptions for empty pushes, 3,000 or more file changes, or 20 or more commits, so one production build is a target, not a guarantee. Record the prior dashboard values before editing and restore them if a real site change fails to trigger.

[Branch controls](https://developers.cloudflare.com/workers/ci-cd/builds/build-branches/) · [Watch path matching](https://developers.cloudflare.com/workers/ci-cd/builds/build-watch-paths/)

## R2 follow-up only

The full Git tree at `8176aa14` contained 20,268 tracked files. Applying the same Git exclusion test as [the size regression](../../../tests/site-size.test.mjs) left 15,307 files totalling 6,344,896,965 bytes before cache generation. The local build added 690 files totalling 289,818,025 bytes. These are logical file sizes, before compression or upload deduplication.

| Published group | Files | Bytes |
| --- | ---: | ---: |
| Question and scheme catalogues under data/*-assets | 5,690 | 5,810,769,489 |
| Question packs and index | 5,717 | 400,048,113 |
| Generated data cache and manifest | 690 | 289,818,025 |
| Examiner reports and images | 2,893 | 77,778,530 |
| Other assets under assets/ | 38 | 31,840,674 |

The largest catalogue directories are fmaths-assets (157,884,804 bytes), edxighist-assets (133,491,638), aqahist-assets (130,680,855), biology-assets (129,881,659), edxrsb-assets (125,910,710) and gcsegeog-assets (124,919,432). Moving only the published catalogue JSON could remove about 5.81 GB and 5,690 files from the static deployment, leaving about 824 MB across 10,307 files including cache. This does not estimate billed minutes. Upload deduplication, build time, Git checkout size and R2 operations must be measured independently. Excluding files from static assets alone will not shrink Git clones.

1. Stage a private R2 bucket in a separate change. Allowlist published keys only, deny paths held back in .assetsignore, and verify publication permission for the new storage path. Store each original JSON byte stream under a versioned key with a SHA-256 manifest. Keep original files as fallback through the rollback window.
2. Serve the existing same-origin `/data/<slug>-assets/<catalogue>.json` URLs via a narrowly routed Worker binding. Preserve query handling, GET, HEAD, content type, validators, conditional responses, CORS, status and existing missing-file behaviour. Check cache headers against live responses before cutover. These URLs can change in place. Keep them revalidatable and purge changed keys. Keep the one-year immutable rule limited to hashed `/data/cache/*` objects and revalidate the manifest.
3. Compare content hashes, decoded WebPs, desktop and tablet image loads, direct opens, saved reviews and marking for a small pilot. Measure cold and warm latency, errors, build/upload duration, stored bytes and request costs. Expand only after parity. Do not put withheld sources into the bucket.
4. Roll back by switching the route to the previous manifest or restoring static serving with the previous asset rules and known-good Worker version. Purge affected mutable URLs and verify byte hashes and saved sessions before retiring the failed version. No Git history rewrite is necessary.

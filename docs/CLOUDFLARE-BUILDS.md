# Cloudflare build minutes: where they go and what to change

Measured on 16 December 2026 at `main` = `44daa8da` (PR #647). Labels: **[CF]** taken from
the "Workers Builds: purepastpapers" GitHub check runs (start to finish, so queueing is
excluded); **[local]** timed in a 4-core cloud container, which is not the Cloudflare build
machine (2 vCPU on Free, 4 on Paid); **[E]** estimate. No Cloudflare build was triggered
to measure this, and no dashboard setting was changed.

## 1. What a build costs

| Stage | Time | Notes |
|---|---:|---|
| Whole Workers Build, `main` | **~9 min** median (6 min 55 s to 11 min 6 s, 6 builds 15-16 Dec) [CF] | Builds before 15 Dec 18:00 report zero length in GitHub, so only these 6 are timed |
| Whole preview build, PR branch | **~9 min** (8 min 46 s, 9 min 9 s) [CF] | Same build plus `wrangler preview` |
| Clone | not visible outside the dashboard log | Shallow clone is 4.4 GB of packs; a full clone about 9.8 GB |
| `npm ci` (Playwright only, 19 MB) | 1.5 s [local] | Not needed by the build; Workers Builds installs it automatically |
| `npx wrangler` download (not in `package.json`) | 16 s, 295 MB [local] | Downloaded every build unless the build cache is on |
| `node tools/perf/build-data-cache.mjs` | 11.7 s [local] | 689 cache files + manifest, output identical between runs (no upload churn) |
| Wrangler asset manifest (reads and hashes every published byte) | ~45 s [local] | Of which the `data/*-assets/` catalogues take ~29 s; without them the rest takes ~16 s |
| Upload | only files whose hash changed | Cannot be measured without deploying |

The local stages add up to about 1 minute 15 seconds, so most of the ~9 minutes is spent in
the clone, on a slower machine and in upload. The build log in the dashboard (Workers &
Pages > purepastpapers > Deployments > View build history) shows the split; read one before
and after any change below.

**How many builds.** From 9 to 16 Dec (7.6 days) `main` received 236 first-parent commits
(an upper bound on production builds, since one push can carry several) and 200 pull requests
had a preview build on their final commit (a lower bound on preview builds, since each
push to a PR branch builds). At ~9 minutes each that is in the order of 3,900 build minutes
in a week [E], against 3,000 a month on Free and 6,000 on Paid.

## 2. Sizes

| Measure | Files | Bytes |
|---|---:|---:|
| Tracked in Git (working tree) | 20,391 | 6,765,321,330 |
| Shallow clone (`--depth=1`) pack | | 4.4 GB |
| Full clone (history included) | | ~9.8 GB |
| Tracked but kept off the site by `.assetsignore` | 5,083 | 415,172,854 |
| Tracked and published | 15,308 | 6,350,148,476 |
| Built on each deploy (`data/cache/`, manifest) | 690 | 289,784,714 |
| **Uploaded set per version** | **15,998** | **6,639,933,190** |
| of which `data/*-assets/*.json` image catalogues | 5,690 | 5,815,550,970 (87.6%) |

## 3. Dashboard changes to make (not made by this PR)

All in Cloudflare: Workers & Pages > purepastpapers > Settings > Build.

1. **Build watch paths.** Include paths: `*`. Exclude paths: run
   `node tools/perf/watch-paths.mjs` and paste its list. Today it is
   `docs/*, tests/*, designs/*, .github/*, .claude/*, .agents/*, supabase/migrations/*,
   supabase/tests/*, supabase/functions/*, *README.md, PROJECT_NOTES.md, PPP MANIFESTO.md,
   Ideas 4 humans.md, *.py`.
   `tests/watch-paths.test.mjs` fails if any published file, the build command's module
   graph (`tools/perf/*` plus the site code it imports) or a config file Workers Builds reads
   would be skipped. `tools/` and the rest of `supabase/` stay watched. Edge functions and
   migrations ship through Supabase, never through this build. GitHub Verify has no path
   filter and still runs on every push; the test checks that too. Replaying
   `main` from 9 to 16 Dec with `node tools/perf/watch-paths.mjs <from>..origin/main`
   skips 5 of 236 pushes (2%): docs and tests almost always ship with code here, so this is
   a small saving.
2. **Previews off (main-only builds).** Branch control > untick **Enable Preview Builds**.
   This is the big one: about as many preview builds as production builds ran last week,
   each ~9 minutes. Nothing requires them: `main` has no branch protection and no
   rulesets (checked with the GitHub API), so "Workers Builds" is not a required check.
   GitHub Verify already runs the publish build (`tests/data-cache.test.mjs`) and the
   Cloudflare file-count and file-size limits (`tests/site-size.test.mjs`) on every PR.
   What is lost: the hosted preview URL and the Cloudflare check on PRs. After this, judge a
   PR by Verify, and check "Workers Builds" on the merge commit on `main`. For an occasional
   hosted QA preview, run `npx wrangler preview` from a signed-in machine, or tick the box
   for that PR and untick it after. Keep the empty `previews` block in `wrangler.jsonc` so
   that still works.
3. **Build cache on.** Build cache > Enable. Caches `~/.npm`, so the 295 MB Wrangler
   download is not fetched each build. Optional: build variable `SKIP_DEPENDENCY_INSTALL=1`,
   because the build needs no npm packages (saves the Playwright install, ~2 s).

## 4. Largest assets worth moving to R2

Details, design and rollback: `/mnt/project-files/audits/r2-feasibility-2026-12-16.md`
(project files) and project memory. Short version:

- Only the `data/*-assets/` catalogues are worth it: 5,690 files, 5.8 GB, 87.6% of uploaded
  bytes and about 29 s of the ~45 s local hashing. Moving all of them would cut the uploaded
  set to ~10,300 files and ~0.82 GB.
- Largest folders: `fmaths` 158 MB / 152 files, `biology` 134 MB / 52, `edxighist`
  133 MB / 42 (suggested pilot), `aqahist` 131 MB / 231, `edxrsb` 126 MB / 120,
  `gcsegeog` 125 MB / 21, `edxigenglit` 123 MB / 54, `gcsebio` 119 MB / 48.
- It saves no money (static assets are free) and does not shrink Git: tests read these files
  from disk, and history keeps them anyway. It needs a Worker in front of the assets so URLs
  stay same-origin and bytes stay identical (saved tests hash them, AI marking refuses
  redirects). That changes deployment, so it is its own PR.

## 5. Next change

Deploy from GitHub Actions instead of Workers Builds: a `deploy` job on pushes to `main`
only (after Verify passes), `actions/checkout` with `fetch-depth: 1`, then
`node tools/perf/build-data-cache.mjs` and `npx wrangler deploy` with a Cloudflare API
token secret, then disconnect Workers Builds in the dashboard. GitHub Actions minutes are
free for this public repository, so Workers Builds minutes drop to zero, path filters live in
the workflow, and the Wrangler version gets pinned. It changes how the site deploys, so it
needs its own PR, a token, and one watched first deploy.

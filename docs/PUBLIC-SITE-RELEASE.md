# Lane 2 public release handoff — 28 November 2026

## Changes and sequence

1. #90 `audit/02-public-site-navigation`: guest app navigation, a phone/tablet details menu, consistent display branding, account sync copy and a distinct Flashcards icon. Existing sign-in return gates and signed-in/focus layouts are reused.
2. #93 `audit/02-public-site-crawlable`: static `/papers/`, `/subjects/`, useful root HTML fallback, deterministic output from the existing merged content loader, canonical/share metadata, manifest/icons, robots/sitemap and real Workers 404 routing. Retarget to main after #90; do not publish from a stale checkout.
3. #95 `audit/02-public-site-privacy`: deliberately blocked draft, not ready to merge. `PUBLIC-SITE-PRIVACY-HANDOFF.md` lists missing operator, inbound contact, retention/processor and school-pilot facts, and the contact contract for lane 3. No verified receiving inbox exists in the source evidence.

## Local evidence

- Base inventory `eabc9c82bed998f4490051d5ae603283a91ff4bf`; lane 1 security and CI changes arrived on main during work. No registry/seed rewrites.
- `npm run validate`: zero errors, 75 inherited warnings; 38 subjects, 1,562 validator catalogue records, 22,619 question records. These differ from app-discoverable counts and must not be advertised as complete past-paper totals.
- `node tools/public/build.mjs` and `--check`: deterministic; same merged packs/visibility as the app; 38 subject cards, 25 with real question banks. Never render browser-local content or guessed completeness. Official specimens are included in indexed counts and named explicitly.
- `node --test tests/public-pages.test.mjs`: both pass. Regeneration, existing real targets, share/canonical tags, no-script browse pages, public-only sitemap and private header preservation checked.
- Full `npm test` before the two public tests: 457 passed, 32 failed at browser launch because the installed Playwright package has no Chromium executable, one optional skip. Both official Chromium download attempts were denied by the environment. No claim that the whole suite passed. Repository CI is now available through lane 1 and should resolve this before merge.
- Live browser preview: guest landing/main navigation; Papers choose-subjects state; Practice subject selection and builder; Back preserved the exact Practice URL; Flashcards and Data Hub redirected to login with next and preserved next through signup. Explicit menu link labels added after independent AX review.
- Static `/papers/` rendered with useful cards, correct canonical/title and no horizontal overflow at 1,363px. No JavaScript exists in browse HTML. Keyboard skip link provided. Root hash bookmarks keep using the original app.
- Workers build for navigation commit `87455179c1aec71c4693826b9a325d73beb02525` succeeded as a branch preview. This is not production evidence.
- Production root measured `Cache-Control: public, max-age=0, must-revalidate`; default revalidation retained. Versioned icons are separate from the legacy keys. No blanket immutable JS/CSS cache, no service worker.

## Checks for lane 1 at the final candidate

- Rebase/retarget in order. If assessment data changed, run `node tools/public/build.mjs`, commit its outputs and require `node tools/public/build.mjs --check` in content/release checks. Do not run seed generation.
- Run `npm test`, `npm run validate`, the public check and existing asset-limit CI at the actual final SHA.
- Check raw 200 HTML at `/`, `/papers/`, `/subjects/`; `/papers` clean redirect; canonical/OG image and manifest assets; sitemap XML locations. Account/session/Hub/auth/private summary and previews stay out of the sitemap.
- Check an unknown path and missing asset return genuine 404 (not a 200 app fallback); branded 404 links work. `wrangler.jsonc` uses `404-page`. The local development server does not emulate Workers statuses/redirects/headers, so its behavior is not hosting evidence.
- Check `/study-summary/`, `/study-summary/index.html` and auth callback headers; preview/version `workers.dev` noindex; inspect Cloudflare-managed robots content and retain sitemap. No guesses about actual indexing.
- Test desktop keyboard menu/focus, 320/390px mobile, tablet, old-open-tab navigation across deployment, guest study→sign-in return and signed-in/focus layouts with disposable fixtures. Native mobile viewport, full signed-in checks, old-open-tab release transition and Android/iOS installation are not yet verified.
- Record Workers success, exact production commit and fresh public page/HTTP/header tests. Production publication and smoke of this lane have not yet been observed by this session.

Sources read for implementation: ICO child-directed privacy notice guide; Google Search URL structure guidance; Cloudflare Workers static routing and `_headers` documentation. No legal/controller/processor facts were inferred from those general guides.

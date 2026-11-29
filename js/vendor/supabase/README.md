# Supabase JavaScript client

- Package: `@supabase/supabase-js` 2.119.2
- Source: <https://github.com/supabase/supabase-js/tree/v2.119.2/packages/core/supabase-js>
- Published package: <https://www.npmjs.com/package/@supabase/supabase-js/v/2.119.2>
- Package licence: MIT (`LICENSE.txt`)
- Build tool: esbuild 0.28.2
- Build inputs: `build-manifest.json` and `build-lock.json`

`supabase-js-2.119.2.mjs` is a minified browser ESM bundle built for ES2020. The runtime bundle contains these locked dependencies:

| Package | Version | Licence notice |
| --- | --- | --- |
| `@supabase/auth-js` | 2.119.2 | `licenses/supabase-auth-js-LICENSE.txt` (MIT) |
| `@supabase/functions-js` | 2.119.2 | `licenses/supabase-functions-js-LICENSE.txt` (MIT) |
| `@supabase/postgrest-js` | 2.119.2 | `licenses/supabase-postgrest-js-LICENSE.txt` (MIT) |
| `@supabase/realtime-js` | 2.119.2 | `licenses/supabase-realtime-js-LICENSE.txt` (MIT) |
| `@supabase/storage-js` | 2.119.2 | `licenses/supabase-storage-js-LICENSE.txt` (MIT) |
| `@supabase/phoenix` | 0.4.5 | `licenses/supabase-phoenix-LICENSE.md` (MIT) |
| `iceberg-js` | 0.8.1 | `licenses/iceberg-js-LICENSE.txt` (MIT) |
| `tslib` | 2.8.1 | `licenses/tslib-LICENSE.txt` (0BSD) |

esbuild 0.28.2 is a build-time dependency and is not part of the browser bundle. `@opentelemetry/api` is an optional peer and is not installed or included.

## Rebuild

Run from `js/vendor/supabase/` with Node.js/npm and network access to npm:

```sh
cp build-manifest.json package.json
cp build-lock.json package-lock.json
npm ci
./node_modules/.bin/esbuild node_modules/@supabase/supabase-js/dist/index.mjs \
  --bundle --platform=browser --format=esm --target=es2020 --minify \
  --legal-comments=none --outfile=supabase-js-2.119.2.mjs
rm -rf node_modules package.json package-lock.json
```

`npm ci` uses the exact transitive versions and integrity hashes recorded in `build-lock.json`. The bundle includes its runtime dependencies and has no external imports, so account operations do not load code from a secondary CDN.

The distribution includes `LICENSE.txt` and the dependency notices under `licenses/`.
Only the build manifest/lock are excluded from static hosting. The original browser
bundle and a rebuild from this lock both have SHA-256
`f0032fdd21d775baf7f55b9bd76bb3cc12905188c4d594a413badaae94e86614`.

# June 2025 AQA GCSE Computer Science Paper 1A and Paper 1C review package

This local package contains the reviewed C# and VB.NET forms. Both reconcile to 37 scored units and 90 marks. Exact-pick browser checks and the independent #220 audit passed. Unfiltered live registration is held because the default Any paper pool can mix the three Paper 1 languages. Paper 1B Python and the common Paper 2 remain pinned separately.

- Main baseline `891daba6251189ed44595f3dbf9860ba7e46b435`
- Native evidence commit `6a2a79bef7aa7dfbf33093ca9ff96164e555f06b`
- [Source inventory and replay](overlay/data/imports/aqagcsecs-paper1-variants/README.md)
- [Coverage](overlay/data/imports/aqagcsecs-paper1-variants/coverage.json), [SHA-256 manifest](overlay/data/imports/aqagcsecs-paper1-variants/SHA256SUMS), [registry fragments](overlay/data/imports/aqagcsecs-paper1-variants/registration.json) and [variant alignment](overlay/data/imports/aqagcsecs-paper1-variants/variant-alignment.json)

All files in this package match the shipped Cloudflare asset exclusion for `/data/imports/*`. Apply the overlay only to a disposable native QA checkout with the pinned Python and Paper 2 data.

```sh
package=data/imports/aqa-computing-8525-june-2025-1a-1c
(cd "$package/overlay" && sha256sum -c data/imports/aqagcsecs-paper1-variants/SHA256SUMS)
proof=$(mktemp -d)
trap 'rm -rf "$proof"' EXIT
git show HEAD:.assetsignore > "$proof/.assetsignore"
git diff-tree --no-commit-id --name-only -r HEAD | LC_ALL=C sort > "$proof/paths"
git -c core.excludesFile="$proof/.assetsignore" check-ignore --no-index --stdin < "$proof/paths" | LC_ALL=C sort | cmp - "$proof/paths"
```

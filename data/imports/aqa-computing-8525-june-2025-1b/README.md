# June 2025 AQA GCSE Computer Science Paper 1B review package

This package contains the complete 8525/1B Python form, with 37 scored parts and 90 marks. Its 16 overlay files are byte-for-byte copies of the reviewed local draft `43bbd8761c05c2807aed6ee546623adac4539cd5`. The nested paths show where the files belong in a disposable native-layout QA checkout. The package adds no native pack, catalogue, report, course or registry paths to the deployment tree.

## Verify or replay

From the repository root, verify the covered files and read the full source and browser QA handoff.

```sh
package=data/imports/aqa-computing-8525-june-2025-1b
(cd "$package/overlay" && sha256sum -c data/imports/aqagcsecs/SHA256SUMS)
```

[Read the native-layout handoff](overlay/data/imports/aqagcsecs/README.md). To replay it, materialize the overlay in a separate disposable checkout of baseline `891daba6251189ed44595f3dbf9860ba7e46b435`. Run the report verification against the existing permitted cache. The isolated browser test supplies registration in its own profile and blocks external requests.

## Deployment exclusion

Main’s tracked `.assetsignore` has SHA-256 `4da268c956912134a48e8436d3ea86948bbc96f5c8162e4c50c5b5ed61d0f013`. Its `/data/imports/*` rule excludes this entire package. The separate Maths exception does not match this directory. Use the tracked file from Git for the check so a sparse checkout does not silently omit the policy.

```sh
audit=$(mktemp -d)
trap 'rm -rf "$audit"' EXIT
git show HEAD:.assetsignore > "$audit/assetsignore"
git diff --name-only 891daba6251189ed44595f3dbf9860ba7e46b435 HEAD |
  LC_ALL=C sort > "$audit/added"
git -c core.excludesFile="$audit/assetsignore" check-ignore --no-index --stdin < "$audit/added" |
  LC_ALL=C sort > "$audit/excluded"
cmp "$audit/added" "$audit/excluded"
```

# June 2025 AQA GCSE Computer Science common Paper 2 review package

This local review package holds the QA-passed June 2025 AQA GCSE Computer Science 8525/2 form. The `overlay` paths match the app's native paths. The commit sits outside deployed assets under the current `/data/imports/*` rule in `.assetsignore`.

- Main baseline `891daba6251189ed44595f3dbf9860ba7e46b435`
- Native QA commit `2bf7c22cc5791c684039c5bd17556e687a8a8493`
- Paper `AQA_8525_2025_JUNE_02` with 45 scored units, 90 marks, 94 reviewed crops and 45 official examiner-report page links
- [Native review instructions](overlay/data/imports/aqagcsecs-paper2/README.md), [hashes](overlay/data/imports/aqagcsecs-paper2/SHA256SUMS) and [registry fragments](overlay/data/imports/aqagcsecs-paper2/registration.json)

Run the checksum check from the repository root. Apply the overlay only in a disposable native QA worktree for source reproduction or browser replay.

```sh
package=data/imports/aqa-computing-8525-june-2025-2
(cd "$package/overlay" && sha256sum -c data/imports/aqagcsecs-paper2/SHA256SUMS)
policy=$(mktemp)
trap 'rm -f "$policy"' EXIT
git show HEAD:.assetsignore > "$policy"
git diff-tree --no-commit-id --name-only -r HEAD | sort > "$policy.paths"
trap 'rm -f "$policy" "$policy.paths"' EXIT
git -c core.excludesFile="$policy" check-ignore --no-index --stdin < "$policy.paths" | sort | cmp - "$policy.paths"
```

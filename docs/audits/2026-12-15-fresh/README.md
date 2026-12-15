# New stratified draw · 15 December 2026

**Work in progress.** This sample supersedes the request to recover the previous list. The [earlier checkpoint](../2026-12-14-stratified/README.md) records separate targeted work, existing fixes and [build and asset findings](../2026-12-14-stratified/builds-and-assets.md). No earlier review credit carries over.

## Scope

The [frozen manifest](sample/manifest.csv) has 11,400 distinct eligible question or scored-part IDs from 118,523 eligible IDs in 214 banks. They cover 6,457 distinct printed questions in 1,608 papers. The selection unit is the question ID used by the app. Parent, card, part label, series and paper identifiers remain separate. The catalogue includes the fixes in 2261aef5.

| Pin | Value |
| --- | --- |
| Catalogue commit | `2261aef5153f4a1741d1eac4a62526f9ad67f8d1` |
| New seed | `PPP-stratified-fresh-2026-12-15-v1` |
| Eligible inventory SHA-256 | `47a0633f07a347f16de56d5685b7ca93372306c595585d8211125bba6fd3320f` |
| Manifest SHA-256 | `03607c850a6ac0599afbf64a4112752b86d7156d71742e14c5f781f1a8d204e7` |

[Draw metadata](sample/draw.json) pins the pack index, [counts](sample/counts.json) and [stratum allocations](sample/strata.csv). The four A-level benchmark samples are Edexcel Maths 9MA0 (72), Edexcel Biology 9BN0 (111), Edexcel History 9HI0 (10) and AQA Geography 7037 (29).

The draw gives each of the 2,950 populated combinations of bank, subject, board, level, qualification, paper component, tier, format and mark band at least one place. The remaining allocation uses the largest shortfalls from proportional quotas, with deterministic SHA-256 ties. Within each cell the draw takes a circular interval in hashed paper and printed-question order, with a shared starting fraction across mark bands. This clusters related items for source reuse. Raw rates describe the sample. For estimates across the catalogue, account for each cell's population and allocation and the clustering by paper.

## Reproduction

Use Node 24 and Python 3.10 or newer. From this branch, choose an unused temporary directory outside the repository with space for a detached checkout. The inventory records HEAD, so regenerate it in the pinned checkout. The draw refuses an unexpected fingerprint. The ledger rebuild reads the versioned evidence in this directory.

```sh
audit="$PWD/docs/audits/2026-12-15-fresh"
tmp="$(mktemp -d)"
git worktree add --detach "$tmp/src" 2261aef5153f4a1741d1eac4a62526f9ad67f8d1
(
  cd "$tmp/src" &&
  node docs/audits/2026-12-14-stratified/inventory.mjs "$tmp/catalogue" &&
  python3 -B "$audit/draw.py" "$tmp/catalogue" "$tmp/replay" &&
  diff -rq "$audit/sample" "$tmp/replay" &&
  python3 -B "$audit/scan.py" "$tmp/catalogue" "$tmp/refs" "$tmp/automation" &&
  diff -rq "$audit/automation" "$tmp/automation"
)
python3 -B "$audit/ledger.py"
```

## Automated triage

All 11,400 IDs were checked against their catalogue fields. The [per-ID checks](automation/by-id.csv), [pack paths and source states](automation/papers.csv) and [summary](automation/summary.json) are separate from review decisions. The asset checker verified headers, dimensions and hashes for 28,419 referenced WebP entries across 1,618 catalogues serving 11,338 sampled IDs. The other 62 IDs have no key in that check. There was no pixel decoding or blanket validation of external URLs. Local source PDFs received a header check. The 79 archive rows and three combined-document rows require verification within the source.

No structural scanner errors remained. Triage includes 411 potential broad report mappings, 336 linked items, 25 IDs with a reused prompt path and 22 potentially interleaved scheme regions. A flag is a reason to inspect a rendering. An empty flag field carries no review credit.

## Review and resumption

[Progress](progress.json) and the [item ledger](ledger.csv) report only this draw. The [launch log](launches.json) is append-only for assignments. Count new launches exactly, with the old total recorded as a lower bound because retired runs cannot be enumerated. The user limit is 300 concurrent agents. This environment supports six subagents alongside the lead. Use GPT-6 Luna at max for every agent. The lead's model cannot be independently verified from the chat.

Use the same [checklist](review.md), pinned source documents and rendered application for each blind reviewer. Keep individual submissions private until both are available. Accept only two distinct, evidence-backed reviews per ID. Record any unresolved source or rendering gaps explicitly. Preserve the two accounts and send disagreements to a third independent reviewer before recording the decision. A confirmed fix requires a separate reviewer on the eventual final branch. Keep publisher PDFs and screenshot images outside version control.

Resume on `audit/stratified-2026-12-14`. Validate the ledger first, then reconcile outstanding assignments before taking new pending IDs. Keep the frozen catalogue and manifest unchanged. All audit changes stay local until the single final PR is ready.

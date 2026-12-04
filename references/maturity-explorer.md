# Maturity Explorer: a hyperlinked page to rate and roll up any framework

A self-contained web page, built from any loaded framework, in which **every element is a deep-linkable item**, each can be given a **maturity rating**, ratings **roll up** the hierarchy and can be **pushed down** from any level, and everything exports to and imports from CSV. Works for any framework in `pcf.py info`, including ones you derive.

## Contents
1. Build and publish
2. What the page does
3. Roll-up rules
4. Where ratings are kept
5. Customising
6. Testing
7. Cautions

## 1. Build and publish
```bash
python <skill-dir>/scripts/build_explorer.py --framework <name> --org "<Client>" [--brand "<Header>"] [--scale scale.json] -o explorer.html
python <skill-dir>/scripts/smoke_test_explorer.py --framework <name>        # optional browser check (needs playwright)
```
`explorer.html` is one self-contained file with no server or network dependency: open it in a browser, email it, or host it as a static page. Ratings are kept in the browser and exported or imported as CSV.

**Optional, platform-specific:** on a platform that can host the page with a shared database (Claude.ai artifacts: declare `capabilities: {db: {}, user: {}, downloads: true}` after reading that platform's runtime contract), ratings are shared live between viewers. After publishing, rate one item, reload, and confirm the status line reads "Shared ratings saved live"; if it says "kept on this device only", the shared store is not in use for that viewer. Elsewhere, expect the device-only mode and tell the user to export CSV to keep or share ratings. To update a published page after rebuilding, republish the new file to the same artifact URL.

## 2. What the page does
- **Hyperlinks:** each item opens at `#n-<number with dashes>` (for example `#n-5-2-6`); breadcrumbs, a collapsible tree, a child table, previous and next links, a search box (number, ID or name), a permalink box, and links to the sources behind local elements.
- **Overview:** overall maturity and coverage; a heatmap of categories with their groups (switchable to processes); the lowest-maturity areas; the largest unrated areas.
- **Rating:** any item can be rated on the scale or marked N/A (excluded from roll-ups), with a weight and a 400-character note. Children can be rated inline in the parent's table.
- **Apply downward:** copy a rating to the leaf items (or every item) below an item, only where unrated or overwriting; two-step confirmation shows how many items change. "Clear all below" resets a subtree.
- **Export and import CSV:** all items with own rating, weight, note, rolled-up and effective values, coverage. Import accepts the same file; it matches by ID when a number has changed.
- **Display:** light and dark themes, a compact mobile layout.

## 3. Roll-up rules
- An item's **rolled-up** value is the weighted average (default), minimum (weakest link) or maximum of its children's values, level by level, ignoring unrated and N/A children. Weights are per item (default 1) and apply in the parent's roll-up.
- **Basis:** "ratings set at any level win" (a direct rating on a parent is its value; the roll-up is shown beside it, with a warning when they differ by 0.5 or more) or "leaf ratings only" (parents always compute from leaves; ratings on parents are stored but ignored).
- An N/A item and everything below it leaves every roll-up and every leaf count.
- Coverage is leaf items rated divided by leaf items counted.
- The overview's overall value averages only the categories that have a value, and says how many.

## 4. Where ratings are kept
- **Shared store (`db`):** one document per category (`maturity/c1` to `maturity/c13`), keys with dashes (`5-2-6`), live updates between viewers. Viewers who cannot write (view-only sharing) see a read-only page.
- **Device:** a per-framework `localStorage` copy, always kept; used alone when the shared store is unavailable, with a "Save device ratings to shared store" button when device ratings exist that the store lacks.
- **Last write wins** within a category document. Two assessors editing the same category at once can overwrite each other: assign categories to assessors.
- No audit trail or per-user attribution is stored (only a last-changed date per item).

## 5. Customising
- **Scale:** `--scale scale.json`, a list of two to eight `[label, description]` pairs, lowest first. Colours spread across the ramp whatever the length. The default is a 0 to 5 staged scale (Not performed, Initial, Managed, Defined, Measured, Optimising) chosen as a placeholder; **replace it with the client's own scale when there is one** (for example from the AI adoption method).
- **Wording:** `--org` and `--brand`. Local elements and evidence badges appear only for frameworks that have them (derived frameworks).
- Definitions are shown for local elements only.

## 6. Testing
`smoke_test_explorer.py` builds the page and drives it in headless Chromium: deep links, weighted average, minimum, maximum, N/A, direct rating wins, leaves-only basis, apply downward, clear below, reload persistence, CSV round trip. It passed for the IT services framework, Banking and cross-industry. It cannot exercise the live shared store: the shared-store paths were tested against a simulated runtime (first sync, live updates, read-only viewers, downloads), so the first real publish needs the manual check in section 1.

## 7. Cautions
- Ratings are judgements: record who rated and the evidence in the note field; a roll-up is only as good as its leaf ratings and weights.
- Roll-ups are arithmetic, not benchmarks; do not compare scores across clients or with APQC's benchmarking data.
- If the framework is rebuilt and renumbered, export first and re-import afterwards (ID matching handles moved items; elements removed in the rebuild drop out).
- The page carries APQC's attribution and, for derived frameworks, the derivative notice; keep both.

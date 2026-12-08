# Buffer Relay — application design

Purpose: inspect when a fast cut-through path reserves too much memory at once, and compare selective checkpoints with periodic placement. Audience: networking researcher or learner. Independent historical research companion; no university endorsement or official course assignment. Sources, model and exact timestamps are inspectable.

Three approaches considered: a generic lecture page cannot inspect evidence; a hardware switch simulator would overstate this model; a saved event-trace workbench exposes the actual quantity measured. Choose the trace workbench, named Buffer Relay. The application will not claim a stochastic or real-router simulation just ran.

Visual direction: graph-paper timing sheet, warm white background, near-black forest text, rust checkpoint marks, blue-green cut buffers and mustard event cursor. Readable serif title with technical monospace timings. Strong horizontal rules and aligned event rows; avoid repeating the previous calendar design. Source/checkpoint/cut/destination roles have text labels in addition to color. Source header should show a concrete case and actual 18/648 comparison; caveat beside finding.

## Trace view

Default case 334. Show packet/header bytes, path length, cell profile, cap and four policy comparison receipts. Select store/cut/periodic/optimal; method changes the actual saved reservations, event sequence and result. Display whether the selected plan passes the cap. Explain the extra flexibility of exhaustive placement and offline knowledge; no novelty or deployment claim.

A reservation timeline has one row per node, acquired/released times, allocated bytes and role labels. Axes are tick units; rectangles show actual saved half-open intervals. Vertical cursor follows a saved event. Separate step plot or listed counter shows total reserved bytes and the cap; peak and area must not be conflated. Text/table alternative gives every interval and complete events.

Scrub saved event indices, step forward/back, jump to earliest peak, and optional Play/Pause once through events with no endless loop. Pause on user change/navigation, preserve visible focus, support reduced motion. At current time, browser filters intervals with acquire≤t<release and sums rounded reservation sizes. Show active nodes and total alongside the saved post-event value; clarify release-before-acquire and zero final occupancy. Export whole saved case, selected policy, event index, computed active set/total, sources and data/seal identifiers. Browser arithmetic is not live network inference.

## Cohort view

Search/filter all 648 contexts by ID, profile, hop count, lower/tie or all-cut cap failure. Paginated table with comparison latencies, peak/cap and useful Open action. Matching count always states denominator 648. CSV exports all matching fields/order. Empty/invalid state disables export. Keep numeric units and explain repeated authored structures, not independent natural samples.

## Evidence view

Progressive disclosures: 1979 source and 2014 reprint/date mismatch; model/retention conventions; results and set-inclusion limitation; independent byte-clock checks; source mismatch and copyright; hashes and unrun work. Do not present mislabeled CUNY editorial as read paper, recent research or an open codebase. Course references are dated teaching context, not current MS availability.

## Data and failure states

Raw study is 11 MB pretty-printed; build a compact index and six hop-specific JSON groups. Each group has 108 contexts. Index binds group lengths/hashes plus source/seal; HTML binds the index-file SHA. Verify index and each loaded group. Visible loading, fetch/hash error and Retry. Preserve requested case on retry, prevent late response overwriting a newer request, disable stale/dirty exports and method/scrub. Validate numeric case 1..648. Cache only checked groups. No external model, analytics, personal-data form or runtime library required.

## Acceptance

Execute actual numeric cursor calculation against independent byte-clock evidence over all saved events/policies in Node, then actual browser export checks for selected normal/overflow/final-event cases. Inspect every view, plot, phone table and each control on desktop/390px phone; record keyboard/focus/zoom/reduced-motion scope honestly. Retain initial failures and screenshots; fix/recheck. Scoped axe and numeric contrast, request/hash failure recovery at index/group/later-group, empty/invalid recovery, exact-head artifact/Git/local/hosted files/custom404 and fresh hosted export are distinct gates. Preserve first performance response bound to release revision, including 429 if unavailable. Count publication only after all gates. Outreach remains a private held draft until user review, correct-sender history and explicit send authorization.



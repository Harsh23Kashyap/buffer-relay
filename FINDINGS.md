# Fast forwarding, peak reservations and checkpoint placement

An original finite-path diagnostic inspired by Parviz Kermani and Leonard Kleinrock’s 1979 virtual cut-through paper. This reproduces the idle equal-rate per-cut latency identity in a bounded setting and extends the accounting to rounded peak reservations and deliberate checkpoint placement. It does not reproduce the stochastic network, simulated curves, noisy-link model or expected-storage approximation.

## Fixed comparison

648 authored contexts combine six path lengths, three packet lengths, three header lengths, four allocation profiles and three peak-cap multipliers. Every path carries one packet with equal one-byte-per-tick links and no queueing. Allocations persist through explicit copy-retention and tail-release events. The cap is a path-wide sum across distributed nodes, not a real shared switch-memory pool.

Optimal placement has lower completion time than a strong periodic control in 18 contexts, ties in 630 and is slower in zero. The periodic control searches every stride and phase offset under exactly the same cap. The optimal set includes it, so the no-loss result is an implementation consistency check; strict differences and their allocation patterns are the descriptive finding, not evidence of a novel optimizer or network-wide improvement.

Unrestricted all-cut forwarding exceeds the cap in 387 contexts. The constrained optimum is slower than all-cut in those same 387 contexts, and faster than full store-and-forward in 423. Across these chosen contexts, all-cut has a larger peak reservation than pure store-and-forward in all 648; its reserved byte-time is smaller in 630. The remaining 18 byte-time cases tie; 0 have larger area. The maximum completion saving over periodic is 186 ticks. No sampling error bars or population inference.

## Case 334

Six hops, 16-byte packet, 1-byte header; the central intermediate node allocates in 64-byte cells and the other intermediates in 1-byte cells. Source/destination quanta are 16 bytes. The cap is 80 bytes, equal to the pure store baseline peak.

- Store: SSSSS, completion 96 ticks, peak 80 bytes, area 4,608 reserved byte-ticks.
- Unrestricted cut: CCCCC, completion 21 ticks, peak 100 bytes, area 1,748 reserved byte-ticks; fails the cap.
- Best periodic: SSSSS, completion 96, peak 80, area 4,608.
- Selective optimum: CSSSC, completion 66, peak 80, area 3,650.

C forwards after the header; S deliberately waits for the complete packet. These are forwarding choices at the five intermediate nodes. The example separates minimum latency, admissibility and total reserved byte-time. It does not prescribe a switch configuration.

## What the measurements mean

Peak is the largest sum of reservations over a nonzero-duration half-open time interval. Reserved area integrates that sum over completion time. Actual stored payload bytes, mean storage under stochastic arrivals, queueing delay and throughput are different quantities. Source/checkpoint copies remain until the next full-packet acknowledgment; a cut buffer remains until the output tail. At a shared timestamp release precedes acquire. Full-checkpoint reservation from first arrival is an explicit authored convention, not an assertion about every implementation or the paper’s smoothed approximation.

The paper already notes its storage approximation and its own example’s 0.24 versus 0.22 limit. That is not our finding. It also describes noisy cases where message switching can outperform cut-through; no universal cut-through superiority is claimed here. Cells, packet sizes, caps and one-packet workload are authored. Placement analysis is exhaustive and offline.

## Verification

Production uses reservation intervals and an event sweep. An independently written byte-clock simulator advances each link one byte per tick, determines forwarding from arrived bytes, hands retained copies over on full-message receipt, and releases cut buffers at output completion. It enumerates patterns with bit masks, checks 74,088 candidate metric instances (24,678 distinct cached simulations), all 2,592 selected receipts, complete reservation/event lists, tie counts, caps and policy optima. All summaries agree exactly.

Seven hand-derived known checks include the idle no-cut/cut identity and half-open event semantics. Six planted corruptions and five malformed inputs are rejected. Integer byte/time scaling, store-path reversal, idle latency identities and cap nesting total 4,968 property checks. A clean same-environment rerun is byte-identical. No prescribed first production, independent-checker or control failure occurred; rejection controls are deliberate tests. Python standard library only. The original source mismatch is retained as a source-acquisition failure, not hidden or treated as the paper.

## Unrun work

No packet captures, router execution, network measurement, participants, learning model, hardware inference, online admission algorithm, heterogeneous link rates, contending traffic, propagation, errors/retransmissions or comprehension study. Original dissertation derivations and complete 2014 reprint were not acquired. No author-linked code/data repository or redistributable code license established. Website and scoped local desktop/phone/error/export/accessibility checks are complete; see QA.md for coverage and manual gaps. Public deployment and hosted verification are separate gates.

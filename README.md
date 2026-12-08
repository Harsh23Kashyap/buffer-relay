# Buffer Relay

Inspect one packet’s memory reservations along a forwarding path. Open a saved case, compare unrestricted cut-through with periodic and selective checkpoints, step through allocation events, and export an evidence record or a filtered comparison table.

This independent companion studies ideas in Parviz Kermani and Leonard Kleinrock’s 1979 paper, *Virtual Cut-Through: A New Computer Communication Switching Technique*. It is original deterministic accounting over authored fixtures. It does not reproduce the paper’s stochastic network or establish performance on real routers.

The fixed 648-context study finds selective checkpoint placement finishes sooner than the best periodic rule in 18 contexts and ties in 630. Its feasible set includes the control, so noninferiority is structural. Unrestricted cut-through exceeds the path-wide accounting cap in 387 contexts. See [FINDINGS.md](FINDINGS.md) for denominators, the concrete case and limitations.

## Reproduce

Python standard library only; original run used Python 3.14.7. The deployment workflow checks Python 3.12 independently. Node is only needed for optional private browser arithmetic verification, not for building or using the website.

```sh
python3 research/generate_inputs.py
python3 research/study.py
python3 research/check_study.py
python3 research/controls.py
python3 build.py
python3 -m http.server 8000 --directory website
```

Serve the site over localhost or HTTPS because SHA256 verification uses Web Crypto. Do not open it directly with a file URL. The scorer checks the frozen protocol, generator and cohort against `seal.json`. `results/` retains original outputs, commands, environment and timings; controls perform a byte-identical replay. CI runs independent checks and controls before rebuilding and deploying.

## Evidence

- [PROTOCOL.md](PROTOCOL.md): endpoint, cohort, controls, budget and decision rule fixed before scoring.
- [SOURCES.md](SOURCES.md): full-paper coverage, source mismatch and unavailable material.
- [FINDINGS.md](FINDINGS.md): actual results and limits.
- [QA.md](QA.md): scoped browser, export and accessibility verification.
- [NOTICE.md](NOTICE.md): authorship and permissions.

The HTML binds the index-file hash. The index binds six hop-specific trace groups, the raw study and the protocol/generator/input seals. These identify different files. The application fetches and checks a group before exposing its cases. The exported JSON retains the complete selected saved case, method, event, browser-computed active reservations and these source identifiers. It does not imply a network experiment ran in the browser.

# BharatHealth AI · Phase 10

## Living Spectrum

This revision starts at 0016127. [Visual reference study](CREATIVE_DIRECTION.md) · [Gallery](../assets/spectrum) · [Performance](FRONTEND_PERFORMANCE.md) · [100-turn run](../reports/spectrum100.json)

The new home moves through the profile, language examples, source map, limits, five illustrated conditions, research and assistant entry. The [source map](../assets/spectrum/network.jpg) uses the local library. Its document links leave the application only on request. The [research view](../assets/spectrum/metrics.jpg) explains selected measurements. The [overview](../assets/spectrum/overview.jpg) leads to the actual decision stages. Source excerpts and transcripts from private test runs stay outside the gallery.

The backend, corpus, dependency lock and frozen experiments are unchanged. The separate feature branch retains earlier screenshots, direct rankings and research reports. No provider requests or public deployment were required. See [limitations](ACCESSIBILITY.md) before interpreting these checks.

### Verification results

- 226 Python tests, 12 frontend tests, Ruff checks, changed frontend file formatting, TypeScript and the Vite production build passed.
- Edge exercised eight routes at eight widths from 360 to 1920 CSS pixels. No document overflow or captured page or console errors in the final run. The history test now waits for both the route and visible heading after each Back and Forward action.
- The browser observed progress from 0 to 100, keyboard skip, pause and resume, reduced motion and the WebGL fallback. A separate slow-renderer check captured desktop and mobile entry. The static HTML emergency link remained available with JavaScript disabled.
- The public-page check matched the fever links to the manifest and all seven study counters to the frozen report. The developer option was off. The product run exercised the actual four-language assistant, context, evidence, retry, dosage refusal, emergency contact, navigation and storage behavior. The separate 100-turn run preceded the last visual refinements. See the performance report for its scope.
- The 29 public images exclude restricted source excerpts. The full reference clips for the earlier two stills remain unavailable. No device lab or independent clinical evaluation was performed.

### Repeat on loopback

Use the README build and server commands. Run the following from the root using the activated Python environment.

```sh
python scripts/spectrum.py
python scripts/entry10.py
python scripts/phase10.py
```

Run scripts/product.py separately with BH_CHECK_ONLY=1 to leave the archived images untouched. Allow at least one minute between chat suites. The full scripts/long8.py replay uses normal rate windows. Leave BH_RETENTION_CHECK unset for 100 turns. Run only synthetic examples and leave external research disabled.

## Earlier Phase 10 baseline

Baseline e429cd4 on main. Preserve the [Phase 9 contract](FRONTEND_CONTRACT.md), credentials, research results and source locks. GitHub linked the prior commit to Sushil2k4 and the existing author configuration matches it.

## Implementation checkpoint

- [x] Design foundation, rosette, hash navigation, dark and light themes.
- [x] Separate opening and portrait scenes based on both inspected Pinterest stills. Exact motion comparison awaits owner recordings.
- [x] Homepage narrative, four language samples, response composer, inline citations and source inspector.
- [x] Condition deep links, evidence filters, research challenge, pipeline, privacy and about screens.
- [x] Frontend tests (12) and TypeScript production build.
- [x] First nine commits landed on main through 8a95aec. Both GitHub jobs passed for that checkpoint.
- [x] Native Python 3.11 verification passed 226 tests. Ruff passed and the historical 77-case safety replay had no errors. Cold live Edge emergency and throttling checks passed.
- [x] Edge passed 64 route and width combinations, reduced motion, WebGL failure and the 22-turn retention and export check. The final HTML shell was separately checked with JavaScript disabled and with keyboard skip.
- [x] Published 16 production captures. Source passage screenshots stay private.

## Delivery

Open [Home](http://127.0.0.1:8000/) or [Health assistant](http://127.0.0.1:8000/#assistant) on the local worker. The interface pairs a six-loop mark and mint actions on forest green with Manrope headings, DM Sans text and Noto script fonts. The separate opening and portrait share procedural geometry. Asset progress runs from 0 to 100 with a bounded exit. Scroll and pointer input move the illuminated profile. Both references were inspected as stills only. Motion timing and camera paths await recording comparison.

The eight routes cover home, conversation, condition exploration, evidence, research, architecture, privacy and about. The assistant supports multilingual answers, comparisons, citation inspection, emergency escalation and in-tab export. Research charts use the existing study data. No changes to clinical logic or frozen results. No live provider requests or new spending (₹0). Clinical and language review remain outstanding.

[Design](DESIGN_SYSTEM.md) · [Motion](MOTION_DESIGN.md) · [Architecture](FRONTEND_ARCHITECTURE.md) · [Asset licenses](ASSET_LICENSES.md) · [Measurements](FRONTEND_PERFORMANCE.md) · [Accessibility](ACCESSIBILITY.md) · [Retention](../reports/retention10.json)

![Home in Edge](../assets/phase10/home.jpg)

[Opening](../assets/phase10/opening.jpg) · [Comparison](../assets/phase10/comparison.jpg) · [Mobile assistant](../assets/phase10/small-assistant.jpg) · [Emergency](../assets/phase10/emergency.jpg) · [Research](../assets/phase10/research.jpg) · [Gallery](../assets/phase10)

## Reproduction

For a restart, read [frontend architecture](FRONTEND_ARCHITECTURE.md) and check git status. Run the README build, serve the existing loopback FastAPI worker and run scripts/phase10.py. Keep separate traffic windows for scripts/urgent.py, scripts/product.py with BH_CHECK_ONLY=1 and scripts/long8.py with BH_RETENTION_CHECK=compact. Do not publish private review materials or pin downloads.

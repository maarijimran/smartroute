# SmartRoute: FYP-I evaluation materials

| File | What it is |
|---|---|
| `SmartRoute_FYP1_Final.pptx` | 20-slide deck for the 7 December evaluation: problem, privacy-first pipeline, reward, router milestones (Router v1 → v2.1 → LLM router), data with one sample question per dataset, results (E1, E2, privacy suite), live-demo plan, objectives, limits. Fade animations step through each slide on click; speaker notes on every slide |
| `SmartRoute_Jury_Demo.html` | Offline demo with 14 chapters, used alongside the deck |
| `source/fyp1_presentation_deck.js` | Generator of the deck; edit this, not the pptx |

## Jury demo

Open `SmartRoute_Jury_Demo.html` in Chrome or Edge; it needs no internet and no server.

- **Chapters, in five groups:**
  - Start: 1 Overview.
  - Routing: 2 Easy request · 3 LLM router · 4 Router v2.1 (with a difficulty slider) · 5 Worked example (Router v2 step by step with numbers) · 6 Router family (seven routers, milestones).
  - Privacy and files: 7 Privacy · 8 OCR · 9 Documents (passages, citations, follow-ups).
  - Administration: 10 Models & Calibrate · 11 Policy & roles · 12 Router API.
  - Evidence: 13 Results (E1, E2, E3, privacy suite) · 14 Stack & next (how the live demo runs, limits, FYP-II).
- **Moving around:**
  - Right arrow or Space: next step; left arrow: back.
  - 1–9 and 0: jump to chapters 1–10; Page Up/Down: previous/next chapter. Or click a chapter in the list, or a dot under the notes for a step.
  - A or Play: steps through everything. Each step stays long enough to read its note (at least 6.5 s); a bar under the top bar shows the time left, and the slider in chapter 4 moves by itself. S or the 1× button: speed 1×, 1.5×, 2×. Any navigation while playing restarts the timer on the new step.
  - P: presenter view (only the stage, no chapter list or notes). T: light/dark. F: full screen.
- **Direct links:** add `#privacy`, `#results/3` and so on to open a chapter or step; `?theme=dark` for the dark theme, `?present=1` to start in presenter view.
- **Notes:** the line under the stage is what to say for each step.
- **Worked example:** the numbers are illustrative, but the formulas and the arithmetic are the gateway's, computed live in the page.
- **What is real:**
  - The chat chapters are marked **Illustrative run**: the screens, prompt format, schema, reward maths and API shapes match the code, but the answers and timings are prepared.
  - The **Results** chapter is marked **Measured**: every number comes from the committed Router v2.1 results in `results/` (E3 from `results/2026-11-30_router_v2_hard/README.md`).
  - The identity card is a SPECIMEN with a fictional name and the demo number.

## Rebuilding the deck

The generator needs Node with `pptxgenjs`, `jszip`, `react`, `react-dom`, `react-icons` and `sharp`, and the pptx skill's `apply_theme.js` (path in `PPTX_SKILL`):

```bash
PPTX_SKILL=/path/to/pptx-skill node source/fyp1_presentation_deck.js SmartRoute_FYP1_Final.pptx
```

Shapes named `a<N>:...` fade in on click N. The script renumbers shape ids before adding the animations, because pptxgenjs can give two shapes the same id.

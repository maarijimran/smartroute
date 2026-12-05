# SmartRoute: FYP-I evaluation materials

| File | What it is |
|---|---|
| `SmartRoute_FYP1_Final.pptx` | 20-slide deck for the 7 December evaluation: problem, privacy-first pipeline, reward, router milestones (Router v1 → v2.1 → LLM router), data with one sample question per dataset, results (E1, E2, privacy suite), live-demo plan, objectives, limits. Fade animations step through each slide on click; speaker notes on every slide |
| `SmartRoute_Jury_Demo.html` | Offline demo with 11 chapters, used alongside the deck |
| `source/fyp1_presentation_deck.js` | Generator of the deck; edit this, not the pptx |

## Jury demo

Open `SmartRoute_Jury_Demo.html` in Chrome or Edge; it needs no internet and no server.

- **Chapters:** 1 Overview · 2 Easy request · 3 LLM router · 4 Router v2.1 (with a difficulty slider) · 5 Privacy · 6 OCR · 7 Models & Calibrate · 8 Policy & roles · 9 Router API · 10 Results · 11 Stack & next.
- **Moving around:**
  - Right arrow or Space: next step; left arrow: back.
  - 1–9 and 0: jump to chapters 1–10; Page Up/Down: previous/next chapter. Or click a chapter in the list.
  - A or Play: steps through everything, 7 seconds a step.
  - P: presenter view (only the stage, no chapter list or notes). T: light/dark. F: full screen.
- **Direct links:** add `#privacy`, `#results/3` and so on to open a chapter or step; `?theme=dark` for the dark theme, `?present=1` to start in presenter view.
- **Notes:** the line under the stage is what to say for each step.
- **What is real:**
  - The chat chapters are marked **Illustrative run**: the screens, prompt format, schema, reward maths and API shapes match the code, but the answers and timings are prepared.
  - The **Results** chapter is marked **Measured**: every number comes from the committed Router v2.1 results in `results/`.
  - The identity card is a SPECIMEN with a fictional name and the demo number.

## Rebuilding the deck

The generator needs Node with `pptxgenjs`, `jszip`, `react`, `react-dom`, `react-icons` and `sharp`, and the pptx skill's `apply_theme.js` (path in `PPTX_SKILL`):

```bash
PPTX_SKILL=/path/to/pptx-skill node source/fyp1_presentation_deck.js SmartRoute_FYP1_Final.pptx
```

Shapes named `a<N>:...` fade in on click N. The script renumbers shape ids before adding the animations, because pptxgenjs can give two shapes the same id.

# SPRINT_CONTRACT.md — <Page or Feature Scope>

> Agreed between Planner and Independent Evaluator BEFORE Generator writes code.
> Evaluator cannot shift weights after seeing the output.

## Scope & Target Viewports
- Deliverable: <Target page / route / component>
- Business kind: `<software | tech | gaming | product | service | place>`
- Contracts bound: `FACTS.md`, `DESIGN.md`
- Required viewports: `1440x900`, `1024x768`, `390x844`

## Weighted Grading Rubric (Minimum per-dimension floor: 7/10)
| Dimension | Weight | What Passing Looks Like |
| :--- | :--- | :--- |
| **Design Quality** | 30% | Coherent visual identity matching `DESIGN.md`; passes Brand Test without navbar |
| **Originality** | 25% | Intentional layout & signature element; fails if Gen-1 purple slop OR Gen-2 sterile warm-paper |
| **Craft** | 25% | Crisp hierarchy, spacing, APCA/WCAG 2.2 contrast, zero overflow across all viewports |
| **Functionality** | 20% | Interactive controls actually mutate state in Before/During/After browser test; zero console errors |

## Hard Gates (Automatic FAIL if any violated)
- Layer 0: `slop_lint.py --design DESIGN.md --facts FACTS.md --check-contrast --check-agent-read` passes with 0 critical/blocking findings.
- Layer 1: Browser gate passes (HTTP 200, 0 console errors, 0 horizontal overflow, 0 serious/critical `axe-core` violations).
- Iteration budget: Maximum **3 rounds**; evict previous screenshots between rounds and pass structured text handoff only.

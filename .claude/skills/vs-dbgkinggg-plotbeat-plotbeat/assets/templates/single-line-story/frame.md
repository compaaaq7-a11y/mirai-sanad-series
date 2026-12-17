---
colors:
  background: "#070c0f"
  surface: "#0d1518"
  foreground: "#f1f4f3"
  muted: "#8b9299"
  grid: "#1b2528"
  accent: "#74d000"
  accent_soft: "#8be21a"
  accent_ink: "#071006"
  quiet_copy: "#727a81"
typography:
  display_family: "Inter"
  headline_weight: 800
  display_weight: 900
  data_family: "Inter"
  data_weights: "800-900"
  body_family: "Inter"
  body_weights: "500-700"
spacing:
  outer_safe_area: "55-76px"
  component_gap: "12-48px"
components:
  corner_style: "square structural surfaces; circular endpoint/glow geometry; 8px live-date chip only"
  border_width: 2
  depth: "flat surfaces with accent-derived line and numeral glows only; no panel shadows"
---

## Overview

Sparse dark data film matched to the supplied references: a near-black field, neon chart trace, live numeric readout, expanding axes, and a dimmed finale lockup. The chart remains the hero rather than becoming a dashboard widget.

## Composition rules

- Keep the chart dominant, full-width, and edge-anchored.
- Use one saturated accent for a single series; reserve a broader categorical palette for multi-series templates.
- Use tabular numbers everywhere values or ranks change.
- Prefer flat surfaces, hairline rules, square corners, and no glass effects.
- Omit creator marks and watermarks from the references.
- Let the final state simplify and dim the chart so the takeaway lands clearly.

## Motion rules

- Drive chart geometry, axes, readouts, and rankings from one normalized HyperFrames timeline progress value.
- Recompute visible data and domains at every seek; never depend on prior frames.
- Hold the opening long enough to establish units and the ending long enough to read or capture.
- Avoid wall-clock transitions, requestAnimationFrame loops, and library autoplay.

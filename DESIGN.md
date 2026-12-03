---
name: Relist
description: Calm native desktop app that walks a Samsung phone from plugged in to ready to sell.
colors:
  graphite-sidebar: "#141416"
  graphite-content: "#1c1c1e"
  graphite-panel: "#232325"
  graphite-control: "#2a2a2d"
  graphite-raised: "#323235"
  graphite-high: "#3a3a3d"
  hairline: "#2e2e31"
  hairline-strong: "#3a3a3e"
  text: "#ececee"
  text-secondary: "#a1a1a8"
  text-tertiary: "#8e8e96"
  accent: "#3d7bfd"
  accent-hi: "#5a8ffd"
  accent-tint: "#3d7bfd1f"
  ok: "#34c759"
  ok-tint: "#34c7591f"
  warn: "#ff9f0a"
  warn-tint: "#ff9f0a1c"
  bad: "#ff5449"
  bad-tint: "#ff544919"
  bad-text: "#ff8a82"
typography:
  title:
    fontFamily: "Segoe UI Variable Text, Segoe UI, -apple-system, system-ui, sans-serif"
    fontSize: "22px"
    fontWeight: 600
    lineHeight: 1.45
    letterSpacing: "-0.2px"
  headline:
    fontFamily: "Segoe UI Variable Text, Segoe UI, -apple-system, system-ui, sans-serif"
    fontSize: "16px"
    fontWeight: 600
    lineHeight: 1.45
  body:
    fontFamily: "Segoe UI Variable Text, Segoe UI, -apple-system, system-ui, sans-serif"
    fontSize: "13.5px"
    fontWeight: 400
    lineHeight: 1.45
  label:
    fontFamily: "Segoe UI Variable Text, Segoe UI, -apple-system, system-ui, sans-serif"
    fontSize: "12.5px"
    fontWeight: 400
    lineHeight: 1.45
  mono:
    fontFamily: "Cascadia Mono, Consolas, monospace"
    fontSize: "12px"
    lineHeight: 1.5
rounded:
  sm: "8px"
  md: "12px"
  pill: "999px"
spacing:
  xs: "6px"
  sm: "10px"
  md: "16px"
  lg: "20px"
  page: "36px"
components:
  button-primary:
    backgroundColor: "{colors.accent}"
    textColor: "#ffffff"
    rounded: "{rounded.sm}"
    height: "34px"
    padding: "0 14px"
  button-primary-hover:
    backgroundColor: "{colors.accent-hi}"
  button-default:
    backgroundColor: "{colors.graphite-raised}"
    textColor: "{colors.text}"
    rounded: "{rounded.sm}"
    height: "34px"
    padding: "0 14px"
  button-default-hover:
    backgroundColor: "{colors.graphite-high}"
  button-quiet:
    backgroundColor: "transparent"
    textColor: "{colors.text-secondary}"
    rounded: "{rounded.sm}"
    height: "34px"
  panel:
    backgroundColor: "{colors.graphite-panel}"
    rounded: "{rounded.md}"
  nav-item-active:
    backgroundColor: "{colors.graphite-control}"
    textColor: "{colors.text}"
    rounded: "{rounded.sm}"
    padding: "7px 10px"
  pill-ok:
    backgroundColor: "{colors.ok-tint}"
    textColor: "{colors.ok}"
    rounded: "6px"
    height: "24px"
  field:
    backgroundColor: "{colors.graphite-content}"
    textColor: "{colors.text}"
    rounded: "{rounded.sm}"
    height: "38px"
---

# Design System: Relist

## Overview

**Creative North Star: "The Quiet Bench Instrument"**

Relist is a native-feeling desktop window that stays out of the way while a phone does the work. A graphite ramp carries all structure, one blue accent marks the single thing to do next, and semantic green, amber and red carry state and nothing else. The craft reference is the calm of Spokenly, Willow and NordVPN: hairlines instead of shadows, generous but not airy density, and motion reserved for moments that mean something.

The one place the system performs is the phone stage. The handset lies flat and dim, flips upright as a USB-C cable plugs in, throws a spark at the port, then glows and pulses in the colour of its state. Everything else is restrained so that this moment, and the live step ring on the phone screen, are the only theatre.

**Key Characteristics:**
- Dark graphite only (`color-scheme: dark`); depth by tonal step, not shadow.
- One accent (blue) plus three semantic state colours; colour always means something.
- System UI sans throughout, tabular numerals on, no display face.
- 1px hairline borders, 12px panel radius, 8px control radius.
- Authored 16px line icons, 1.6 stroke, round caps and joins.
- Motion is signature or state feedback; reduced-motion removes all of it.

## Colors

A cool graphite ramp, one blue, three state hues.

### Primary
- **Signal Blue** (`#3d7bfd`): primary buttons, active toggle, running-step spinner, progress fill, focus ring, selection. Hover lifts to **Signal Blue High** (`#5a8ffd`), also used for info text and links. **Signal Blue Tint** (`#3d7bfd1f`) backs info pills and the running step.

### Neutral
- **Sidebar Graphite** (`#141416`): sidebar and code wells; the deepest layer.
- **Content Graphite** (`#1c1c1e`): window body and input fields.
- **Panel Graphite** (`#232325`): panels, cards, rows.
- **Control Graphite** (`#2a2a2d`), **Raised Graphite** (`#323235`), **High Graphite** (`#3a3a3d`): active nav, default buttons and hover, tracks, off switches.
- **Hairline** (`#2e2e31`) and **Hairline Strong** (`#3a3a3e`): all dividers and borders.
- **Ink** (`#ececee`), **Ink Secondary** (`#a1a1a8`), **Ink Tertiary** (`#8e8e96`): text, descriptions, timestamps.

### State
- **Pass Green** (`#34c759`), **Hold Amber** (`#ff9f0a`), **Fail Red** (`#ff5449`), each with a ~10% tint for pills and icon tiles. **Fail Text** (`#ff8a82`) is the readable red for text on dark.

### Named Rules
**The Colour Means Something Rule.** Blue is action and progress, green is verified, amber is needs-you or return-to-seller, red is failed. No decorative use of any of them.
**The Graphite Ladder Rule.** Layer order is sidebar (`#141416`) < content (`#1c1c1e`) < panel (`#232325`) < raised (`#323235`). A surface is separated from its parent by one rung and a hairline, never by a shadow.

## Typography

**Font:** Segoe UI Variable Text, then Segoe UI, -apple-system, system-ui. **Mono:** Cascadia Mono, Consolas (logs only).

**Character:** The operating system's own voice, so the window reads as native. Hierarchy comes from weight (550 to 650) and size, not from a second face. Tabular numerals are on globally.

### Hierarchy
- **Title** (600, 22px, -0.2px tracking): page heading and device model.
- **Headline** (600, 16 to 18px): action-card and result headings.
- **Panel title** (600, 14px): panel headers.
- **Body** (400, 13.5px, 1.45): default; prose capped near 68 to 70ch.
- **Label** (400 to 600, 12.5px): metadata, step detail, facts. Sentence case, no uppercase labels.
- **Stat** (600, 21px): the four numbers in the stat strip.

### Named Rules
**The One Family Rule.** One sans family for everything; mono only inside log wells.

## Layout

Two columns: a 236px sidebar (collapses to a 64px icon rail under 1000px) and a scrolling content area. Pages centre at max 1180px with 36px side padding (18px when narrow). Idle, the bench is one column: stat strip, then the device stage. When a phone is being worked on (`body.working`), it becomes a 360px device column that stays sticky beside a flexible process column (steps, action card, result, activity); under 1000px they stack. Gaps are 16px between panels; panel interior padding is 14 to 20px; steps use 10px vertical rhythm. History rows are a five-column grid that drops to three on narrow widths.

## Elevation & Depth

Tonal layering with hairlines. Panels, rows and controls have no shadow. Shadows exist only where something is physically floating or physical: the phone body (`0 18px 40px -12px #000000c0`, `0 24px 50px -14px #000000d0` once upright), the toast (`0 12px 30px -10px #000c`), and the soft ground shadow under the phone. The state-coloured halo is light cast by the phone, not elevation.

### Named Rules
**The Flat Panel Rule.** Panels, cards, buttons and fields stay flat; only the phone and the toast may cast a soft, blurred shadow.

## Shapes

Soft but not bubbly. Panels and cards 12px; buttons, fields, nav items and tiles 8px; large call-to-action 10px; pills and step marks and badges are 6px or full circles; the search field is a full pill (999px). Borders are always 1px hairlines; the phone is a 31px-radius handset silhouette.

## Components

### Buttons
- **Shape:** 8px radius, 34px tall, 14px side padding, weight 550; large variant 44px, 10px radius.
- **Primary:** Signal Blue fill, white text; hover Signal Blue High; active nudges down 1px.
- **Default:** Raised Graphite fill; hover High Graphite. **Quiet:** transparent, secondary ink, Control Graphite on hover. **Danger:** default fill with Fail Text colour.
- **Disabled:** Control Graphite fill, secondary ink, no pointer events.
- **Focus:** 2px accent outline, 2px offset.

### Panels
- 12px radius, Panel Graphite, 1px Hairline, no shadow; header row with bottom hairline. The stat strip is one panel with four cells divided by hairlines.

### Navigation
- Sidebar items: 8px radius, secondary ink; hover Panel Graphite; active Control Graphite with full ink. Footer holds a device status dot row and a switch (28 by 16, blue when on).

### Pills and Step Marks
- Pills are 24px tall, 6px radius, tint background with state-coloured text. Step marks are 22px circles: hollow hairline (pending), blue spinner (running), solid green, amber or red with a drawn check or cross (settled).

### Inputs
- 38px, 8px radius, Content Graphite fill, 1px Hairline Strong; focus turns border blue with a 3px 20% blue ring.

### Phone Stage (signature)
- A graphite handset lies flat, rotated -90deg, greyscale and dim, bobbing. On connect it springs upright (1.05s), a USB-C cable rises to the port, a white-blue spark fires, and a halo plus two pulse rings glow in the state colour (blue, amber for needs-you or return, green on pass, red on fail; red stops pulsing). While working, the stage shrinks to 272px and the screen shows a live step ring (62px, blue-white stroke) with title and detail. On pass, a green particle burst flies out once.
- A green rail runs through the step marks and fills as steps complete; on pass the top progress bar turns green.

## Do's and Don'ts

### Do:
- **Do** use only the graphite ramp for surfaces and separate rungs with a 1px hairline.
- **Do** reserve Signal Blue for the next action, progress and focus; use green, amber and red strictly for pass, needs-you, fail.
- **Do** keep controls at 8px radius and panels at 12px.
- **Do** draw icons as 16px line symbols, 1.6 stroke, round caps.
- **Do** ease with `cubic-bezier(.16,1,.3,1)` and use the spring `cubic-bezier(.34,1.45,.64,1)` only for the phone flip and mark pops.
- **Do** honour `prefers-reduced-motion` by disabling all animation and transition.

### Don't:
- **Don't** add a second accent hue or colour a surface with a state hue; tints are for pills, icon tiles and the running step only.
- **Don't** lift panels, cards or buttons with shadows.
- **Don't** introduce a display or web font; the system UI sans is the voice.
- **Don't** put motion on idle chrome; animation is for the phone stage, step state changes and result arrival.

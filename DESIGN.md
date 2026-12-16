---
name: North Pole Mail Room
description: A post-office sorting frame where letters to Santa become routed workshop work orders.
colors:
  manila: "#efdca8"
  manila-2: "#e4cb8e"
  cubby: "#dfc386"
  paper: "#fffdf6"
  rule: "#cdb57e"
  ink: "#14213d"
  muted: "#4f4630"
  air-blue: "#1e4fa3"
  air-blue-dk: "#163b7c"
  air-red: "#c8322a"
  red-ink: "#9e231c"
  wood: "#6b4f2a"
  zero: "#6f5b34"
  evergreen: "#1f6b45"
  evergreen-lt: "#2f8a57"
  gold: "#f2c14e"
typography:
  display:
    fontFamily: "Libre Franklin, system-ui, sans-serif"
    fontSize: "4.5rem"
    fontWeight: 900
    lineHeight: 0.95
    letterSpacing: "-0.03em"
    fontFeature: "\"tnum\" 1"
  headline:
    fontFamily: "Libre Franklin, system-ui, sans-serif"
    fontSize: "2.25rem"
    fontWeight: 900
    lineHeight: 1.15
    letterSpacing: "-0.02em"
  title:
    fontFamily: "Libre Franklin, system-ui, sans-serif"
    fontSize: "1.35rem"
    fontWeight: 900
    lineHeight: 1.15
    letterSpacing: "0.01em"
  count:
    fontFamily: "Libre Franklin, system-ui, sans-serif"
    fontSize: "2.5rem"
    fontWeight: 900
    lineHeight: 1
    fontFeature: "\"tnum\" 1"
  body:
    fontFamily: "Libre Franklin, system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
    fontFeature: "\"tnum\" 1"
  label:
    fontFamily: "Libre Franklin, system-ui, sans-serif"
    fontSize: "0.85rem"
    fontWeight: 800
    lineHeight: 1.2
    letterSpacing: "0.08em"
rounded:
  hole-label: "2px"
  frame: "4px"
  r: "6px"
  pill: "99px"
spacing:
  slip-y: "5px"
  slip-x: "8px"
  card-x: "14px"
  gutter: "18px"
  column: "32px"
  page-x: "clamp(16px, 4vw, 56px)"
components:
  button-primary:
    backgroundColor: "{colors.air-blue}"
    textColor: "#ffffff"
    rounded: "{rounded.r}"
    padding: "16px 26px"
  button-primary-hover:
    backgroundColor: "{colors.air-blue-dk}"
  button-secondary:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    rounded: "{rounded.r}"
    padding: "9px 14px"
  button-secondary-hover:
    backgroundColor: "{colors.manila-2}"
  engine-chip:
    textColor: "{colors.air-blue}"
    typography: "{typography.label}"
    rounded: "{rounded.pill}"
    padding: "2px 10px"
  pigeonhole:
    backgroundColor: "{colors.cubby}"
    padding: "12px"
    height: "220px"
  pigeonhole-label:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.manila}"
    rounded: "{rounded.hole-label}"
    padding: "3px 8px"
  slip:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    typography: "{typography.body}"
    padding: "5px 8px"
  slip-held:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.red-ink}"
  human-elf-tray:
    backgroundColor: "{colors.air-red}"
    textColor: "#ffffff"
    rounded: "0 0 6px 6px"
    padding: "12px 14px 14px"
  docket:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    padding: "0 0 14px"
  input-field:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.r}"
    padding: "12px"
---

# Design System: North Pole Mail Room

## Overview

**Creative North Star: "The Sorting Office"**

The interface is the back room of a post office at peak season: a manila counter, a wooden pigeonhole frame with eight recessed cubbies, white paper slips dropped into them, and a red-ink postmark cancelling the one number that matters. Every surface is a piece of mail-room stationery or furniture; nothing is a generic dashboard card. The hours-saved figure is not a KPI tile, it is the cancel stamp itself.

The world refuses the white KPI-card analytics dashboard with a Santa hat pasted on. Holiday spirit comes from the airmail material (chevron stripes, postmarks, double-ruled rubber stamps) and the copy voice, not from snowflakes, clip-art, or seasonal stock imagery. No raster assets ship; every mark is CSS or inline SVG. Movie callbacks (Rocky IV, Die Hard) live in copy only.

Motion is spent on one moment, the sort, plus ambient header snow.
- **Snow:** two tiled flake layers drift down the header only (CSS keyframes, linear, 11s and 16s). Never over data.
- **The sort:** letters fly from the Sort button into their pigeonholes, staggered 110ms (Web Animations API, 560ms, `cubic-bezier(0.77, 0, 0.175, 1)`). Each slip settles in (220ms, `cubic-bezier(0.23, 1, 0.32, 1)`) and the cubby count ticks up. Then the postmark stamps down (260ms ease-out) and the dockets deal in (260ms, 50ms stagger). The Sort button reads "Training montage…" until the sequence ends.
- **Finale:** one snow-and-confetti burst over the frame per sort (about 1.3s ease-out), with the "Yippee-ki-yay" status.
- **Reduced motion:** snow stops; slips and dockets fade in without moving; no flights, no burst. CSS animations and transitions are off.

**Key Characteristics:**
- Manila ground, ink-navy type, airmail red and blue as the only accents.
- A wooden frame of recessed manila cubbies is the signature layout.
- Paper slips and paper dockets carry content; red marks mean a human must look.
- Libre Franklin throughout: heavy uppercase heads, tabular numerals everywhere.
- Flat stationery with one structural depth cue: the inset shadow of a cubby.

## Colors

A warm paper palette of manila and wood, set off by the two airmail inks: blue for action, red for the postmark and anything held for a person.

### Primary
- **Airmail Blue** (#1e4fa3): the primary button, focus ring, selection, engine chip, work-order numbers, and the blue chevron in airmail stripes.
- **Airmail Blue Deep** (#163b7c): primary button hover only.

### Secondary
- **Airmail Red** (#c8322a): the airmail stripe's red chevron, the human-elf tray, held-slip and flagged-docket borders, the double-ruled stamp border, top-priority stars.
- **Postmark Red Ink** (#9e231c): text set in red: the postmark, held slips, stamps, reasons, error status. Use this, not Airmail Red, for any red text on light ground.

### Neutral
- **Manila** (#efdca8): page ground and Santa's reply panel.
- **Manila Shade** (#e4cb8e): secondary-button hover and the sorting pulse target.
- **Cubby** (#dfc386): the recessed pigeonhole floor.
- **Paper** (#fffdf6): slips, dockets, inputs, and the white of the airmail stripe.
- **Rule** (#cdb57e): hairline borders on slips, inputs, dashed reply and empty-state outlines, footer rule.
- **Ink Navy** (#14213d): all primary text, heavy structural rules, docket borders, pigeonhole labels.
- **Ledger Brown** (#4f4630): muted secondary text (hints, notes, `who` on slips, field keys).
- **Wood** (#6b4f2a): the pigeonhole frame and the tray's bolt-on border.
- **Empty Count** (#6f5b34): the count in an empty cubby (large text only; 3.8:1 on Cubby).

### Festive (illustration only)
- **Evergreen** (#1f6b45) and **Evergreen Light** (#2f8a57): the garland over the pigeonhole frame and stamp art.
- **Gold** (#f2c14e): stars, ribbons and ornament caps in stamp art; confetti.
These, plus Airmail Red berries and ornaments, live only inside illustrations (garland, postage stamps, snow, the finale burst). They never carry UI meaning.

### Named Rules
**The Two Inks Rule.** Blue means "do this"; red means "a person must look". Never use red for a decorative UI accent or blue for a warning. Exception: inside festive illustrations (garland berries, stamp art, confetti), red is just a holiday color and never signals state.

**The Red Text Rule.** Red type on light ground is always Postmark Red Ink (#9e231c, 5.7:1 on Manila); Airmail Red is for fills, borders and stripes. White text sits on Airmail Red (5.3:1).

## Typography

**Display / Body / Label Font:** Libre Franklin (self-hosted variable woff2, weights 100–900, latin and latin-ext subsets), falling back to `system-ui, sans-serif`. One family does all the work: weight 900 uppercase for heads, 400 for reading, 800 tracked uppercase for labels. `font-variant-numeric: tabular-nums` is set on `body` so every figure aligns.

### Hierarchy
- **Display** (900, 4.5rem, line-height 0.95, -0.03em; 3.25rem under 700px): the hours-saved figure inside the postmark. One per page.
- **Headline** (900, 2.25rem, uppercase, -0.02em): the brand name.
- **Title** (900, 1.35rem, uppercase, 0.01em): section heads and docket child names (docket names are not uppercased).
- **Count** (900, 2.5rem, line-height 1): the gift count at the foot of each pigeonhole.
- **Body** (400, 1rem, line-height 1.5): letters, slips, docket fields, reply drafts. Status line runs 700 at 1.15rem.
- **Label** (800, 0.8–0.95rem, uppercase, 0.02–0.18em tracking): pigeonhole labels, engine chip, postmark ring text, tray heading, work-order numbers, the "Santa's reply" field label.

### Named Rules
**The Heavy Head Rule.** Headings are weight 900 and uppercase; there is no light or italic display style in this world.

## Layout

Two-column grid on desktop: a fixed sack column (`minmax(300px, 360px)`) and a fluid frame column, 32px gap, page inset `clamp(16px, 4vw, 56px)`. Work orders span both columns below. Under 1100px the grid collapses to one column; under 700px the pigeonhole frame drops from 4×2 to 2×4, cubbies shrink from 220px to 120px min-height, and the postmark's wavy cancel is hidden.

The header is a wrapping flex row: brand left, postmark and the Sort button right, closed by a 2px Ink Navy rule. A 12px airmail stripe runs full-bleed above everything.

Dockets use `repeat(auto-fill, minmax(300px, 1fr))` with an 18px gap. Internal docket rhythm is 14px horizontal padding with 5px row padding and 1px hairline row separators (#e6dcc4).

## Elevation & Depth

Flat stationery. Depth appears only where the physical object has it.

**Shadow Vocabulary:**
- **Cubby recess** (`inset 0 12px 18px -8px rgba(70, 48, 15, .45)`): the top lip of every pigeonhole, so cubbies read as holes in the wood.
- **Slip lift** (`0 1px 2px rgba(70, 48, 15, .15)`): paper slips resting in a cubby.

No other shadows. Dockets, buttons and the tray are flat with borders.

### Named Rules
**The Real Object Rule.** A shadow is allowed only where a physical mail-room object would cast or receive one; never for card elevation or hover lift.

## Shapes

Mostly square paper edges. Radii: 2px on pigeonhole labels, 4px on the frame's top corners, 6px (`--r`) on buttons, inputs, the empty state and the tray's bottom corners, a full pill (99px) on the engine chip only. Slips and dockets have no radius.

Recurring form language from the post office:
- **Airmail chevrons:** a 135° repeating gradient of red, paper, blue, paper. Used at 20px/10px bands for the page-top stripe and at 10px/5px bands as a 6px `border-image` on tray envelopes.
- **Postmark:** two concentric SVG ellipses in Postmark Red Ink with `vector-effect: non-scaling-stroke`, rotated -3deg, plus four wavy cancel bars.
- **Rubber stamp:** 3px double Airmail Red border, red-ink uppercase 900 text, rotated -4deg.
- **Borders:** 2px Ink Navy for structure (header, docket heads, study divider, secondary button), 1.5px Rule for inputs, 1px Rule for slips, dashed Rule for reply panels and the empty state.

## Components

### Buttons
Stamped and solid. Both inherit Libre Franklin, 6px radius, a 180ms ease-out background transition and a 1px press-down on `:active`; disabled is 0.6 opacity with a progress cursor.
- **Primary** ("Sort the mail"): Airmail Blue fill, white 800 text at 1.25rem, 16px 26px padding; hover Airmail Blue Deep. Busy label reads "Training montage…".
- **Secondary** ("Load the sample sack"): transparent with 2px Ink Navy border, 700 weight, 9px 14px padding; hover Manila Shade fill.

### Engine chip
Airmail Blue outline pill (2px border, 99px radius), 800 uppercase 0.85rem with 0.06em tracking. Reports which engine sorted the mail.

### Inputs
Paper fill, 1.5px Rule border, 6px radius. The letter textarea is 300px min-height (180px on mobile), vertically resizable; focus swaps the border to Airmail Blue plus the global 3px Airmail Blue focus outline at 2px offset. Time-study number inputs sit in a `1fr 110px` grid under a collapsible `details` with a 2px Ink Navy top rule.

### Postmark (signature)
The hours-saved figure set as a red-ink cancel directly on the manila: tracked ring text "North Pole · Dec 2026", the Display figure, an uppercase label, and the live math line in muted body. `aria-live="polite"` so changes announce.

### Pigeonhole frame (signature)
A 4×2 grid of Cubby holes inside a 3px Wood frame with 6px Wood gutters. Each hole: a full-width Ink Navy label bar with Manila uppercase text, up to four paper slips (then "+N more"), and the Count pinned to the bottom. Empty holes show the count in Empty Count. While sorting (`aria-busy="true"`) cubbies pulse to Manila Shade (1s ease-in-out, alternate).

### Slips
Paper, 1px Rule border, 5px 8px padding, Slip lift shadow, gift then "· child" in muted. **Held** slips switch to Postmark Red Ink text, Airmail Red border, weight 600, and append "(held)".

### Human-elf tray
Bolts onto the foot of the frame: Airmail Red fill, 3px Wood border with no top, bottom radius 6px. White uppercase 900 heading; each held letter is a paper envelope edged with the 6px airmail-chevron border image. Hidden when nothing is held.

### Docket (work order)
Paper card, 1.5px Ink Navy border, no radius. Header row: child name in Title weight left, `WO-0001` in Airmail Blue 800 tracked right, 2px Ink Navy rule below. Field rows with hairline separators; top-priority gifts get an Airmail Red SVG star and 800 weight. Santa's reply sits in a Manila panel with a dashed Rule border. **Flagged** dockets take a 2px Airmail Red border, the rubber stamp "Held for a human elf", and the reason in red ink.

### Empty state
2px dashed Rule border, 6px radius, 28px padding, centered muted text that tells the presenter the next action.

## Do's and Don'ts

### Do:
- **Do** keep the ground Manila (#efdca8) and the content on Paper (#fffdf6); the page is a mail-room counter, not a white canvas.
- **Do** reserve Airmail Blue (#1e4fa3) for the action and Airmail Red (#c8322a) for held-for-a-human states and airmail marks.
- **Do** set red text in Postmark Red Ink (#9e231c), never Airmail Red.
- **Do** keep every number tabular and heavy (900) when it is a count or the headline figure.
- **Do** build new holiday or post-office marks from CSS gradients and inline SVG in the two inks, like the airmail stripe, postmark and rubber stamp.
- **Do** keep movie callbacks in copy ("Training montage…", "Welcome to the party, pal", "Yippee-ki-yay").
- **Do** give every new animation a reduced-motion variant: CSS goes under the `prefers-reduced-motion: reduce` block, and JS checks `REDUCE.matches` (opacity only, no movement).

### Don't:
- **Don't** use white KPI cards, drop-shadow elevation, or hover lift; the only shadows are the cubby recess and slip lift.
- **Don't** add a second typeface or a light/italic display style; Libre Franklin 900 uppercase is the head voice.
- **Don't** add film stills, logos, likenesses, Santa-hat clip-art or stock holiday imagery.
- **Don't** round slips or dockets, or pill-shape anything except the engine chip.
- **Don't** use red decoratively; a red mark always means a person must look.

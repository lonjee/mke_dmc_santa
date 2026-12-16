# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
Primary: the judges ("Santa") at the North Pole Efficiency Challenge hackathon, watching a live 3-minute pitch on a projector or laptop. They score hours saved, the demo, use of AI, the pitch, and holiday spirit.
Fictional end user the demo portrays: Mail Room elves who today read, decode, log, route and reply to every letter to Santa by hand.

## Product Purpose
Turn letters to Santa into routed workshop work orders so elves approve instead of transcribe. Success in the pitch: judges see a sack of letters get sorted in seconds and the elf-hours-saved number lands.

## Positioning
Sorts the letters and also routes each gift to a specific workshop, drafts Santa's reply, and flags sad or sensitive letters for a human elf. Care for the child is part of the product, not an afterthought.

## Operating Context
Live demo: presenter clicks "Load sample sack", then "Sort the mail". Desktop/projector first. Hosted at https://mkedmc.lonjee.me (Heroku). Runs on offline demo rules or Claude when an API key is set.

## Capabilities and Constraints
- Single static HTML file (`static/index.html`), inline CSS + vanilla JS, no build step, no framework, served by a tiny Python stdlib server.
- API: `GET /api/config` (samples, departments, assumptions, engine), `POST /api/triage` (results + summary).
- 8 workshops: Plush & Dolls, Electronics & Gadgets, Wood Shop, Books, Sports & Outdoors, Arts & Crafts, Games & Puzzles, Non-Toy Wishes.
- Editable time-study assumptions (letters/season, manual minutes, AI review minutes) drive the hours-saved number.
- Holiday animations are planned next.

## Brand Commitments
- Name "North Pole Mail Room" stays.
- Playful Santa/elf voice; labels and microcopy may be rewritten to fit the design.
- Callbacks to the Christmas movies Rocky IV and Die Hard, as copy and moments only (no film stills, logos or likenesses). Examples: the sort as a training montage, the letter mountain as the giant opponent, "Welcome to the party, pal" when results land, a "Yippee-ki-yay" finish, "Now I have a sorting machine. Ho-ho-ho."
- Avoid looking corporate; holiday spirit is a judging criterion.

## Evidence on Hand
- 6 sample letters in `samples.py`. Default assumptions: 2,000,000 letters/season, 6 min manual, 0.5 min review, giving ~183,333 elf-hours saved.
- No real usage data, testimonials or metrics; do not invent any.

## Product Principles
- The hours-saved number is the headline; everything supports it.
- Sensitive letters always stand out and are handled gently.
- Instant comprehension for a viewer who has never seen it before.
- Works offline; the demo must never fail on stage.

## Accessibility & Inclusion
Readable on a projector (large type, strong contrast). Respect prefers-reduced-motion for the planned animations.

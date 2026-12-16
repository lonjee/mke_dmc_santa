# 🎅 North Pole Mail Room

**North Pole Efficiency Challenge entry.** Department: the Mail Room.

Elves read millions of letters to Santa by hand. For each letter they decode the handwriting, log every
gift, route it to the right workshop, check for good deeds and write a reply. This tool hands that
work to AI. Claude turns each letter into a work order, and an elf just approves it.

## What it does

For every letter, it produces:
- **Wishlist**: each gift, with the top wish starred, routed to one of 8 workshops (Plush, Electronics, Wood Shop, …)
- **Nice-list evidence**: good deeds the child mentions
- **Human-elf flag**: sad or sensitive letters (a parent who is deployed, illness, grief) go to a real elf and get no gift talk
- **Reply draft**: a warm 2–3 sentence reply from Santa that never promises a specific gift
- **Dashboard**: load on each workshop, plus elf-hours saved

## The pitch: hours saved

| | Minutes per letter |
|---|---|
| Today: read, decode, log, route, reply | 6.0 |
| With the Mail Room: an elf reviews the AI work order | 0.5 |
| **Saved** | **5.5** |

At 2,000,000 letters a season, that is **~183,000 elf-hours** handed back. You can edit all three numbers live in the UI.
And Santa still personally reads every letter flagged ⚑, because those are the ones that matter.

## Run it

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python app.py          # http://localhost:8765
```

Then click **Load sample sack** → **Sort the mail ✨**.

### Engines
- **Claude** (`claude-opus-5-5`, structured JSON output): used automatically when credentials exist:
  `ant auth login` (or set `ANTHROPIC_API_KEY`).
- **Offline demo rules**: used when there are no credentials, or when `NORTH_POLE_DEMO=1` is set, so the demo works with no Wi-Fi.
  If a Claude call fails, that letter falls back to the rules and gets flagged for a human.

## Deploy to Heroku

`Procfile`, `.python-version` and `requirements.txt` are ready. After `heroku create` and `git push heroku main`,
the app runs in offline demo mode. Turn on Claude with `heroku config:set ANTHROPIC_API_KEY=...`.

## Tests

```bash
.venv/bin/python -m pytest -q
```

They cover the parser on every sample, routing, the human-elf flag, the hours math, the exact Claude
request shape (using a mocked HTTP layer) and the HTTP server end to end.

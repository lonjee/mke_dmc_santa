"""North Pole Mail Room: turn letters to Santa into routed, ready-to-build work orders.

Two engines:
  * "claude" - Claude reads each letter and returns structured JSON (needs credentials)
  * "demo"   - offline rule-based parser so the demo never fails on stage
"""
from __future__ import annotations

import json
import os
import re
from concurrent.futures import ThreadPoolExecutor

MODEL = "claude-opus-5-5"

DEPARTMENTS = [
    "Plush & Dolls",
    "Electronics & Gadgets",
    "Wood Shop",
    "Books",
    "Sports & Outdoors",
    "Arts & Crafts",
    "Games & Puzzles",
    "Non-Toy Wishes",
]

# Default time-study assumptions (editable in the UI).
DEFAULT_ASSUMPTIONS = {
    "letters_per_season": 2_000_000,
    "manual_minutes_per_letter": 6.0,   # read, decode handwriting, log items, route, draft reply
    "ai_review_minutes_per_letter": 0.5,  # elf skims the AI work order and approves
}

LETTER_SCHEMA = {
    "type": "object",
    "properties": {
        "child_name": {"type": "string"},
        "age": {"type": ["integer", "null"]},
        "location": {"type": "string"},
        "wishlist": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "item": {"type": "string"},
                    "department": {"type": "string", "enum": DEPARTMENTS},
                    "priority": {"type": "string", "enum": ["top", "normal"]},
                },
                "required": ["item", "department", "priority"],
                "additionalProperties": False,
            },
        },
        "nice_evidence": {"type": "array", "items": {"type": "string"}},
        "needs_human_elf": {"type": "boolean"},
        "human_elf_reason": {"type": "string"},
        "reply_draft": {"type": "string"},
    },
    "required": [
        "child_name", "age", "location", "wishlist", "nice_evidence",
        "needs_human_elf", "human_elf_reason", "reply_draft",
    ],
    "additionalProperties": False,
}

SYSTEM_PROMPT = f"""You work in the North Pole Mail Room. You read one letter to Santa and turn it
into a work order for the elves.

- wishlist: every item the child asks for, in their words but tidied. Mark the one they want most
  (or the first one if unclear) as "top"; the rest "normal". Route each to exactly one of:
  {", ".join(DEPARTMENTS)}. Wishes that are not toys (a pet, snow, a family member's health,
  someone coming home) go to "Non-Toy Wishes".
- nice_evidence: short quotes or paraphrases of good deeds the child mentions. Empty if none.
- needs_human_elf: true when the letter shows the child is sad, worried, grieving, unsafe, or
  asks for something only a person should answer (a sick parent, a family member deployed, money
  troubles). Explain why in human_elf_reason; otherwise leave it "".
- reply_draft: a warm 2-3 sentence reply from Santa addressed to the child by name. Never promise
  a specific gift. If needs_human_elf is true, keep it gentle and do not mention gifts.
- Unknown name -> "Unknown"; unknown age -> null; unknown location -> "".
"""


def has_claude_credentials() -> bool:
    if os.environ.get("NORTH_POLE_DEMO") == "1":
        return False
    if os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"):
        return True
    return os.path.isdir(os.path.expanduser("~/.config/anthropic"))


# ---------------------------------------------------------------- Claude engine

def _claude_one(client, letter: str) -> dict:
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=4000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        output_config={
            "effort": "low",
            "format": {"type": "json_schema", "schema": LETTER_SCHEMA},
        },
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"<letter>\n{letter}\n</letter>"}],
    )
    if response.stop_reason == "refusal":
        raise RuntimeError("Claude declined this letter; route it to a human elf.")
    if response.stop_reason == "max_tokens":
        raise RuntimeError("Response was cut off.")
    text = next(b.text for b in response.content if b.type == "text")
    return json.loads(text)


def triage_with_claude(letters: list[str], client=None) -> list[dict]:
    import anthropic

    client = client or anthropic.Anthropic()

    def run(letter: str) -> dict:
        try:
            result = _claude_one(client, letter)
        except Exception as exc:  # one bad letter must not sink the batch
            result = _error_result(letter, str(exc))
        result["engine"] = "claude"
        return result

    with ThreadPoolExecutor(max_workers=6) as pool:
        return list(pool.map(run, letters))


def _error_result(letter: str, message: str) -> dict:
    fallback = triage_demo_one(letter)
    fallback["needs_human_elf"] = True
    fallback["human_elf_reason"] = f"AI unavailable ({message}); parsed by rules instead."
    return fallback


# ---------------------------------------------------------------- Demo engine

_DEPT_KEYWORDS = [
    ("Non-Toy Wishes", r"puppy|kitten|dog|cat|pony|snow|come home|get better|healthy|sick|deployed|daddy back|mommy back|grandma|grandpa"),
    ("Electronics & Gadgets", r"tablet|ipad|phone|robot|drone|video game|console|switch|headphones|camera|laptop|computer|walkie"),
    ("Books", r"book|novel|comic|encyclopedia"),
    ("Sports & Outdoors", r"bike|bicycle|ball|skate|scooter|sled|hockey|soccer|football|basketball|tent|fishing"),
    ("Arts & Crafts", r"paint|crayon|marker|art|craft|bead|clay|sketch|easel|sewing|knit"),
    ("Games & Puzzles", r"puzzle|board game|game|cards|lego|chess|rubik"),
    ("Wood Shop", r"wooden|train|dollhouse|rocking horse|blocks|treehouse"),
    ("Plush & Dolls", r"doll|teddy|stuffed|plush|bear|unicorn|barbie|action figure"),
]

_SAD_PATTERNS = r"sick|hospital|cancer|passed away|died|miss (my|him|her)|deployed|lost (his|her|my) job|scared|sad|lonely|divorce|no money|can't afford|crying|come home"
_NICE_PATTERNS = r"(I (helped|shared|cleaned|fed|walked|read|tried|was nice|was good|gave|made)[^.!?\n]*)"
_WISH_PATTERNS = r"(?:I (?:really |would really |would )?(?:want|wish for|would like|hope (?:I|to) get)|please (?:bring|get)(?: me)?|can I (?:please )?have|my wish is(?: for)?)\s+(?:a |an |some |the )?([^.!?\n]+)"


def _department_for(item: str) -> str:
    lowered = item.lower()
    for dept, pattern in _DEPT_KEYWORDS:
        if re.search(pattern, lowered):
            return dept
    return "Games & Puzzles"


def _split_items(fragment: str) -> list[str]:
    fragment = re.sub(r"\s+(for christmas|this year|please|so much)\b.*$", "", fragment, flags=re.I)
    parts = re.split(r",\s*(?:and\s+)?|\s+and\s+(?:a |an |some |the )?", fragment)
    items = []
    for p in parts:
        p = re.sub(r"^(?:a |an |some |the )", "", p.strip(), flags=re.I).strip(" .")
        if p and len(p) < 60:
            items.append(p)
    return items


def triage_demo_one(letter: str) -> dict:
    flat = re.sub(r"\s+", " ", letter)  # wishes often wrap across lines
    name_m = re.search(r"(?:my name is|I am|I'm|it's|this is|love,|from,|sincerely,)\s*([A-Z][a-z]+)", letter, re.I)
    name = name_m.group(1).capitalize() if name_m else "Unknown"
    if name.lower() in {"a", "very", "really", "so"}:
        name = "Unknown"
    age_m = (re.search(r"(\d{1,2})\s*(?:years? old|yrs? old)", letter, re.I)
             or re.search(r"\b(?:I'm|I am)\s+(\d{1,2})\b", letter, re.I))
    loc_m = re.search(r"(?i:I live in|from)\s+([A-Z][a-zA-Z]+(?:[ ,]+[A-Z][a-zA-Z]+)?)", letter)

    items: list[str] = []
    for m in re.finditer(_WISH_PATTERNS, flat, re.I):
        for it in _split_items(m.group(1)):
            if it.lower() not in {i.lower() for i in items}:
                items.append(it)

    wishlist = [
        {"item": it, "department": _department_for(it), "priority": "top" if i == 0 else "normal"}
        for i, it in enumerate(items)
    ]
    nice = [m.group(1).strip() for m in re.finditer(_NICE_PATTERNS, flat, re.I)][:3]
    sad = re.search(_SAD_PATTERNS, letter, re.I)
    greeting = f"Dear {name}," if name != "Unknown" else "Dear friend,"
    if sad:
        reply = f"{greeting} thank you for trusting me with what is in your heart. The elves and I are thinking of you and your family this Christmas. Love, Santa"
    else:
        reply = f"{greeting} thank you for your wonderful letter! The elves have it on the workshop board. Keep being kind. Ho ho ho, Santa"
    return {
        "child_name": name,
        "age": int(age_m.group(1)) if age_m else None,
        "location": loc_m.group(1).strip(" ,") if loc_m else "",
        "wishlist": wishlist,
        "nice_evidence": nice,
        "needs_human_elf": bool(sad),
        "human_elf_reason": f"Letter mentions \"{sad.group(0)}\"; a person should read this one." if sad else "",
        "reply_draft": reply,
        "engine": "demo",
    }


def triage_demo(letters: list[str]) -> list[dict]:
    return [triage_demo_one(l) for l in letters]


# ---------------------------------------------------------------- Summary math

def summarize(results: list[dict], assumptions: dict | None = None) -> dict:
    a = {**DEFAULT_ASSUMPTIONS, **(assumptions or {})}
    by_dept = {d: 0 for d in DEPARTMENTS}
    for r in results:
        for w in r["wishlist"]:
            by_dept[w["department"]] = by_dept.get(w["department"], 0) + 1
    saved_min = a["manual_minutes_per_letter"] - a["ai_review_minutes_per_letter"]
    flagged = sum(1 for r in results if r["needs_human_elf"])
    return {
        "letters": len(results),
        "items": sum(by_dept.values()),
        "flagged_for_human": flagged,
        "by_department": by_dept,
        "assumptions": a,
        "hours_saved_this_batch": round(len(results) * saved_min / 60, 2),
        "hours_saved_per_season": round(a["letters_per_season"] * saved_min / 60),
    }


def triage(letters: list[str], engine: str = "auto") -> tuple[list[dict], str]:
    letters = [l.strip() for l in letters if l and l.strip()]
    if engine == "auto":
        engine = "claude" if has_claude_credentials() else "demo"
    results = triage_with_claude(letters) if engine == "claude" else triage_demo(letters)
    return results, engine

import json
import sys
import threading
import urllib.error
import urllib.request
from pathlib import Path

import httpx2 as httpx
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import anthropic  # noqa: E402
import triage  # noqa: E402
from samples import SAMPLE_LETTERS  # noqa: E402


def test_demo_parses_every_sample():
    results = triage.triage_demo(SAMPLE_LETTERS)
    names = [r["child_name"] for r in results]
    assert names == ["Maya", "Leo", "Ava", "Jackson", "Priya", "Noah"]
    for r in results:
        assert r["wishlist"], f"no items for {r['child_name']}"
        assert all(w["department"] in triage.DEPARTMENTS for w in r["wishlist"])


def test_demo_items_and_routing_for_maya():
    maya = triage.triage_demo_one(SAMPLE_LETTERS[0])
    assert maya["age"] == 7 and maya["location"] == "Milwaukee"
    items = {w["item"]: w["department"] for w in maya["wishlist"]}
    assert items == {
        "purple bike": "Sports & Outdoors",
        "unicorn plush": "Plush & Dolls",
        "big box of crayons": "Arts & Crafts",
    }
    assert maya["wishlist"][0]["priority"] == "top"
    assert maya["nice_evidence"]


def test_sad_letter_goes_to_human_elf():
    ava = triage.triage_demo_one(SAMPLE_LETTERS[2])
    assert ava["needs_human_elf"] is True
    assert "gift" not in ava["reply_draft"].lower()
    assert not triage.triage_demo_one(SAMPLE_LETTERS[0])["needs_human_elf"]


def test_hours_saved_math():
    results = triage.triage_demo(SAMPLE_LETTERS)
    s = triage.summarize(results, {"letters_per_season": 1200,
                                   "manual_minutes_per_letter": 6,
                                   "ai_review_minutes_per_letter": 1})
    assert s["hours_saved_per_season"] == 100  # 1200 * 5 min / 60
    assert s["hours_saved_this_batch"] == 0.5  # 6 * 5 / 60
    assert s["items"] == sum(len(r["wishlist"]) for r in results)
    assert s["flagged_for_human"] >= 1


def test_claude_request_shape_and_parsing():
    """Mock the HTTP layer: checks what we send to the API and that we parse the reply."""
    seen = {}
    fake = {
        "child_name": "Maya", "age": 7, "location": "Milwaukee",
        "wishlist": [{"item": "purple bike", "department": "Sports & Outdoors", "priority": "top"}],
        "nice_evidence": ["helped rake leaves"], "needs_human_elf": False,
        "human_elf_reason": "", "reply_draft": "Dear Maya, ...",
    }

    def handler(request: httpx.Request) -> httpx.Response:
        seen["body"] = json.loads(request.content)
        seen["beta"] = request.headers.get("anthropic-beta")
        return httpx.Response(200, json={
            "id": "msg_1", "type": "message", "role": "assistant", "model": triage.MODEL,
            "content": [{"type": "text", "text": json.dumps(fake)}],
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": 1, "output_tokens": 1},
        })

    client = anthropic.Anthropic(api_key="test", http_client=httpx.Client(transport=httpx.MockTransport(handler)))
    out = triage.triage_with_claude([SAMPLE_LETTERS[0]], client=client)
    assert out[0]["child_name"] == "Maya" and out[0]["engine"] == "claude"
    body = seen["body"]
    assert body["model"] == "claude-opus-5-5"
    assert body["fallbacks"] == "default"
    assert body["output_config"]["format"]["type"] == "json_schema"
    assert "thinking" not in body
    assert "server-side-fallback-2026-07-01" in seen["beta"]


def test_claude_failure_falls_back_to_rules():
    def handler(request):
        return httpx.Response(500, json={"type": "error", "error": {"type": "api_error", "message": "boom"}})

    client = anthropic.Anthropic(api_key="test", max_retries=0,
                                 http_client=httpx.Client(transport=httpx.MockTransport(handler)))
    out = triage.triage_with_claude([SAMPLE_LETTERS[0]], client=client)
    assert out[0]["child_name"] == "Maya"
    assert out[0]["engine"] == "demo" and out[0]["needs_human_elf"] is False  # fallback is labeled, not flagged


@pytest.fixture()
def server(monkeypatch):
    monkeypatch.delenv("USE_AI", raising=False)
    import app
    from http.server import ThreadingHTTPServer
    srv = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()


def test_http_end_to_end(server):
    html = urllib.request.urlopen(server + "/").read().decode()
    assert "North Pole Mail Room" in html
    cfg = json.loads(urllib.request.urlopen(server + "/api/config").read())
    assert cfg["engine"] == "demo" and len(cfg["samples"]) == 6
    req = urllib.request.Request(server + "/api/triage", method="POST",
                                 data=json.dumps({"letters": cfg["samples"]}).encode(),
                                 headers={"Content-Type": "application/json"})
    data = json.loads(urllib.request.urlopen(req).read())
    assert data["summary"]["letters"] == 6
    assert data["summary"]["hours_saved_per_season"] == round(2_000_000 * 5.5 / 60)


def test_demo_short_forms():
    jackson = triage.triage_demo_one(SAMPLE_LETTERS[3])
    noah = triage.triage_demo_one(SAMPLE_LETTERS[5])
    assert (jackson["age"], jackson["location"]) == (9, "Waukesha")
    assert (noah["age"], noah["location"]) == (5, "Wauwatosa")
    assert {w["department"] for w in noah["wishlist"]} == {"Non-Toy Wishes"}


def test_fonts_served_and_traversal_blocked(server):
    font = urllib.request.urlopen(server + "/fonts/libre-franklin-latin.woff2")
    assert font.headers["Content-Type"] == "font/woff2" and len(font.read()) > 1000
    for bad in ("/fonts/../app.py", "/fonts/%2e%2e/app.py", "/fonts/nope.woff2"):
        with pytest.raises(urllib.error.HTTPError) as e:
            urllib.request.urlopen(server + bad)
        assert e.value.code == 404


@pytest.mark.parametrize("env,expected", [
    ({}, "demo"),
    ({"GEMINI_API_KEY": "g"}, "demo"),                                   # key alone does nothing
    ({"USE_AI": "1"}, "demo"),                                           # switch without a key
    ({"USE_AI": "0", "GEMINI_API_KEY": "g"}, "demo"),
    ({"USE_AI": "1", "ANTHROPIC_API_KEY": "a"}, "claude"),
    ({"USE_AI": "1", "GEMINI_API_KEY": "g"}, "gemini"),
    ({"USE_AI": "1", "GEMINI_API_KEY": "g", "ANTHROPIC_API_KEY": "a"}, "gemini"),
])
def test_use_ai_toggle(monkeypatch, env, expected):
    for k in ("USE_AI", "GEMINI_API_KEY", "ANTHROPIC_API_KEY"):
        monkeypatch.delenv(k, raising=False)
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    assert triage.ai_engine() == expected


GOOD = {"child_name": "Maya", "age": 7, "location": "Milwaukee",
        "wishlist": [{"item": "purple bike", "department": "Sports & Outdoors", "priority": "top"},
                     {"item": "kazoo", "department": "Music Dept", "priority": "urgent"}],
        "nice_evidence": ["raked leaves"], "needs_human_elf": False, "human_elf_reason": "",
        "reply_draft": "Dear Maya, ..."}


def test_gemini_request_shape_and_cleaning(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    seen = {}

    def post(req):
        seen["url"], seen["body"], seen["key"] = req.full_url, json.loads(req.data), req.get_header("X-goog-api-key")
        return {"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": json.dumps(GOOD)}]}}]}

    r = triage.triage_with_gemini([SAMPLE_LETTERS[0]], post=post)[0]
    assert seen["url"].endswith("/v1beta/models/gemini-4-hydrogen:generateContent")
    assert seen["key"] == "test-key" and "test-key" not in seen["url"]
    assert seen["body"]["generationConfig"]["responseMimeType"] == "application/json"
    assert "Maya" in seen["body"]["contents"][0]["parts"][0]["text"]
    assert r["engine"] == "gemini" and r["child_name"] == "Maya"
    assert r["wishlist"][1] == {"item": "kazoo", "department": "Games & Puzzles", "priority": "normal"}  # cleaned


@pytest.mark.parametrize("reply", [
    {"candidates": [{"finishReason": "SAFETY"}]},
    {"promptFeedback": {"blockReason": "SAFETY"}},
    {"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": "not json"}]}}]},
    {"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": "{}"}]}}]},
])
def test_gemini_failures_fall_back_to_rules(monkeypatch, reply):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    out = triage.triage_with_gemini([SAMPLE_LETTERS[0]], post=lambda req: reply)
    assert out[0]["engine"] == "demo" and out[0]["child_name"] == "Maya" and out[0]["wishlist"]


def test_engine_reported_as_demo_when_every_ai_call_fails(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    monkeypatch.setattr(triage, "triage_with_gemini", lambda letters: [dict(triage.triage_demo_one(l), engine="demo") for l in letters])
    _, engine = triage.triage(SAMPLE_LETTERS[:2], "gemini")
    assert engine == "demo"

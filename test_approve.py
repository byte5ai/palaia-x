"""Approve in the real page in a real browser and publish with its signature."""

import json
import os
import pathlib

import pytest
from fastmcp import Client
from playwright.async_api import async_playwright

from server import build
from test_server import USER, traffic  # noqa: F401

pytestmark = pytest.mark.anyio
PAGE = (pathlib.Path(__file__).parent / "approve.html").as_uri()
TEXT = 'Grüße "aus" 東京 👨\u200d👩\u200d👧 {ok}\n\nZeile \\n 2'


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def page():
    # The installed Chrome, or the browser at X_TEST_BROWSER.
    path = os.getenv("X_TEST_BROWSER")
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            **({"executable_path": path} if path else {"channel": "chrome"})
        )
        page = await browser.new_page()
        await page.goto(PAGE)
        await page.wait_for_function("document.getElementById('publicKey').textContent")
        yield page
        await browser.close()


PASTES = {
    "compact": lambda result: json.dumps(result["preview"], separators=(",", ":")),
    "reordered and indented": lambda result: json.dumps(
        result["preview"], indent=2, sort_keys=True, ensure_ascii=False
    ),
    "code block with a sentence": lambda result: (
        "Here is your preview:\n```json\n" + json.dumps(result["preview"], indent=4) + "\n```\n"
    ),
    "whole tool result": lambda result: json.dumps(result),
}


@pytest.mark.parametrize("paste", PASTES.values(), ids=PASTES.keys())
async def test_approval_survives_formatting(page, traffic, monkeypatch, paste):  # noqa: F811
    calls, responses = traffic
    monkeypatch.setenv("X_USER_ID", USER["id"])
    monkeypatch.setenv("X_APPROVAL_KEY", await page.text_content("#publicKey"))
    async with Client(build()) as c:
        responses.append((200, {"data": USER}))
        result = (await c.call_tool("preview_post", {"text": TEXT})).data
        await page.fill("#input", paste(result))
        assert await page.text_content("#post") == TEXT
        await page.click("#approve")
        await page.wait_for_selector("#result", state="visible")
        approval = await page.text_content("#signature")
        responses.extend([(200, {"data": USER}), (201, {"data": {"id": "789", "text": TEXT}})])
        published = await c.call_tool("publish_post", {"approval": approval})
        assert published.data["id"] == "789"
        assert json.loads(calls[-1].body) == {"text": TEXT}


@pytest.mark.parametrize(
    ("change", "notice"),
    [({"expires": 1}, "expired"), ({"action": "other"}, "complete"), ({"text": None}, "complete")],
)
async def test_unusable_preview_says_why(page, change, notice):
    entry = {
        "action": "palaia.x.publish.v2",
        "id": "123",
        "handle": "reader",
        "text": "Hello!",
        "nonce": "a" * 32,
        "expires": 4102444800,
    }
    await page.fill("#input", json.dumps(entry))
    assert await page.is_visible("#review")
    await page.fill("#input", json.dumps({**entry, **change}))
    assert notice in await page.text_content("#notice")
    assert not await page.is_visible("#review")

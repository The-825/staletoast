"""After the README builds, run with Python Playwright and Chromium."""
import json
from pathlib import Path
from shutil import which
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect

SITE = Path(__file__).resolve().parents[1] / "site"


def check(page, kind):
    source = f"data/{kind}.json"
    records = json.loads((SITE / source).read_text())[:15]
    removed = set()

    def serve(route):
        url = urlsplit(route.request.url)
        asset = url.path.lstrip("/")
        if url.hostname != "127.0.0.1" or ".." in url.path:
            route.abort()
        elif asset == source:
            route.fulfill(json=[r for r in records if r["id"] not in removed])
        elif asset == "detail.html":
            route.fulfill(content_type="text/html", body="<title>Profile</title>")
        elif asset == "analytics.js" or not (SITE / asset).is_file():
            route.abort()
        else:
            route.fulfill(path=SITE / asset)

    page.route("**/*", serve)
    page.goto(f"http://127.0.0.1/{kind}.html")
    cards = page.locator("#cards article")
    expect(cards).to_have_count(12)
    order = page.locator("#sort")
    ids = lambda: cards.evaluate_all("rows => rows.map(row => row.dataset.record)")
    initial = ids()
    order.select_option("alpha")
    sorted_ids = ids()
    index = next(i for i, key in enumerate(initial) if key in sorted_ids and sorted_ids[i] != key)
    order.select_option("rank")
    cards.nth(index).locator("summary").focus()
    key = page.keyboard.press
    key("Enter")
    order.focus()
    key("ArrowDown")
    expect(order).to_be_focused()
    assert ids() == sorted_ids
    page.locator("#view-toggle").click()
    page.locator("#view-toggle").click()
    expect(page.locator("article:has(details[open])")).to_have_attribute("data-record", initial[index])
    cards.first.locator("summary").focus()
    page.evaluate("""() => {
      const search = document.querySelector('#search');
      search.value = 'fictional-no-results-xyz';
      search.dispatchEvent(new Event('input'));
    }""")
    expect(page.locator("#results")).to_be_focused()
    expect(page.locator("#count")).to_contain_text("0 of 15")
    page.locator("#empty-reset").click()
    expect(page.locator("details[open]")).to_have_count(0)
    page.locator("#next").click()
    expect(page.locator("#results")).to_be_focused()
    expect(cards).to_have_count(3)
    page.locator("#prev").click()
    order.select_option("alpha")
    page.locator("#search").fill("a")
    assert "q=" not in page.url
    page.locator("#view-toggle").click()
    link = page.locator('tbody a[href^="detail.html"]').first
    record = link.locator("xpath=ancestor::tr").get_attribute("data-record")
    for missing in [False, True]:
        link.focus()
        key("Enter")
        page.wait_for_url("**/detail.html?*")
        if missing:
            removed.add(record)
        page.go_back()
        expect(page.locator("#search")).to_have_value("a")
        expect(order).to_have_value("alpha")
        expect(page.locator("#results") if missing else link).to_be_focused()
        if not missing:
            expect(page.locator("tr:has(:focus)")).to_have_attribute("data-record", record)


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=which("chromium"))
        for width in (375, 1280):
            for kind in ("research", "repositories"):
                page = browser.new_page(viewport={"width": width, "height": 760}, reduced_motion="reduce")
                page.set_default_timeout(4000)
                check(page, kind)
                page.close()
                print(kind, width, "passed", flush=True)
        browser.close()

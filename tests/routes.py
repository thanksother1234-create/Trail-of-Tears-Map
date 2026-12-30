"""Run with Python Playwright against npm run preview -- --host 127.0.0.1 --port 5463.
Optional CHROMIUM selects a system browser. EVIDENCE requests local screenshots.
"""
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

URL = "http://127.0.0.1:5463/"
OUTPUT = os.getenv("EVIDENCE")


def check(browser, width, height, touch, reduce):
    page = browser.new_page(
        viewport={"width": width, "height": height}, has_touch=touch,
        reduced_motion="reduce" if reduce else "no-preference",
    )
    page.set_default_timeout(5000)
    writes = []

    def local_only(route):
        request = route.request
        if request.method != "GET":
            writes.append(request.method)
        if request.method == "GET" and (
            request.url == URL or request.url.startswith(URL + "assets/")
        ):
            route.continue_()
        else:
            route.abort()

    page.route("**/*", local_only)
    page.goto(URL)
    group = page.get_by_role("group", name="Filter routes by nation")
    link = group.get_by_role("link", name="View route details")
    heading = page.locator("#route-details")
    buttons = group.get_by_role("button")
    expect(buttons).to_have_count(6)
    expect(link).to_have_count(0)
    expect(page.get_by_role("link", name="Back to portfolio")).to_have_attribute(
        "href", "https://rileygr.dev/"
    )
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    if reduce:
        assert page.evaluate("getComputedStyle(document.documentElement).scrollBehavior") == "auto"

    menu = page.get_by_role("button", name="Menu", exact=True)
    if width < 1280:
        menu.press("Enter")
        sheet = page.get_by_role("dialog")
        expect(sheet).to_be_visible()
        expect(sheet.get_by_role("link", name="The Route", exact=True)).to_be_visible()
        assert sheet.evaluate("d=>d.scrollWidth<=d.clientWidth+1")
        page.keyboard.press("Escape")
        expect(menu).to_be_focused()
    else:
        expect(menu).to_be_hidden()

    def select(name):
        group.evaluate('e=>e.scrollIntoView({block:"center",behavior:"instant"})')
        # Wait for the preceding fragment scroll to settle before measuring
        # movement caused by this selection.
        page.evaluate("""async () => {
          let stable = 0, previous = window.scrollY;
          for (let ticks = 0; ticks < 120 && stable < 5; ticks++) {
            await new Promise(requestAnimationFrame);
            stable = previous === window.scrollY ? stable + 1 : 0;
            previous = window.scrollY;
          }
        }""")
        target = group.get_by_role("button", name=name, exact=True)
        before = page.evaluate("scrollY")
        if touch:
            target.tap()
        else:
            target.press("Space")
            expect(target).to_be_focused()
        expect(group.get_by_role("button", pressed=True)).to_have_count(1)
        expect(target).to_have_attribute("aria-pressed", "true")
        assert abs(page.evaluate("scrollY") - before) < 2, (name, before, page.evaluate("scrollY"))
        assert group.evaluate("e=>e.scrollWidth<=e.clientWidth+1")
        assert target.evaluate("""e=>getComputedStyle(e).borderColor!==
            getComputedStyle(e.parentElement.querySelector('[aria-pressed="false"]')).borderColor""")
        if OUTPUT:
            Path(OUTPUT, f"{width}-{touch}-{name}.txt").write_text(group.aria_snapshot())

    expect(group.get_by_role("button", pressed=True)).to_have_text("All Routes")
    for nation, title in [("Seminole", "Fort King, Florida"), ("Cherokee", "Fort Payne, Alabama")]:
        select(nation)
        expect(heading).to_have_text(title)
        if OUTPUT and nation == "Seminole":
            page.wait_for_timeout(450)
            page.screenshot(path=str(Path(OUTPUT, f"controls-{width}-{touch}.png")))
        if touch:
            link.tap()
        else:
            for _ in range(6):
                page.keyboard.press("Tab")
                if link.evaluate("el=>el===document.activeElement"):
                    break
            expect(link).to_be_focused()
            page.keyboard.press("Enter")
        expect(heading).to_be_focused()
        expect(heading).to_be_in_viewport(ratio=1)
        expect(page.get_by_text("What happened here", exact=True)).to_be_visible()
        if not reduce:
            page.wait_for_function("document.querySelector('#route-details').getBoundingClientRect().top < innerHeight / 3")
        if OUTPUT and nation == "Seminole":
            page.screenshot(path=str(Path(OUTPUT, f"details-{width}-{touch}.png")))

    select("All Routes")
    expect(link).to_have_count(0)
    event = page.get_by_role("button", name="Choctaw removal begins")
    event.press("Enter")
    expect(heading).to_have_text("Dancing Rabbit Creek, Mississippi")
    expect(event).to_be_focused()
    expect(group.get_by_role("button", pressed=True)).to_have_text("All Routes")
    assert not writes
    print("PASS", width, height, "touch" if touch else "keyboard", "reduce" if reduce else "normal", flush=True)
    page.close()


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    for size in [(400, 768, True, True), (1440, 900, False, False),
                 (320, 568, False, True), (390, 900, True, False),
                 (400, 768, False, False), (1440, 900, True, True)]:
        check(browser, *size)
    browser.close()

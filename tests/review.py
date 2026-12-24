"""Test offline interactions and video controls with Playwright in the selected browsers."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

URL = (Path(__file__).resolve().parents[1] / "index.html").as_uri()


def check(browser):
    page = browser.new_page(reduced_motion="reduce")
    page.set_default_timeout(6000)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda req: errors.append(req.url) if req.url.startswith("http") else None)
    page.context.set_offline(True)
    page.goto(URL)
    assert page.evaluate("Array.from(document.images).every(i => i.naturalWidth > 0)")
    assert page.evaluate("async () => (await Promise.all([...document.fonts].map(f => f.load()))).length === 5")
    links = page.locator("footer a").evaluate_all("links => links.map(a => a.href)")
    assert len(links) == len(set(links)) == 13
    copy = page.locator("[data-i18n]")
    english = copy.all_text_contents()
    for lang in ("en", "hi", "en"):
        page.select_option("#language", lang)
        assert page.locator("html").get_attribute("lang") == lang
        if lang == "hi":
            assert all(a != b and b.strip() for a, b in zip(english, copy.all_text_contents()))
        else:
            assert copy.all_text_contents() == english
        for width in (320, 375, 768, 769, 1024, 1440):
            page.set_viewport_size({"width": width, "height": 800})
            assert page.evaluate("document.body.scrollWidth <= innerWidth"), (lang, width)

    for summary in page.locator("summary").all():
        summary.press("Enter")
        assert summary.evaluate("s => s.parentElement.open")
        summary.press("Space")
        assert not summary.evaluate("s => s.parentElement.open")

    page.select_option("#language", "hi")
    page.click("#cookies")
    page.check("#remember")
    page.keyboard.press("Escape")
    page.click("#cookies")
    assert not page.is_checked("#remember")
    page.check("#remember")
    page.click("dialog .btn-red-sm")
    page.reload()
    assert page.input_value("#language") == "hi"
    page.click("#cookies")
    page.uncheck("#remember")
    page.click("dialog .btn-red-sm")
    page.reload()
    assert page.input_value("#language") == "en"

    email = page.locator("input[type=email]")
    email.fill("invalid")
    assert not email.evaluate("e => e.checkValidity()")
    email.fill("test@example.com")
    assert email.evaluate("e => e.checkValidity() && !new FormData(e.form).has(e.name)")
    assert page.locator(".hero-buttons").get_attribute("action") == "https://www.netflix.com/signup"
    assert page.evaluate("Array.from(document.querySelectorAll('video')).every(v => v.paused)")
    page.emulate_media(reduced_motion="no-preference", contrast="more")
    assert page.locator(".btn-red").evaluate("e => getComputedStyle(e).backgroundColor") == "rgb(176, 0, 0)"
    assert page.locator("video").count() == 2
    for video in page.locator("video").all():
        video.scroll_into_view_if_needed()
        page.wait_for_function("v => v.currentTime > 0 && !v.paused", arg=video.element_handle())
        control = video.locator("..").locator(".playback")
        control.press("Space")
        assert video.evaluate("v => v.paused")
        assert control.evaluate("e => getComputedStyle(e).opacity === '1'")
        control.press("Enter")
        page.wait_for_function("v => !v.paused", arg=video.element_handle())
    assert not errors, errors


if __name__ == "__main__":
    with sync_playwright() as pw:
        for name in sys.argv[1:] or ["chromium", "firefox"]:
            browser = (pw.chromium.launch(channel=name) if name in ("chrome", "msedge")
                       else getattr(pw, name).launch())
            try:
                check(browser)
                print(name, "passed")
            finally:
                browser.close()

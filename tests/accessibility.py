"""Check English and Hindi layouts with axe-core, contrast and reflow tests."""
import os
import re
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
axe = Path(os.environ.get("AXE", root / "node_modules/axe-core/axe.min.js"))
violations = set()
manual = set()


def contrast_checks(page):
    # Composite the photo as pure white to bound the lightest possible background.
    def color(selector, prop="backgroundColor", pseudo=None):
        value = page.locator(selector).first.evaluate(
            "(e, [key, pseudo]) => getComputedStyle(e, pseudo)[key]", [prop, pseudo])
        return [float(n) for n in re.findall(r"[0-9.]+", value)]

    def blend(fg, bg):
        alpha = fg[3] if len(fg) == 4 else 1
        return [a * alpha + b * (1 - alpha) for a, b in zip(fg[:3], bg)]

    def luminance(rgb):
        channels = [v / 255 for v in rgb[:3]]
        linear = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in channels]
        return sum(a * b for a, b in zip(linear, (0.2126, 0.7152, 0.0722)))

    def check(fg, bg, minimum=4.5):
        ratio = (luminance(fg) + 0.05) / (luminance(bg) + 0.05)
        assert ratio >= minimum, (fg, bg, ratio)

    overlay = color(".box")[:3] + [float(page.locator(".box").evaluate("e => getComputedStyle(e).opacity"))]
    hero = blend(overlay, [255] * 3)
    for selector in ("h1", ".hero > span", "#language", ".btn-red", ".btn-red-sm", ".main input"):
        check(color(selector, "color"), blend(color(selector), hero))
    check(color(".main input", "color", "::placeholder"), blend(color(".main input"), hero))
    check(color(".main input", "borderTopColor"), hero, 3)
    check(color(".faqbox p", "color"), color(".faqbox"))
    for selector in ("dialog p", "dialog label", "dialog h2"):
        check(color(selector, "color"), color("dialog"))


def check_reflow(page, lang):
    page.set_viewport_size({"width": 320, "height": 300})
    for mode in ("spacing", "double"):
        page.reload()
        page.select_option("#language", lang)
        page.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
        page.evaluate("document.fonts.ready")
        if mode == "spacing":
            page.add_style_tag(content="""
                * {line-height:1.5!important; letter-spacing:.12em!important; word-spacing:.16em!important}
                p {margin-bottom:2em!important}
            """)
        else:
            # Freeze computed sizes before scaling so nested elements scale just once.
            page.evaluate("""() => {
                const nodes = [...document.querySelectorAll('body *')];
                const sizes = nodes.map(e => parseFloat(getComputedStyle(e).fontSize));
                nodes.forEach((e, i) => e.style.fontSize = sizes[i] * 2 + 'px');
            }""")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (lang, mode)
        page.locator("#cookies").press("Enter")
        dialog = page.locator("dialog")
        assert dialog.evaluate("""e => {
            const rect = e.getBoundingClientRect();
            return rect.top >= 0 && rect.bottom <= innerHeight && e.scrollWidth <= e.clientWidth;
        }"""), (lang, mode)
        for selector in ("#remember", "[value=cancel]", ".btn-red-sm"):
            control = dialog.locator(selector)
            assert control.evaluate("e => e === document.activeElement")
            assert control.evaluate("""e => {
                const box = e.getBoundingClientRect(), modal = e.closest('dialog').getBoundingClientRect();
                return box.top >= modal.top && box.bottom <= modal.bottom;
            }"""), (lang, mode, selector)
            if selector != ".btn-red-sm":
                page.keyboard.press("Tab")
        page.keyboard.press("Escape")
        assert page.locator("#cookies").evaluate("e => document.activeElement === e")


with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.environ.get("CHANNEL", "chrome"))
    page = browser.new_page(reduced_motion="reduce")
    page.context.set_offline(True)
    page.goto((root / "index.html").as_uri())
    page.add_script_tag(path=str(axe))
    for lang in ("en", "hi"):
        page.select_option("#language", lang)
        for width in (320, 1440):
            page.set_viewport_size({"width": width, "height": 800})
            for state in ("closed", "expanded", "dialog"):
                page.evaluate("open => document.querySelectorAll('details').forEach(d => d.open = open)",
                              state == "expanded")
                if state == "dialog":
                    page.locator("#cookies").press("Enter")
                    assert page.locator("dialog").evaluate("d => d.contains(document.activeElement)")
                page.mouse.move(0, 0)
                page.evaluate("document.fonts.ready")
                if state == "expanded":
                    contrast_checks(page)
                result = page.evaluate("""async () => {
                    const {violations, incomplete} = await axe.run();
                    const list = rules => rules.flatMap(r => r.nodes.map(n => [r.id, ...n.target]));
                    return [list(violations), list(incomplete)];
                }""")
                violations.update(map(tuple, result[0]))
                manual.update(map(tuple, result[1]))
                if state == "dialog":
                    page.keyboard.press("Escape")
                    assert page.locator("#cookies").evaluate("e => document.activeElement === e")
    for lang in ("en", "hi"):
        check_reflow(page, lang)
    browser.close()
print("Manual review:", sorted(manual))
print("Violations:", sorted(violations))
assert not violations

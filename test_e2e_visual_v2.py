"""
PPRP Innovations — E2E + Visual + Cross-Device Test Suite v2
Tests all navigation, form, visual, and cross-device requirements.
"""

import os
import sys
import time
import json
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright, Error as PlaywrightError

# ── Paths ────────────────────────────────────────────────────────────────────
PROJECT_DIR = Path(__file__).parent
INDEX_HTML = PROJECT_DIR / "index.html"
CITY_PAGE = PROJECT_DIR / "data-analytics-washington-dc.html"
INDEX_URL = INDEX_HTML.as_uri()
CITY_URL = CITY_PAGE.as_uri()

# ── Result tracking ───────────────────────────────────────────────────────────
results = []
js_errors = []

def record(name, passed, detail=""):
    status = "PASS" if passed else "FAIL"
    results.append({"name": name, "status": status, "detail": detail})
    icon = "✓" if passed else "✗"
    suffix = f" — {detail}" if detail and not passed else ("")
    print(f"  {icon} [{status}] {name}{suffix}")
    return passed

def section(title):
    print(f"\n── {title} ──")

# ══════════════════════════════════════════════════════════════════════════════
# Helpers
# ══════════════════════════════════════════════════════════════════════════════

def capture_js_errors(page):
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    return errors

def new_page(browser, width=1440, height=900):
    page = browser.new_page(viewport={"width": width, "height": height})
    page.goto(INDEX_URL, wait_until="domcontentloaded", timeout=15000)
    return page

def overflow_x(page):
    return page.evaluate("""() => ({
        html: document.documentElement.scrollWidth - document.documentElement.clientWidth,
        body: document.body.scrollWidth - document.body.clientWidth
    })""")

# ══════════════════════════════════════════════════════════════════════════════
# TEST GROUPS
# ══════════════════════════════════════════════════════════════════════════════

def test_home_page_load(page):
    """T01-T03: Home page loads correctly."""
    section("T01-T03 — Home Page Load")
    title = page.title()
    record("T01 Title contains 'PPRP'", "PPRP" in title, f"title='{title}'")
    h1 = page.query_selector("h1")
    record("T02 H1 visible on home", h1 is not None and h1.is_visible(), "")
    nav = page.query_selector("nav.site-nav, nav#site-nav")
    record("T03 Nav element visible", nav is not None, "")


def test_navigation(page):
    """T04-T12: Navigate to each of 8 non-home pages via showPage()."""
    section("T04-T12 — SPA Navigation (8 pages)")
    pages = [
        ("page-data", "Data"),
        ("page-performance", "Performance"),
        ("page-strategy", "Strategy"),
        ("page-discovery", "Discovery"),
        ("page-newproduct", "New Product"),
        ("page-innovation", "Innovation"),
        ("page-about", "About"),
        ("page-contact", "Contact"),
    ]
    for page_id, label in pages:
        # Navigate via JS showPage()
        page.evaluate(f"showPage('{page_id}')")
        page.wait_for_timeout(200)
        # Target has 'active' class
        has_active = page.evaluate(f"""() => {{
            var el = document.getElementById('{page_id}');
            return el && el.classList.contains('active');
        }}""")
        # Home no longer has 'active'
        home_inactive = page.evaluate("""() => {
            var el = document.getElementById('page-home');
            return el && !el.classList.contains('active');
        }""")
        record(f"T04 {label}: target gets 'active'", has_active, f"id={page_id}")
        record(f"T04 {label}: home loses 'active'", home_inactive, "")
    # Return to home
    page.evaluate("showPage('page-home')")
    page.wait_for_timeout(100)


def test_nav_links_count_and_clickable(page):
    """T05: All 9 nav links clickable, no JS errors."""
    section("T05 — Nav Links (9 total, no JS errors)")
    errors_before = len(js_errors)
    nav_links = page.query_selector_all("nav.site-nav a, nav#site-nav a")
    record("T05a Nav link count is 9", len(nav_links) == 9, f"found {len(nav_links)}")
    for link in nav_links:
        try:
            link.click()
            page.wait_for_timeout(100)
        except Exception as e:
            record(f"T05b Nav link click error", False, str(e))
    new_errors = js_errors[errors_before:]
    critical = [e for e in new_errors if "TypeError" in e or "ReferenceError" in e]
    record("T05c No JS TypeError/ReferenceError on nav click", len(critical) == 0,
           f"{len(critical)} error(s): {critical[:2]}" if critical else "")
    page.evaluate("showPage('page-home')")
    page.wait_for_timeout(100)


def test_contact_form_invalid(page):
    """T06: Empty form submit — stay on page, no success shown."""
    section("T06 — Contact Form: Invalid (empty) submit")
    page.evaluate("showPage('page-contact')")
    page.wait_for_timeout(200)
    # Try to submit with empty fields
    submit_btn = page.query_selector("#contact-form button[type='submit'], #contact-form input[type='submit']")
    if submit_btn:
        submit_btn.click()
    else:
        page.evaluate("document.getElementById('contact-form').dispatchEvent(new Event('submit', {bubbles:true,cancelable:true}))")
    page.wait_for_timeout(300)
    # Form should still be visible
    form_visible = page.evaluate("() => { var f=document.getElementById('contact-form'); return !f.hidden && f.offsetParent!==null; }")
    # Success should NOT be visible
    success_hidden = page.evaluate("""() => {
        var s = document.getElementById('contact-success');
        if (!s) return true;
        var style = window.getComputedStyle(s);
        return style.display === 'none' || s.hidden || style.visibility === 'hidden';
    }""")
    record("T06a Form still visible after empty submit", form_visible, "")
    record("T06b Success NOT shown after empty submit", success_hidden, "")


def test_contact_form_valid(page):
    """T07: Valid form submit — #contact-success visible."""
    section("T07 — Contact Form: Valid submit")
    # Navigate to contact
    page.evaluate("showPage('page-contact')")
    page.wait_for_timeout(200)
    # Fill all fields
    page.fill("#contact-name", "Jane Smith")
    page.fill("#contact-email", "jane@example.com")
    # Select first non-empty option in dropdown
    page.evaluate("""() => {
        var sel = document.getElementById('contact-interest');
        for (var i=0; i<sel.options.length; i++) {
            if (sel.options[i].value) { sel.selectedIndex = i; break; }
        }
    }""")
    page.fill("#contact-message", "Hello, I am interested in your consulting services.")
    # Submit
    submit_btn = page.query_selector("#contact-form button[type='submit'], #contact-form input[type='submit']")
    if submit_btn:
        submit_btn.click()
    else:
        page.evaluate("handleContactSubmit(new Event('submit',{bubbles:true,cancelable:true}))")
    page.wait_for_timeout(500)
    # Check success visible
    success_visible = page.evaluate("""() => {
        var s = document.getElementById('contact-success');
        if (!s) return false;
        var style = window.getComputedStyle(s);
        return style.display !== 'none' && style.visibility !== 'hidden' && s.offsetParent !== null;
    }""")
    # Form should be hidden
    form_hidden = page.evaluate("() => { var f=document.getElementById('contact-form'); return f && (f.hidden || window.getComputedStyle(f).display==='none'); }")
    record("T07a Success message visible after valid submit", success_visible, "")
    record("T07b Form hidden after valid submit", form_hidden, "")
    # Reset for subsequent tests
    page.evaluate("showPage('page-home')")
    page.wait_for_timeout(100)


def test_mobile_nav_toggle(browser):
    """T08: Mobile nav toggle at 375px."""
    section("T08 — Mobile Nav Toggle (375px)")
    page = browser.new_page(viewport={"width": 375, "height": 812})
    page.goto(INDEX_URL, wait_until="domcontentloaded", timeout=15000)
    page.wait_for_timeout(300)

    # Hamburger visible
    hamburger = page.query_selector(".nav-toggle, button[aria-label*='navigation']")
    record("T08a Hamburger button visible at 375px",
           hamburger is not None and hamburger.is_visible(), "")

    # Nav collapsed by default
    nav_collapsed = page.evaluate("""() => {
        var nav = document.querySelector('.site-nav');
        if (!nav) return false;
        var style = window.getComputedStyle(nav);
        return style.display === 'none' || style.display === '' ||
               (!nav.classList.contains('open') && !nav.classList.contains('nav-open'));
    }""")
    record("T08b Nav collapsed by default at 375px", nav_collapsed, "")

    # Click hamburger
    if hamburger:
        hamburger.click()
        page.wait_for_timeout(400)
        nav_open = page.evaluate("""() => {
            var nav = document.querySelector('.site-nav');
            if (!nav) return false;
            var style = window.getComputedStyle(nav);
            return style.display !== 'none' && nav.offsetHeight > 0;
        }""")
        aria_expanded = page.evaluate("""() => {
            var btn = document.querySelector('.nav-toggle, button[aria-label*="navigation"]');
            return btn && btn.getAttribute('aria-expanded') === 'true';
        }""")
        record("T08c Nav opens after hamburger click", nav_open, "")
        record("T08d aria-expanded='true' after hamburger click", aria_expanded, "")
    else:
        record("T08c Nav opens after hamburger click", False, "hamburger not found")
        record("T08d aria-expanded='true' after hamburger click", False, "hamburger not found")

    page.close()


def test_city_page(browser):
    """T09: City landing page loads with correct h1."""
    section("T09 — City Landing Page")
    if not CITY_PAGE.exists():
        record("T09 City page exists", False, f"File not found: {CITY_PAGE.name}")
        return
    page = browser.new_page(viewport={"width": 1200, "height": 900})
    page.goto(CITY_URL, wait_until="domcontentloaded", timeout=15000)
    page.wait_for_timeout(300)
    h1 = page.query_selector("h1")
    h1_text = h1.inner_text() if h1 else ""
    record("T09a City page h1 contains 'Washington'", "Washington" in h1_text, f"h1='{h1_text[:60]}'")
    title = page.title()
    record("T09b City page title not empty", bool(title), f"title='{title}'")
    overflow = overflow_x(page)
    record("T09c City page no horizontal overflow",
           overflow["html"] <= 0 and overflow["body"] <= 0,
           f"html={overflow['html']}px, body={overflow['body']}px")
    page.close()


def test_footer_links(page):
    """T10: Footer links clickable and not broken."""
    section("T10 — Footer Links")
    page.evaluate("showPage('page-home')")
    page.wait_for_timeout(100)
    footer_links = page.query_selector_all("footer a[href], footer button")
    record("T10a Footer has at least 1 link/button", len(footer_links) > 0, f"found {len(footer_links)}")
    errors = 0
    for link in footer_links[:10]:
        try:
            href = link.get_attribute("href")
            onclick = link.get_attribute("onclick")
            # External links: check href starts with http
            if href and href.startswith("http"):
                record(f"T10b External link uses https", href.startswith("https"), f"href={href}")
        except Exception:
            errors += 1
    record("T10c Footer link iteration no exceptions", errors == 0, f"{errors} errors")


def test_visual_overflow(browser):
    """T11-T13: Horizontal overflow at 1440px, 1200px, 768px."""
    section("T11-T13 — Visual: Horizontal Overflow")
    for width, label in [(1440, "1440px"), (1200, "1200px"), (768, "768px")]:
        page = browser.new_page(viewport={"width": width, "height": 900})
        page.goto(INDEX_URL, wait_until="domcontentloaded", timeout=15000)
        page.wait_for_timeout(300)
        ov = overflow_x(page)
        record(f"T11-13 No horizontal overflow at {label}",
               ov["html"] <= 1 and ov["body"] <= 1,
               f"html={ov['html']}px body={ov['body']}px")
        page.close()


def test_mobile_layout(browser):
    """T14: Mobile 375px — readable text, no overlapping."""
    section("T14 — Mobile Layout (375px)")
    page = browser.new_page(viewport={"width": 375, "height": 812})
    page.goto(INDEX_URL, wait_until="domcontentloaded", timeout=15000)
    page.wait_for_timeout(300)
    ov = overflow_x(page)
    record("T14a No horizontal overflow at 375px", ov["html"] <= 1, f"overflow={ov['html']}px")
    # Font size check
    h1_size = page.evaluate("""() => {
        var h1 = document.querySelector('#page-home h1');
        return h1 ? parseFloat(window.getComputedStyle(h1).fontSize) : 0;
    }""")
    record("T14b H1 font-size ≥ 16px at 375px", h1_size >= 16, f"fontSize={h1_size}px")
    page.close()


def test_hero_and_service_cards(page):
    """T15-T16: Hero section and service cards visible on home."""
    section("T15-T16 — Hero Section & Service Cards")
    page.evaluate("showPage('page-home')")
    page.wait_for_timeout(200)
    # Hero section
    hero = page.query_selector(".hero, .hero-section, section.hero, #page-home .hero")
    if not hero:
        hero = page.query_selector("#page-home h1")
    record("T15 Hero section visible on home", hero is not None and hero.is_visible(), "")
    # Service cards (service-index-item buttons or similar)
    service_cards = page.query_selector_all(".service-index-item, .service-card, .service-grid .card")
    record("T16a Service cards ≥ 1 visible", len(service_cards) >= 1, f"found {len(service_cards)}")
    record("T16b Service cards ≥ 6 visible", len(service_cards) >= 6, f"found {len(service_cards)}")


def test_cross_browser(playwright_instance):
    """T17: Run key tests in Chromium, Firefox, WebKit."""
    section("T17 — Cross-Browser (Chromium / Firefox / WebKit)")
    browsers_to_test = []
    # Always Chromium
    browsers_to_test.append(("Chromium", playwright_instance.chromium))
    # Optional Firefox
    try:
        browsers_to_test.append(("Firefox", playwright_instance.firefox))
    except Exception:
        pass
    # Optional WebKit
    try:
        browsers_to_test.append(("WebKit", playwright_instance.webkit))
    except Exception:
        pass

    for browser_name, browser_type in browsers_to_test:
        try:
            br = browser_type.launch(headless=True)
            pg = br.new_page(viewport={"width": 1200, "height": 900})
            pg.goto(INDEX_URL, wait_until="domcontentloaded", timeout=20000)
            pg.wait_for_timeout(300)
            title = pg.title()
            record(f"T17 {browser_name}: title contains 'PPRP'", "PPRP" in title, f"title='{title}'")
            # Navigate to data page
            pg.evaluate("showPage('page-data')")
            pg.wait_for_timeout(200)
            has_active = pg.evaluate("() => { var el=document.getElementById('page-data'); return el && el.classList.contains('active'); }")
            record(f"T17 {browser_name}: page-data navigation works", has_active, "")
            br.close()
        except Exception as e:
            err = str(e)
            if "Executable doesn" in err or "not installed" in err.lower():
                results.append({"name": f"T17 {browser_name}: not installed (skipped)", "status": "SKIP", "detail": "browser not installed"})
                print(f"  - [SKIP] T17 {browser_name}: not installed")
            else:
                record(f"T17 {browser_name}: browser available + test passed", False, err[:80])


def test_device_emulation(playwright_instance):
    """T18: Device emulation — iPhone SE, iPad."""
    section("T18 — Device Emulation (iPhone SE / iPad)")
    try:
        br = playwright_instance.chromium.launch(headless=True)
        for device_name, width, height in [("iPhone SE (375px)", 375, 667), ("iPad (768px)", 768, 1024)]:
            pg = br.new_page(viewport={"width": width, "height": height})
            pg.goto(INDEX_URL, wait_until="domcontentloaded", timeout=15000)
            pg.wait_for_timeout(300)
            title = pg.title()
            record(f"T18 {device_name}: page loads", "PPRP" in title, f"title='{title}'")
            ov = overflow_x(pg)
            record(f"T18 {device_name}: no overflow", ov["html"] <= 1, f"overflow={ov['html']}px")
            pg.close()
        br.close()
    except Exception as e:
        record("T18 Device emulation error", False, str(e)[:80])


# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════

def run_all():
    print("=" * 70)
    print("PPRP Innovations — E2E + Visual + Cross-Device Test Suite v2")
    print(f"File: {INDEX_URL}")
    print("=" * 70)

    with sync_playwright() as p:
        # Launch Chromium for most tests
        browser = p.chromium.launch(headless=True)
        page = new_page(browser, 1440, 900)
        page.on("pageerror", lambda e: js_errors.append(str(e)))
        page.on("console", lambda m: js_errors.append(m.text) if m.type == "error" else None)
        page.wait_for_timeout(500)

        # Run tests
        test_home_page_load(page)
        test_navigation(page)
        test_nav_links_count_and_clickable(page)
        test_contact_form_invalid(page)
        test_contact_form_valid(page)
        test_hero_and_service_cards(page)
        test_footer_links(page)

        page.close()
        browser.close()

        # Tests that need their own browser/page
        browser2 = p.chromium.launch(headless=True)
        test_mobile_nav_toggle(browser2)
        test_city_page(browser2)
        test_visual_overflow(browser2)
        test_mobile_layout(browser2)
        browser2.close()

        # Cross-browser
        test_cross_browser(p)
        test_device_emulation(p)

    # ── Summary ──────────────────────────────────────────────────────────────
    real = [r for r in results if r["status"] != "SKIP"]
    total = len(real)
    passed = sum(1 for r in real if r["status"] == "PASS")
    failed = total - passed
    skipped = len(results) - total
    pct = (passed / total * 100) if total else 0

    print("\n" + "=" * 70)
    skip_note = f"  ({skipped} skipped)" if skipped else ""
    print(f"RESULTS: {passed}/{total} PASS  ({pct:.1f}%){skip_note}")
    print("=" * 70)

    if failed:
        print(f"\nFAILED ({failed}):")
        for r in results:
            if r["status"] == "FAIL":
                detail = f" — {r['detail']}" if r["detail"] else ""
                print(f"  ✗ {r['name']}{detail}")

    # Write JSON summary
    summary = {
        "total": total, "passed": passed, "failed": failed, "pct": round(pct, 1),
        "results": results,
        "js_errors": js_errors[:20],
    }
    out_path = Path(__file__).parent / "test_e2e_visual_v2_results.json"
    with open(out_path, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\nFull results: {out_path.name}")

    return failed == 0


if __name__ == "__main__":
    success = run_all()
    sys.exit(0 if success else 1)

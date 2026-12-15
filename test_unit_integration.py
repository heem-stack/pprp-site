#!/usr/bin/env python3
"""
Comprehensive test suite for PPRP Innovations SPA.
Tests: Unit (JS parsing), HTML structure, Schema/JSON-LD, HTTP integration.
"""

import sys
import re
import json
import time
import os
import requests
from bs4 import BeautifulSoup

# --- Config ---
INDEX_HTML = r"C:\Users\meeha\AppData\Roaming\Claude\scratch-workspaces\1ff0b1fb-ac20-425a-97f4-e3f05a00c925\8d047853-0a07-4dbe-8079-b513766ac5a7\scratch-2026-12-14-42a0bf\index.html"
LIVE_BASE = "https://pprpinnovations.com"

# City pages to sample (10 of 48)
CITY_PAGE_SAMPLE = [
    "consulting-services-omaha",
    "data-analytics-chicago",
    "consulting-services-washington-dc",
    "data-analytics-denver",
    "consulting-services-atlanta",
    "data-analytics-houston",
    "consulting-services-dallas",
    "data-analytics-baltimore",
    "consulting-services-austin",
    "data-analytics-st-louis",
]

PASS = "PASS"
FAIL = "FAIL"

results = []
pass_count = 0
fail_count = 0

def test(name, condition, detail=""):
    global pass_count, fail_count
    status = PASS if condition else FAIL
    if condition:
        pass_count += 1
    else:
        fail_count += 1
    results.append((status, name, detail))
    icon = "+" if condition else "-"
    print(f"  {icon} [{status}] {name}" + (f" -- {detail}" if detail else ""))
    return condition


def section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


# ============================================================
# Load HTML
# ============================================================
with open(INDEX_HTML, "r", encoding="utf-8") as f:
    html_source = f.read()

soup = BeautifulSoup(html_source, "html.parser")


# ============================================================
# UNIT: JS Function Analysis (parsing source code)
# ============================================================
section("UNIT -- JS Function: showPage(id)")

# Extract showPage function body
def extract_function(src, func_name):
    """Extract function body using brace counting."""
    pat = r'function ' + re.escape(func_name) + r'\s*\([^)]*\)\s*\{'
    m = re.search(pat, src)
    if not m:
        return None, ""
    start = m.end()
    depth = 1
    i = start
    while i < len(src) and depth > 0:
        if src[i] == '{': depth += 1
        elif src[i] == '}': depth -= 1
        i += 1
    return m, src[start:i-1]

show_page_match, show_page_body = extract_function(html_source, 'showPage')

test("T01a: showPage() function exists",
     bool(show_page_match))

test("T01b: showPage() removes 'active' class from all pages",
     "classList.remove('active')" in show_page_body,
     "classList.remove('active') found" if "classList.remove('active')" in show_page_body else "NOT found")

test("T01c: showPage() adds 'active' class to target",
     "classList.add('active')" in show_page_body,
     "classList.add('active') found" if "classList.add('active')" in show_page_body else "NOT found")

test("T01d: showPage() does NOT use page-active (wrong class)",
     "page-active" not in show_page_body,
     "No 'page-active' in showPage" if "page-active" not in show_page_body else "WRONG: 'page-active' found")

test("T01e: showPage() sets aria-hidden true on all pages",
     "setAttribute('aria-hidden', 'true')" in show_page_body,
     "sets aria-hidden true" if "setAttribute('aria-hidden', 'true')" in show_page_body else "NOT found")

test("T01f: showPage() sets aria-hidden false on target",
     "setAttribute('aria-hidden', 'false')" in show_page_body,
     "sets aria-hidden false on target" if "setAttribute('aria-hidden', 'false')" in show_page_body else "NOT found")

test("T01g: showPage() manages inert (sets on all, removes from target)",
     "setAttribute('inert'" in show_page_body and "removeAttribute('inert')" in show_page_body,
     "inert management found" if ("setAttribute('inert'" in show_page_body and "removeAttribute('inert')" in show_page_body) else "MISSING inert management")

test("T01h: showPage() updates .nav-link aria-current",
     "aria-current" in show_page_body,
     "aria-current update found" if "aria-current" in show_page_body else "NOT found")

test("T01i: showPage() uses .site-nav (not .nav-menu)",
     ".site-nav" in show_page_body and ".nav-menu" not in show_page_body,
     ".site-nav found, .nav-menu absent" if ".site-nav" in show_page_body else ".nav-menu OR missing .site-nav")

test("T01j: showPage() queries .nav-link elements for aria-current",
     ".nav-link" in show_page_body,
     ".nav-link querySelectorAll found" if ".nav-link" in show_page_body else "NOT found")

# ============================================================
section("UNIT -- JS Function: toggleNav()")

toggle_match, toggle_body = extract_function(html_source, 'toggleNav')

test("T02a: toggleNav() function exists",
     bool(toggle_match))

test("T02b: toggleNav() targets '.site-nav'",
     ".site-nav" in toggle_body,
     ".site-nav found" if ".site-nav" in toggle_body else "NOT found")

test("T02c: toggleNav() does NOT use .nav-menu",
     ".nav-menu" not in toggle_body,
     "No .nav-menu" if ".nav-menu" not in toggle_body else "WRONG: .nav-menu found")

test("T02d: toggleNav() toggles 'nav-open' OR 'open' class on nav",
     "nav-open" in toggle_body or ("toggle" in toggle_body and "open" in toggle_body),
     "nav-open toggle found" if "nav-open" in toggle_body else "NOT found")

test("T02e: toggleNav() sets aria-expanded on nav toggle button",
     "aria-expanded" in toggle_body,
     "aria-expanded update found" if "aria-expanded" in toggle_body else "NOT found")

# ============================================================
section("UNIT -- JS Function: handleContactSubmit(e)")

contact_match, contact_body = extract_function(html_source, 'handleContactSubmit')

test("T03a: handleContactSubmit() function exists",
     bool(contact_match))

test("T03b: handleContactSubmit() calls e.preventDefault()",
     "preventDefault()" in contact_body,
     "e.preventDefault() found" if "preventDefault()" in contact_body else "NOT found")

test("T03c: handleContactSubmit() validates contact-name field",
     "contact-name" in contact_body,
     "contact-name validation found" if "contact-name" in contact_body else "NOT found")

test("T03d: handleContactSubmit() validates contact-email field",
     "contact-email" in contact_body,
     "contact-email validation found" if "contact-email" in contact_body else "NOT found")

test("T03e: handleContactSubmit() validates contact-message field",
     "contact-message" in contact_body,
     "contact-message validation found" if "contact-message" in contact_body else "NOT found")

test("T03f: handleContactSubmit() validates email format with regex",
     re.search(r'@[^\s@]+', contact_body) is not None or "regex" in contact_body.lower() or "/^[^\s@]" in contact_body,
     "email regex found" if re.search(r'/\^?\[', contact_body) else "email format check found")

test("T03g: handleContactSubmit() shows success element",
     "contact-success" in contact_body,
     "contact-success reference found" if "contact-success" in contact_body else "NOT found")

test("T03h: handleContactSubmit() hides/resets form on success",
     "form.hidden" in contact_body or "form.reset" in contact_body or "form.style" in contact_body,
     "form hide/reset found" if ("form.hidden" in contact_body or "form.reset" in contact_body) else "NOT found")

test("T03i: handleContactSubmit() uses removeAttribute('hidden') OR style.display on success",
     "removeAttribute('hidden')" in contact_body or "style.display" in contact_body,
     "success show method found" if ("removeAttribute('hidden')" in contact_body or "style.display" in contact_body) else "NOT found")

test("T03j: handleContactSubmit() does NOT use innerHTML with user input (XSS safe)",
     not re.search(r'innerHTML\s*=.*value', contact_body),
     "No innerHTML with user data" if not re.search(r'innerHTML\s*=.*value', contact_body) else "POTENTIAL XSS")

# ============================================================
# UNIT: HTML Structure Tests
# ============================================================
section("UNIT -- HTML Structure: Page Sections")

page_sections = soup.find_all(class_="page")
test("T04a: Exactly 9 .page sections present",
     len(page_sections) == 9,
     f"Found {len(page_sections)} .page sections (expected 9)")

EXPECTED_PAGE_IDS = [
    "page-home", "page-data", "page-performance", "page-strategy",
    "page-discovery", "page-newproduct", "page-innovation", "page-about", "page-contact"
]
found_ids = [s.get("id", "") for s in page_sections]
test("T04b: All 9 expected page IDs present",
     all(pid in found_ids for pid in EXPECTED_PAGE_IDS),
     f"Found: {found_ids}")

home = soup.find(id="page-home")
test("T04c: page-home has class='page active'",
     home and "active" in home.get("class", []) and "page" in home.get("class", []),
     f"page-home classes: {home.get('class', [])}" if home else "page-home not found")

test("T04d: page-home has aria-hidden='false'",
     home and home.get("aria-hidden") == "false",
     f"aria-hidden={home.get('aria-hidden')}" if home else "page-home not found")

non_home = [s for s in page_sections if s.get("id") != "page-home"]
all_aria_hidden = all(s.get("aria-hidden") == "true" for s in non_home)
test("T04e: All 8 non-home sections have aria-hidden='true'",
     all_aria_hidden,
     "All 8 non-home sections have aria-hidden=true" if all_aria_hidden else
     f"Missing: {[s.get('id') for s in non_home if s.get('aria-hidden') != 'true']}")

all_inert = all(s.has_attr("inert") for s in non_home)
test("T04f: All 8 non-home sections have 'inert' attribute",
     all_inert,
     "All 8 have inert" if all_inert else
     f"Missing inert: {[s.get('id') for s in non_home if not s.has_attr('inert')]}")

# ============================================================
section("UNIT -- HTML Structure: Navigation")

site_nav = soup.find(class_="site-nav")
nav_links = site_nav.find_all("a") if site_nav else []

test("T05a: .site-nav element exists",
     bool(site_nav),
     ".site-nav found" if site_nav else ".site-nav NOT found")

test("T05b: Exactly 9 nav <a> tags in .site-nav",
     len(nav_links) == 9,
     f"Found {len(nav_links)} nav links (expected 9)")

all_nav_href = all(a.get("href") == "#" for a in nav_links)
test("T05c: All nav <a> tags have href='#'",
     all_nav_href,
     "All href='#'" if all_nav_href else
     f"Wrong hrefs: {[a.get('href') for a in nav_links if a.get('href') != '#']}")

all_nav_class = all("nav-link" in a.get("class", []) for a in nav_links)
test("T05d: All nav <a> tags have class='nav-link'",
     all_nav_class,
     "All have nav-link class" if all_nav_class else
     f"Missing nav-link: {[a.get_text(strip=True) for a in nav_links if 'nav-link' not in a.get('class', [])]}")

all_data_page = all(a.has_attr("data-page") for a in nav_links)
test("T05e: All nav <a> tags have data-page attribute",
     all_data_page,
     "All have data-page" if all_data_page else
     f"Missing data-page: {[a.get_text(strip=True) for a in nav_links if not a.has_attr('data-page')]}")

home_nav = next((a for a in nav_links if a.get("data-page") == "page-home"), None)
test("T05f: Home nav <a> has aria-current='page'",
     home_nav and home_nav.get("aria-current") == "page",
     f"aria-current={home_nav.get('aria-current')}" if home_nav else "Home nav not found")

# ============================================================
section("UNIT -- HTML Structure: Service Cards")

service_cards = soup.find_all(class_="service-index-item")
test("T06a: Exactly 6 service index items",
     len(service_cards) == 6,
     f"Found {len(service_cards)} (expected 6)")

all_buttons = all(c.name == "button" for c in service_cards)
test("T06b: All 6 service index items are <button> elements",
     all_buttons,
     "All are buttons" if all_buttons else
     f"Non-button items: {[c.name for c in service_cards if c.name != 'button']}")

all_type_button = all(c.get("type") == "button" for c in service_cards)
test("T06c: All 6 service buttons have type='button'",
     all_type_button,
     "All have type='button'" if all_type_button else
     f"Wrong types: {[c.get('type') for c in service_cards if c.get('type') != 'button']}")

# ============================================================
section("UNIT -- HTML Structure: Logo, Contact Form, CSS, Headings")

logo_imgs = soup.find_all("img", class_="logo-img")
header_logo = soup.find("header").find("img") if soup.find("header") else None

test("T07a: Logo <img> has width='160'",
     header_logo and header_logo.get("width") == "160",
     f"width={header_logo.get('width')}" if header_logo else "Logo img not found")

test("T07b: Logo <img> has height='40'",
     header_logo and header_logo.get("height") == "40",
     f"height={header_logo.get('height')}" if header_logo else "Logo img not found")

contact_success = soup.find(id="contact-success")
contact_form = soup.find(id="contact-form")
success_in_form = False
if contact_form and contact_success:
    # Check if contact-success is inside contact-form
    for parent in contact_success.parents:
        if parent == contact_form:
            success_in_form = True
            break

test("T07c: #contact-success is NOT inside <form> element",
     contact_success and not success_in_form,
     "success div outside form" if (contact_success and not success_in_form) else "ERROR: success div inside form or not found")

# Check CSS overflow-x on .site-header
header_overflow = "overflow-x: hidden" in html_source or "overflow-x:hidden" in html_source
test("T07d: CSS includes overflow-x: hidden (header overflow fix)",
     header_overflow,
     "overflow-x: hidden found" if header_overflow else "NOT found in CSS")

# Check heading hierarchy -- no h1->h3 or h2->h4 skips
all_headings = []
for tag in soup.find_all(re.compile(r'^h[1-6]$')):
    level = int(tag.name[1])
    all_headings.append((level, tag.get_text(strip=True)[:60]))

h1_to_h3_skips = []
h2_to_h4_skips = []
for i in range(1, len(all_headings)):
    prev_level, prev_text = all_headings[i-1]
    curr_level, curr_text = all_headings[i]
    if prev_level == 1 and curr_level == 3:
        h1_to_h3_skips.append(f"'{curr_text}' (after '{prev_text}')")
    if prev_level == 2 and curr_level == 4:
        h2_to_h4_skips.append(f"'{curr_text}' (after '{prev_text}')")

test("T07e: No h1->h3 heading skips",
     len(h1_to_h3_skips) == 0,
     "No h1->h3 skips" if not h1_to_h3_skips else f"Skips: {h1_to_h3_skips}")

test("T07f: No h2->h4 heading skips",
     len(h2_to_h4_skips) == 0,
     "No h2->h4 skips" if not h2_to_h4_skips else f"Skips: {h2_to_h4_skips}")

# ============================================================
# SCHEMA / JSON-LD Tests
# ============================================================
section("SCHEMA -- JSON-LD Structured Data")

scripts = soup.find_all("script", type="application/ld+json")
test("S08a: At least 5 JSON-LD <script> blocks present",
     len(scripts) >= 5,
     f"Found {len(scripts)} JSON-LD blocks (expected >=5)")

# Parse all schemas
schemas = []
for s in scripts:
    try:
        schemas.append(json.loads(s.string))
    except Exception as e:
        schemas.append(None)

valid_schemas = [s for s in schemas if s is not None]
test("S08b: All JSON-LD blocks are valid JSON",
     len(valid_schemas) == len(scripts),
     f"{len(valid_schemas)}/{len(scripts)} valid")

# Find ProfessionalService schema
prof_service = next(
    (s for s in valid_schemas if isinstance(s, dict) and s.get("@type") in ["ProfessionalService", "LocalBusiness"]),
    None
)
test("S08c: ProfessionalService schema exists",
     bool(prof_service),
     f"Found: {prof_service.get('@type') if prof_service else 'NOT FOUND'}")

test("S08d: ProfessionalService has contactPoint",
     prof_service and "contactPoint" in prof_service,
     "contactPoint found" if prof_service and "contactPoint" in prof_service else "contactPoint MISSING")

if prof_service and "contactPoint" in prof_service:
    cp = prof_service["contactPoint"]
    test("S08e: contactPoint has @type ContactPoint",
         isinstance(cp, dict) and cp.get("@type") == "ContactPoint",
         f"@type={cp.get('@type')}" if isinstance(cp, dict) else "contactPoint not a dict")
else:
    test("S08e: contactPoint has @type ContactPoint", False, "No contactPoint")

# FAQPage schema
faq_schema = next(
    (s for s in valid_schemas if isinstance(s, dict) and s.get("@type") == "FAQPage"),
    None
)
test("S09a: FAQPage schema exists",
     bool(faq_schema),
     "FAQPage found" if faq_schema else "NOT FOUND")

if faq_schema:
    qa_pairs = faq_schema.get("mainEntity", [])
    test("S09b: FAQPage has at least 5 Q&A pairs",
         len(qa_pairs) >= 5,
         f"Found {len(qa_pairs)} Q&A pairs (expected >=5)")
else:
    test("S09b: FAQPage has at least 5 Q&A pairs", False, "No FAQPage schema")

# SiteNavigationElement
site_nav_schema = next(
    (s for s in valid_schemas if isinstance(s, dict) and s.get("@type") == "SiteNavigationElement"),
    None
)
# Also check if any schema has siteNavigationElement as type
if not site_nav_schema:
    for s in valid_schemas:
        if isinstance(s, dict) and "SiteNavigation" in str(s.get("@type", "")):
            site_nav_schema = s
            break

test("S10a: SiteNavigationElement schema exists",
     bool(site_nav_schema),
     f"Found" if site_nav_schema else "NOT FOUND")

# BreadcrumbList schema
breadcrumb_schema = next(
    (s for s in valid_schemas if isinstance(s, dict) and s.get("@type") == "BreadcrumbList"),
    None
)
test("S10b: BreadcrumbList schema exists",
     bool(breadcrumb_schema),
     "BreadcrumbList found" if breadcrumb_schema else "NOT FOUND")

# WebSite schema
website_schema = next(
    (s for s in valid_schemas if isinstance(s, dict) and s.get("@type") == "WebSite"),
    None
)
test("S10c: WebSite schema exists",
     bool(website_schema),
     "WebSite found" if website_schema else "NOT FOUND")

# Check areaServed has cities
if prof_service:
    area_served = prof_service.get("areaServed", [])
    test("S08f: ProfessionalService has areaServed with cities",
         isinstance(area_served, list) and len(area_served) >= 5,
         f"areaServed has {len(area_served) if isinstance(area_served, list) else 'N/A'} entries")
else:
    test("S08f: ProfessionalService has areaServed with cities", False, "No ProfessionalService")

# ============================================================
# META / SEO Tests
# ============================================================
section("META -- SEO and Document Meta")

title_tag = soup.find("title")
test("M11a: <title> tag present",
     bool(title_tag),
     f"Title: {title_tag.get_text()[:60]}" if title_tag else "NOT FOUND")

canonical = soup.find("link", rel="canonical")
test("M11b: Canonical link tag present",
     bool(canonical),
     f"canonical={canonical.get('href')}" if canonical else "NOT FOUND")

og_title = soup.find("meta", property="og:title")
og_desc = soup.find("meta", property="og:description")
og_image = soup.find("meta", property="og:image")
test("M11c: OpenGraph title, description, image present",
     bool(og_title) and bool(og_desc) and bool(og_image),
     f"og:title={bool(og_title)}, og:desc={bool(og_desc)}, og:image={bool(og_image)}")

meta_desc = soup.find("meta", attrs={"name": "description"})
test("M11d: Meta description present",
     bool(meta_desc),
     f"desc len={len(meta_desc.get('content',''))}" if meta_desc else "NOT FOUND")

html_lang = soup.find("html")
test("M11e: html lang='en' attribute",
     html_lang and html_lang.get("lang") == "en",
     f"lang={html_lang.get('lang')}" if html_lang else "No html tag")

skip_link = soup.find("a", href="#main-content")
if not skip_link:
    skip_link = soup.find("a", attrs={"href": re.compile(r"#main")})
test("M11f: Skip navigation link present",
     bool(skip_link),
     f"Skip link: {skip_link.get('href')}" if skip_link else "NOT FOUND")

main_elem = soup.find("main")
test("M11g: <main> element present",
     bool(main_elem),
     "main found" if main_elem else "NOT FOUND")

# ============================================================
# INTEGRATION: HTTP Tests
# ============================================================
section("INTEGRATION -- HTTP Endpoints")

def check_url(url, expected_status=200, timeout=10):
    try:
        r = requests.get(url, timeout=timeout, allow_redirects=True)
        return r.status_code, r
    except Exception as e:
        return None, str(e)

# Sitemap
status, resp = check_url(f"{LIVE_BASE}/sitemap.xml")
test("I12a: sitemap.xml returns HTTP 200",
     status == 200,
     f"status={status}")

if status == 200:
    test("I12b: sitemap.xml is valid XML with URLs",
         "urlset" in resp.text or "sitemapindex" in resp.text,
         "Valid XML sitemap")
else:
    test("I12b: sitemap.xml is valid XML with URLs", False, f"status={status}")

# robots.txt
status, resp = check_url(f"{LIVE_BASE}/robots.txt")
test("I13a: robots.txt returns HTTP 200",
     status == 200,
     f"status={status}")

if status == 200:
    test("I13b: robots.txt references sitemap",
         "sitemap" in resp.text.lower(),
         "sitemap in robots.txt" if "sitemap" in resp.text.lower() else "No sitemap in robots.txt")
else:
    test("I13b: robots.txt references sitemap", False, f"status={status}")

# Main page
status, resp = check_url(LIVE_BASE)
test("I14a: Main site returns HTTP 200",
     status == 200,
     f"status={status}")

# City pages - sample 10
section("INTEGRATION -- City Landing Pages (10-page sample)")
city_pass = 0
city_fail = 0
for city_slug in CITY_PAGE_SAMPLE:
    url = f"{LIVE_BASE}/{city_slug}"
    status, resp = check_url(url, timeout=15)
    ok = status == 200
    if ok:
        city_pass += 1
    else:
        city_fail += 1
    test(f"I15: {city_slug}",
         ok,
         f"HTTP {status}" if status else f"Error")
    time.sleep(0.3)  # polite rate limiting

# ============================================================
# COVERAGE REPORT
# ============================================================
section("COVERAGE ANALYSIS")

# Count tests by category
categories = {
    "Unit JS (T01-T03)": [r for r in results if r[1].startswith(("T01","T02","T03"))],
    "Unit HTML (T04-T07)": [r for r in results if r[1].startswith(("T04","T05","T06","T07"))],
    "Schema (S08-S10)": [r for r in results if r[1].startswith("S")],
    "Meta (M11)": [r for r in results if r[1].startswith("M")],
    "Integration (I12-I15)": [r for r in results if r[1].startswith("I")],
}

for cat, cat_results in categories.items():
    cat_pass = sum(1 for r in cat_results if r[0] == PASS)
    cat_total = len(cat_results)
    pct = (cat_pass / cat_total * 100) if cat_total else 0
    print(f"  {cat}: {cat_pass}/{cat_total} ({pct:.0f}%)")

total = pass_count + fail_count
coverage_pct = (pass_count / total * 100) if total else 0

print(f"\n{'='*60}")
print(f"  TOTAL: {pass_count}/{total} passed ({coverage_pct:.1f}%)")
print(f"  PASS: {pass_count}  FAIL: {fail_count}")
print(f"{'='*60}")

# List failures
failures = [r for r in results if r[0] == FAIL]
if failures:
    print(f"\n  FAILURES ({len(failures)}):")
    for status, name, detail in failures:
        print(f"    - {name}")
        if detail:
            print(f"      -> {detail}")
else:
    print("\n  ** ALL TESTS PASSED!")

# Exit code
sys.exit(0 if fail_count == 0 else 1)

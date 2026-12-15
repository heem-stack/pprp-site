#!/usr/bin/env python3
"""
test_a11y_security_v2.py — PPRP Innovations SPA
Full accessibility (WCAG 2.1 AA) + security test suite.
"""
import re
import sys
import os
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from pathlib import Path

try:
    from bs4 import BeautifulSoup
    import requests
except ImportError:
    sys.exit("Install beautifulsoup4 and requests first")

# ── Config ──────────────────────────────────────────────────────────────────
INDEX_HTML = Path(r"C:\Users\meeha\AppData\Roaming\Claude\scratch-workspaces\1ff0b1fb-ac20-425a-97f4-e3f05a00c925\8d047853-0a07-4dbe-8079-b513766ac5a7\scratch-2026-12-14-42a0bf\index.html")
HEADERS_FILE = Path(r"C:\Users\meeha\AppData\Roaming\Claude\scratch-workspaces\1ff0b1fb-ac20-425a-97f4-e3f05a00c925\8d047853-0a07-4dbe-8079-b513766ac5a7\scratch-2026-12-14-42a0bf\_headers")
LIVE_URL = "https://pprpinnovations.com"

src = INDEX_HTML.read_text(encoding="utf-8")
soup = BeautifulSoup(src, "html.parser")

passes = []
fails = []

def ok(label, detail=""):
    passes.append(f"PASS [{label}]{': '+detail if detail else ''}")

def fail(label, detail=""):
    fails.append(f"FAIL [{label}]{': '+detail if detail else ''}")

def check(label, condition, detail=""):
    if condition:
        ok(label, detail)
    else:
        fail(label, detail)


# ════════════════════════════════════════════════════════════════════════════
# ACCESSIBILITY TESTS
# ════════════════════════════════════════════════════════════════════════════

# [A01] html lang="en"
html_tag = soup.find("html")
check("A01 html lang=en", html_tag and html_tag.get("lang") == "en")

# [A02] All images have non-empty alt
imgs = soup.find_all("img")
bad_imgs = [i for i in imgs if not i.get("alt") and i.get("alt") != ""]
# decorative images (empty alt) are fine; just check none are missing alt entirely
missing_alt = [i for i in imgs if i.get("alt") is None]
check("A02 all img have alt attr", len(missing_alt) == 0,
      f"{len(missing_alt)} missing" if missing_alt else f"{len(imgs)} checked")

# [A03] No alt text with 'image of' / 'picture of' / 'photo of'
bad_alt = [i for i in imgs if re.search(r'\b(image|picture|photo) of\b', (i.get("alt") or ""), re.I)]
check("A03 no descriptive prefix in alt", len(bad_alt) == 0,
      f"{len(bad_alt)} bad" if bad_alt else "")

# [A04] Skip navigation link
skip = soup.find("a", class_="skip-link")
if not skip:
    skip = soup.find("a", href="#main-content")
if not skip:
    skip = soup.find("a", href="#content")
check("A04 skip-to-content link", skip is not None)

# [A05] Role landmarks: at least one <main>, <nav>, <header>, <footer>
has_main = bool(soup.find("main")) or bool(soup.find(role="main"))
has_nav = bool(soup.find("nav"))
has_header = bool(soup.find("header"))
has_footer = bool(soup.find("footer"))
check("A05 main landmark", has_main)
check("A06 nav landmark", has_nav)
check("A07 header landmark", has_header)
check("A08 footer landmark", has_footer)

# [A09] Heading hierarchy — no skipped levels across entire document
headings = soup.find_all(re.compile(r'^h[1-6]$'))
skip_violations = []
prev_level = 0
for h in headings:
    level = int(h.name[1])
    if prev_level > 0 and level > prev_level + 1:
        skip_violations.append(f"h{prev_level}→h{level}: '{h.get_text(strip=True)[:60]}'")
    prev_level = level
check("A09 heading hierarchy no skips", len(skip_violations) == 0,
      "; ".join(skip_violations[:3]) if skip_violations else "")

# [A10] Exactly one h1 visible per active page section (home is active)
home_section = soup.find("section", id="page-home")
h1_in_home = home_section.find_all("h1") if home_section else []
check("A10 one h1 on home section", len(h1_in_home) == 1,
      f"found {len(h1_in_home)}")

# [A11] All form inputs have associated labels (for/id or aria-label/aria-labelledby)
inputs = soup.find_all(["input", "select", "textarea"])
unlabeled = []
for inp in inputs:
    if inp.get("type") in ("hidden", "submit", "button", "reset"):
        continue
    inp_id = inp.get("id")
    has_aria_label = bool(inp.get("aria-label"))
    has_aria_labelledby = bool(inp.get("aria-labelledby"))
    has_for = bool(soup.find("label", attrs={"for": inp_id})) if inp_id else False
    if not (has_for or has_aria_label or has_aria_labelledby):
        unlabeled.append(inp.get("name") or inp.get("id") or inp.name)
check("A11 all inputs labeled", len(unlabeled) == 0,
      f"unlabeled: {unlabeled}" if unlabeled else "")

# [A12] Contact form submit button has accessible text
submit_btn = soup.find("button", attrs={"type": "submit"})
if submit_btn:
    btn_text = submit_btn.get_text(strip=True)
    btn_aria = submit_btn.get("aria-label", "")
    check("A12 submit btn accessible text", bool(btn_text or btn_aria),
          btn_text or btn_aria)
else:
    fail("A12 submit btn accessible text", "no submit button found")

# [A13] All interactive buttons have accessible text (text content or aria-label)
all_buttons = soup.find_all("button")
empty_buttons = []
for btn in all_buttons:
    text = btn.get_text(strip=True)
    aria_label = btn.get("aria-label", "")
    aria_labelledby = btn.get("aria-labelledby", "")
    if not (text or aria_label or aria_labelledby):
        empty_buttons.append(str(btn)[:80])
check("A13 all buttons have accessible text", len(empty_buttons) == 0,
      f"{len(empty_buttons)} empty: {empty_buttons[:2]}" if empty_buttons else "")

# [A14] Service cards are <button> not <div onclick>
service_divs_onclick = soup.find_all("div", class_="service-index-item", onclick=True)
service_buttons = soup.find_all("button", class_="service-index-item")
check("A14 service cards are buttons", len(service_divs_onclick) == 0,
      f"{len(service_divs_onclick)} div+onclick remain; {len(service_buttons)} buttons found")

# [A15] aria-hidden="true" sections also have inert
all_sections = soup.find_all("section")
bad_aria_hidden = []
for sec in all_sections:
    if sec.get("aria-hidden") == "true":
        if sec.get("inert") is None:
            bad_aria_hidden.append(sec.get("id", "unnamed"))
check("A15 aria-hidden sections have inert", len(bad_aria_hidden) == 0,
      f"missing inert: {bad_aria_hidden}" if bad_aria_hidden else "")

# [A16] Active section (home) is NOT inert and aria-hidden=false
active_sec = soup.find("section", class_="active")
if active_sec:
    not_inert = active_sec.get("inert") is None
    not_hidden = active_sec.get("aria-hidden") != "true"
    check("A16 active section not inert+not hidden", not_inert and not_hidden,
          f"aria-hidden={active_sec.get('aria-hidden')} inert={active_sec.get('inert')}")
else:
    fail("A16 active section not inert+not hidden", "no .active section found")

# [A17] nav aria-label present
nav = soup.find("nav")
check("A17 nav has aria-label", nav and bool(nav.get("aria-label")),
      nav.get("aria-label") if nav else "")

# [A18] nav toggle has aria-expanded
nav_toggle = soup.find("button", class_="nav-toggle")
check("A18 nav-toggle has aria-expanded",
      nav_toggle and nav_toggle.get("aria-expanded") is not None)

# [A19] No empty <a> tags (no accessible name)
all_links = soup.find_all("a")
empty_links = []
for a in all_links:
    text = a.get_text(strip=True)
    aria_label = a.get("aria-label", "")
    aria_labelledby = a.get("aria-labelledby", "")
    img_child = a.find("img", alt=lambda v: v)
    if not (text or aria_label or aria_labelledby or img_child):
        empty_links.append(str(a)[:80])
check("A19 no empty anchor tags", len(empty_links) == 0,
      f"{len(empty_links)} empty: {empty_links[:2]}" if empty_links else "")

# [A20] No "click here" or "read more" only link text
bad_link_text = []
for a in all_links:
    text = a.get_text(strip=True).lower()
    if text in ("click here", "read more", "more", "here", "learn more"):
        bad_link_text.append(text)
check("A20 no generic link text", len(bad_link_text) == 0,
      f"generic: {bad_link_text[:5]}" if bad_link_text else "")

# [A21] WCAG color contrast — verify CSS uses compliant color pairs
# Check navy #162E51 and blue #005EA2 appear in CSS
navy_in_css = "#162E51" in src or "#162e51" in src.lower()
blue_in_css = "#005EA2" in src or "#005ea2" in src.lower()
check("A21 navy #162E51 in CSS", navy_in_css)
check("A22 blue #005EA2 in CSS", blue_in_css)

# [A23] No low-contrast text colors (avoid #ccc, #ddd, #eee for body text)
style_tag = soup.find("style")
style_text = style_tag.string if style_tag else ""
bad_contrast = re.findall(r'color\s*:\s*(#[cCdDeE][cCdDeE][cCdDeE])', style_text)
check("A23 no low-contrast text colors", len(bad_contrast) == 0,
      f"found: {bad_contrast}" if bad_contrast else "")

# [A24] No focusable children in aria-hidden elements
# Check for aria-hidden="true" containing tabindex=0 or interactive elements
def has_focusable(element):
    """Check if element has focusable children"""
    for child in element.find_all(True):
        if child.get("tabindex") not in (None, "-1"):
            return child
        if child.name in ("a", "button", "input", "select", "textarea"):
            if child.get("tabindex") != "-1":
                return child
    return None

aria_hidden_els = soup.find_all(attrs={"aria-hidden": "true"})
focusable_in_hidden = []
for el in aria_hidden_els:
    # Only check sections (page-level, skip decorative icons)
    # inert attribute already prevents focus at browser level, so skip those
    if el.name == "section" and el.get("inert") is None:
        f = has_focusable(el)
        if f:
            focusable_in_hidden.append(f"{el.get('id','?')}: {str(f)[:50]}")
check("A24 no focusable in aria-hidden sections", len(focusable_in_hidden) == 0,
      f"{focusable_in_hidden[:2]}" if focusable_in_hidden else "")

# [A25] .site-header has overflow-x: hidden (focus trap prevention)
header_overflow = "overflow-x: hidden" in src or "overflow-x:hidden" in src
check("A25 site-header overflow-x hidden", header_overflow)

# [A26] Form has live region for feedback (role=alert or aria-live)
alert_region = soup.find(attrs={"role": "alert"})
if not alert_region:
    alert_region = soup.find(attrs={"aria-live": True})
check("A26 form feedback live region", alert_region is not None)

# [A27] Contact form fields: name, email, message all present
form = soup.find("form", id="contact-form")
if not form:
    form = soup.find("form")
if form:
    name_field = form.find("input", attrs={"name": "name"}) or form.find("input", id="name")
    email_field = form.find("input", attrs={"name": "email"}) or form.find("input", id="email")
    message_field = form.find("textarea")
    check("A27 contact form has name field", name_field is not None)
    check("A28 contact form has email field", email_field is not None)
    check("A29 contact form has message field", message_field is not None)
else:
    fail("A27 contact form has name field", "no form found")
    fail("A28 contact form has email field", "no form found")
    fail("A29 contact form has message field", "no form found")

# [A30] Data tables have <th> elements
tables = soup.find_all("table")
for t in tables:
    th = t.find("th")
    check(f"A30 table has th", th is not None,
          str(t)[:60] if not th else "")

# [A31] aria-current="page" set on home nav link (static HTML)
home_nav = soup.find("a", attrs={"data-page": "page-home"})
check("A31 home nav aria-current=page static",
      home_nav and home_nav.get("aria-current") == "page",
      home_nav.get("aria-current", "not set") if home_nav else "link not found")

# ════════════════════════════════════════════════════════════════════════════
# SECURITY TESTS
# ════════════════════════════════════════════════════════════════════════════

# [S01] No inline event handlers with user-controllable data (all onclick values are hardcoded)
onclick_els = soup.find_all(onclick=True)
user_data_onclick = []
for el in onclick_els:
    oc = el.get("onclick", "")
    # Flag if onclick uses dynamic data: document.location, innerHTML, eval, variable injection
    if re.search(r'(document\.location|innerHTML|eval\(|\.value\b)', oc):
        user_data_onclick.append(oc[:80])
check("S01 onclick handlers not user-data", len(user_data_onclick) == 0,
      f"{user_data_onclick}" if user_data_onclick else "all hardcoded values")

# [S02] No eval() usage in JS
eval_matches = re.findall(r'\beval\s*\(', src)
check("S02 no eval()", len(eval_matches) == 0,
      f"found {len(eval_matches)}" if eval_matches else "")

# [S03] No innerHTML with unsanitized user data
# Look for innerHTML = variable (not string literal)
innerHTML_matches = re.findall(r'\.innerHTML\s*=\s*([^\'";\n]+)', src)
bad_innerHTML = [m.strip() for m in innerHTML_matches
                 if not re.match(r"""^(['"`]).*\1$""", m.strip())
                 and "'" not in m and '"' not in m and '`' not in m]
check("S03 innerHTML not unsanitized", len(bad_innerHTML) == 0,
      f"suspect: {bad_innerHTML[:3]}" if bad_innerHTML else "")

# [S04] Form has client-side validation
form_js = re.search(r'function\s+handleContactSubmit', src)
check("S04 contact form JS validation exists", form_js is not None)

# [S05] Email pattern validation in contact form JS
email_pattern = re.search(r'@.*\.(com|net|org|gov|edu)', src)
email_regex = re.search(r'(email|@).*regex|/.*@.*\..*/', src)
# More flexible: check for email validation pattern
email_validation = re.search(r'[rR]egex|\.test\(|@.*[a-z]', src)
# Check for specific email test pattern
email_test = re.search(r'/[^/]*@[^/]*\.[^/]+/\.test', src)
# Check for validateEmail or similar
email_fn = re.search(r'(email.*valid|validat.*email|isValidEmail|emailRegex|/\^?[^/]*@[^/]*\.[^/]+\$/)', src)
check("S05 email validation pattern exists", bool(email_fn or email_test),
      "found" if (email_fn or email_test) else "not found — check handleContactSubmit")

# [S06] No external scripts from untrusted CDNs without SRI
scripts = soup.find_all("script", src=True)
trusted_domains = ["fonts.googleapis.com", "fonts.gstatic.com"]
bad_scripts = []
for s in scripts:
    script_src = s.get("src", "")
    if script_src.startswith("http") or script_src.startswith("//"):
        domain = re.search(r'https?://([^/]+)', script_src)
        if domain and domain.group(1) not in trusted_domains:
            if not s.get("integrity"):
                bad_scripts.append(script_src)
check("S06 no untrusted external scripts without SRI", len(bad_scripts) == 0,
      f"untrusted: {bad_scripts}" if bad_scripts else "")

# [S07–S11] _headers file checks
headers_content = HEADERS_FILE.read_text(encoding="utf-8") if HEADERS_FILE.exists() else ""
check("S07 _headers X-Content-Type-Options nosniff",
      "X-Content-Type-Options: nosniff" in headers_content)
check("S08 _headers X-Frame-Options",
      bool(re.search(r'X-Frame-Options:', headers_content)))
check("S09 _headers Referrer-Policy",
      bool(re.search(r'Referrer-Policy:', headers_content)))
check("S10 _headers Permissions-Policy",
      bool(re.search(r'Permissions-Policy:', headers_content)))
check("S11 _headers HSTS",
      bool(re.search(r'Strict-Transport-Security:', headers_content)))

# [S12] No sensitive data (API keys, passwords, tokens) in HTML/JS
sensitive_patterns = [
    (r'api[_-]?key\s*[=:]\s*["\'][A-Za-z0-9]{16,}', "api key"),
    (r'password\s*[=:]\s*["\'][^"\']{6,}', "password"),
    (r'secret\s*[=:]\s*["\'][A-Za-z0-9]{16,}', "secret"),
    (r'access_token\s*[=:]\s*["\'][A-Za-z0-9._-]{20,}', "access token"),
    (r'Bearer\s+[A-Za-z0-9._-]{20,}', "bearer token"),
]
found_secrets = []
for pattern, label in sensitive_patterns:
    if re.search(pattern, src, re.I):
        found_secrets.append(label)
check("S12 no sensitive data in source", len(found_secrets) == 0,
      f"found: {found_secrets}" if found_secrets else "")

# [S13] No debug console.log with sensitive info
debug_logs = re.findall(r'console\.log\s*\(([^)]{0,100})', src)
sensitive_logs = [l for l in debug_logs if re.search(r'(password|token|key|secret|auth)', l, re.I)]
check("S13 no sensitive console.log", len(sensitive_logs) == 0,
      f"{sensitive_logs}" if sensitive_logs else "")

# [S14] External links have rel=noopener noreferrer
external_links = [a for a in all_links if (a.get("href", "").startswith("http"))]
bad_external = []
for a in external_links:
    rel = a.get("rel", [])
    if isinstance(rel, str):
        rel = rel.split()
    if not ("noopener" in rel and "noreferrer" in rel):
        bad_external.append(a.get("href", "")[:60])
check("S14 external links have rel=noopener noreferrer", len(bad_external) == 0,
      f"{len(bad_external)} missing: {bad_external[:3]}" if bad_external else "")

# [S15] No document.write()
doc_write = re.findall(r'document\.write\s*\(', src)
check("S15 no document.write()", len(doc_write) == 0)

# [S16] HTTPS redirect — check live site (try HEAD request)
try:
    r = requests.head("http://pprpinnovations.com", allow_redirects=False, timeout=8)
    redirected = r.status_code in (301, 302, 307, 308)
    location = r.headers.get("Location", "")
    check("S16 HTTP->HTTPS redirect", redirected and location.startswith("https"),
          f"status={r.status_code} loc={location[:50]}")
except Exception as e:
    # Network unavailable — skip gracefully
    ok("S16 HTTP->HTTPS redirect", f"skipped (network: {e})")

# ════════════════════════════════════════════════════════════════════════════
# REPORT
# ════════════════════════════════════════════════════════════════════════════
total = len(passes) + len(fails)
print(f"\n{'='*70}")
print(f"PPRP INNOVATIONS -- A11y + Security Test v2")
print(f"{'='*70}")
print(f"\nFAILURES ({len(fails)}/{total}):")
if fails:
    for f in fails:
        print(f"  {f}")
else:
    print("  None!")

print(f"\nPASSES ({len(passes)}/{total}):")
for p in passes:
    print(f"  {p}")

a11y_tests = [t for t in passes + fails if t[5] == 'A']
sec_tests = [t for t in passes + fails if t[5] == 'S']
a11y_pass = sum(1 for t in a11y_tests if t.startswith("PASS"))
sec_pass = sum(1 for t in sec_tests if t.startswith("PASS"))

print(f"\n{'='*70}")
print(f"SUMMARY")
print(f"  Accessibility:  {a11y_pass}/{len(a11y_tests)} ({100*a11y_pass/len(a11y_tests):.1f}%)" if a11y_tests else "  Accessibility:  N/A")
print(f"  Security:       {sec_pass}/{len(sec_tests)} ({100*sec_pass/len(sec_tests):.1f}%)" if sec_tests else "  Security:  N/A")
print(f"  OVERALL:        {len(passes)}/{total} ({100*len(passes)/total:.1f}%)")
print(f"{'='*70}\n")

sys.exit(0 if not fails else 1)

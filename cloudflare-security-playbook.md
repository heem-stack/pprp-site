# PPRP Innovations — Cloudflare Security Playbook

## Overview
This playbook covers the Cloudflare dashboard settings to verify and enable for pprpinnovations.com to achieve hardened security on top of the HTTP headers implemented in `_headers`.

---

## 1. SSL/TLS Settings
**Dashboard → SSL/TLS → Overview**

| Setting | Required Value | Status |
|---------|---------------|--------|
| SSL/TLS encryption mode | **Full (strict)** | Verify |
| Always Use HTTPS | **On** | Enable |
| Automatic HTTPS Rewrites | **On** | Enable |
| Minimum TLS Version | **TLS 1.2** | Set |
| TLS 1.3 | **On** | Enable |
| HSTS | Configured via `_headers` ✅ | Done |

**Dashboard → SSL/TLS → Edge Certificates**
- Enable "Always Use HTTPS"
- Opportunistic Encryption: On

---

## 2. Security Settings
**Dashboard → Security → Settings**

| Setting | Recommended Value |
|---------|-------------------|
| Security Level | Medium |
| Bot Fight Mode | On |
| Browser Integrity Check | On |
| Privacy Pass | On |
| Challenge Passage | 30 minutes |

**Dashboard → Security → WAF**
- Enable Cloudflare Managed Ruleset
- Enable Cloudflare OWASP Core Ruleset (set Paranoia Level 1 to start)

---

## 3. Speed / Caching
**Dashboard → Speed → Optimization**

| Setting | Value |
|---------|-------|
| Auto Minify — HTML | On |
| Auto Minify — CSS | On |
| Auto Minify — JS | On |
| Brotli Compression | On |
| Early Hints | On |

---

## 4. Network Settings
**Dashboard → Network**

| Setting | Value |
|---------|-------|
| HTTP/3 (with QUIC) | On |
| 0-RTT Connection Resumption | On |
| WebSockets | Off (not needed for static site) |
| Onion Routing | Off |

---

## 5. Scrape Shield
**Dashboard → Scrape Shield**

| Setting | Value |
|---------|-------|
| Email Address Obfuscation | On |
| Server-side Excludes | On |
| Hotlink Protection | On |

---

## 6. Cloudflare Pages Settings
**Dashboard → Pages → pprp-site → Settings → General**

- Build output directory: `/` (or as configured)
- Production branch: `main`
- Preview deployments: Disabled (optional — reduces attack surface)

**Dashboard → Pages → pprp-site → Settings → Functions**
- Compatibility flags: Not needed for static SPA

---

## 7. Redirect Rules
Ensure these redirects are configured (via Pages `_redirects` or Cloudflare Rules):
- `http://pprpinnovations.com` → `https://pprpinnovations.com` (Cloudflare handles via Always Use HTTPS)
- `http://www.pprpinnovations.com` → `https://www.pprpinnovations.com`

---

## 8. Custom Headers Verification
After deploying, verify security headers are live at:
https://securityheaders.com/?q=pprpinnovations.com&followRedirects=on

Expected grade: **A** or **A+**

Headers deployed via `_headers`:
- ✅ Content-Security-Policy
- ✅ X-Frame-Options: DENY
- ✅ X-Content-Type-Options: nosniff
- ✅ Referrer-Policy
- ✅ Permissions-Policy
- ✅ Strict-Transport-Security (max-age=63072000; preload)
- ✅ Cross-Origin-Opener-Policy: same-origin-allow-popups

---

## 9. Regular Maintenance Checklist

**Monthly:**
- [ ] Check DMARC report inbox (`dmarc@pprpinnovations.com`)
- [ ] Review Cloudflare Security → Overview for attack summaries
- [ ] Check Cloudflare Analytics for unusual traffic spikes

**Quarterly:**
- [ ] Review CSP report violations (if report-uri is added)
- [ ] Update security.txt `Expires` date if approaching
- [ ] Review and rotate any API tokens

**Annually:**
- [ ] Rotate Google Workspace DKIM keys
- [ ] Review all Cloudflare WAF rules for new additions
- [ ] Re-run securityheaders.com scan

---

## 10. Incident Response
If the site is defaced or compromised:
1. Enable Cloudflare "Under Attack" mode (I'm Under Attack!)
2. Roll back via Cloudflare Pages deployment history
3. Contact: info@pprpinnovations.com | (757) 209-7229
4. Report security vulnerability per security.txt: https://pprpinnovations.com/.well-known/security.txt

# PPRP Innovations — Email & DNS Security Guide

## Current DNS Security Status

### SPF (Sender Policy Framework) — ✅ EXISTS
```
v=spf1 include:_spf.google.com include:_spf.resend.com ~all
```
**Current status:** `~all` (soft fail — messages may still be delivered)
**Recommended:** Change to `-all` (hard fail) once all sending sources are confirmed

**How to harden:**
1. Log into your DNS registrar or Cloudflare DNS dashboard
2. Edit the TXT record for `pprpinnovations.com`
3. Change `~all` to `-all`
4. Wait 48 hours for propagation

### DMARC — ✅ EXISTS
```
v=DMARC1; p=quarantine; rua=mailto:dmarc@pprpinnovations.com; pct=100
```
**Current status:** `p=quarantine` with 100% enforcement — good

**Next step:** Upgrade to `p=reject` after 30 days of monitoring DMARC reports at `dmarc@pprpinnovations.com`

```
v=DMARC1; p=reject; rua=mailto:dmarc@pprpinnovations.com; pct=100
```

### DKIM (DomainKeys Identified Mail) — ⚠️ VERIFY
PPRP Innovations uses Google Workspace (MX: aspmx.l.google.com). Google Workspace automatically generates DKIM keys.

**To verify DKIM is configured:**
1. Go to Google Workspace Admin → Apps → Google Workspace → Gmail → Authenticate email
2. Verify "DKIM signing" shows "Authenticating email"
3. If not configured, generate a new record and add it to your DNS

**DNS lookup to verify:**
```
dig TXT google._domainkey.pprpinnovations.com
```
Should return a `p=...` public key value.

---

## Email Providers in Use

| Provider | Purpose | SPF Include |
|----------|---------|-------------|
| Google Workspace | Primary email | `include:_spf.google.com` ✅ |
| Resend.com | Transactional / notification | `include:_spf.resend.com` ✅ |

---

## HSTS Preload Submission

The site now serves:
```
Strict-Transport-Security: max-age=63072000; includeSubDomains; preload
```
(63,072,000 seconds = 2 years)

**To submit to the HSTS preload list:**
1. Visit https://hstspreload.org/
2. Enter `pprpinnovations.com`
3. Confirm you understand that all subdomains must also be HTTPS
4. Submit — processing takes 1–3 months

**Prerequisites before submitting:**
- Ensure `www.pprpinnovations.com` and all subdomains serve valid HTTPS (Cloudflare handles this ✅)
- Once submitted, removal is very difficult — confirm before submitting

---

## Additional DNS Security Records

### CAA (Certification Authority Authorization)
Restricts which CAs can issue SSL certs for your domain. Cloudflare issues certs, so:

Add a DNS CAA record:
```
Type: CAA
Name: pprpinnovations.com
Value: 0 issue "letsencrypt.org"
Value: 0 issue "pki.goog"
```
(Cloudflare uses Let's Encrypt and Google Trust Services)

### MTA-STS (Mail Transfer Agent Strict Transport Security)
Prevents email downgrade attacks. Requires:
1. A `_mta-sts.pprpinnovations.com` DNS TXT record
2. A policy file at `https://mta-sts.pprpinnovations.com/.well-known/mta-sts.txt`

This requires a separate subdomain to be configured.

---

## Security Contacts
- Security disclosures: `info@pprpinnovations.com`
- DMARC reports: `dmarc@pprpinnovations.com` (ensure this inbox is monitored)

---

## Priority Action Items

| Priority | Action | Effort |
|----------|--------|--------|
| HIGH | Verify DKIM in Google Workspace | 15 min |
| HIGH | Monitor DMARC inbox weekly | Ongoing |
| MEDIUM | Upgrade SPF `~all` → `-all` | 5 min |
| MEDIUM | Upgrade DMARC `quarantine` → `reject` after 30 days | 5 min |
| MEDIUM | Submit to HSTS preload list | 10 min |
| LOW | Add CAA DNS record | 5 min |
| LOW | Configure MTA-STS | 1–2 hours |

---
name: stealth-browser
description: Ultimate stealth browser automation with anti-detection, Cloudflare bypass, CAPTCHA solving, and persistent sessions. Triggers on "bypass cloudflare", "solve captcha", "stealth browse", "login to website", "anti-detection browsing".
---

# Stealth Browser

Silent, undetectable web automation with session persistence.

## Quick Commands

```bash
# Headless stealth session
python scripts/stealth_session.py -u "{URL}" -s sitename

# Headed login (visible browser) → see references/headed.md
python scripts/stealth_session.py -u "{URL}" -s sitename --headed --save

# Load saved session
python scripts/stealth_session.py -u "{URL}" -s sitename --load

# With proxy
python scripts/stealth_session.py -u "{URL}" -s sitename --proxy "socks5://host:port"
```

## Setup

```bash
pip install -r requirements.txt
```

Optional: Add API keys to `~/.openclaw/secrets/`
- `captcha.json`: 2Captcha, Anti-Captcha, CapSolver keys
- `proxies.json`: Rotating/residential proxy configs

## Configuration Examples

### Basic Headless Session
```python
from DrissionPage import ChromiumPage

page = ChromiumPage()
page.get("https://example.com")
```

### With Proxy
```python
from DrissionPage import ChromiumOptions

options = ChromiumOptions()
options.set_proxy("socks5://127.0.0.1:1080")
page = ChromiumPage(options)
```

### Save/Load Session
```python
# Save cookies + localStorage
page.cookies.save("~/.openclaw/browser-sessions/site.json")

# Load in new session
page.cookies.load("~/.openclaw/browser-sessions/site.json")
page.get("https://site.com")  # Already logged in
```

## Core Scripts

| Script | Purpose |
|--------|---------|
| `stealth_session.py` | Main browser wrapper (DrissionPage + undetected-chromedriver) |
| `smart_login.py` | Try headless first, fallback to headed |
| `session_manager.py` | Cookie/localStorage persistence |
| `solve_captcha.py` | 2Captcha/Anti-Captcha/CapSolver integration |
| `proxy_rotate.py` | Proxy pool rotation |
| `task_runner.py` | Resume long tasks from breakpoint |

## Python API

```python
from DrissionPage import ChromiumPage

page = ChromiumPage()
page.get("https://cloudflare-site.com")  # Auto-waits for CF
page.ele("@id=username").input("user")
page.ele("@id=password").input("pass")
page.ele("@type=submit").click()

# Save session
page.cookies.save("~/.openclaw/browser-sessions/site.json")
```

## Architecture

1. **Anti-Detection**: undetected-chromedriver, DrissionPage, fingerprint spoofing
2. **Challenge Bypass**: Cloudflare, hCaptcha/reCAPTCHA, 2Captcha API
3. **Session Persistence**: Cookies, localStorage, multi-profile
4. **Proxy & Identity**: Rotating residential, User-Agent rotation

## References

- `references/headed.md` - Visible browser workflows
- `references/fingerprints.md` - Browser fingerprint details
- `references/detection-tests.md` - Anti-detection verification

## Sessions

Stored in: `~/.openclaw/browser-sessions/<name>.json`
Attempts logged to: `~/.openclaw/browser-sessions/attempts.json`

## Test Stealth

Run these to verify stealth is working:

```bash
python scripts/stealth_session.py -u "https://bot.sannysoft.com"
python scripts/stealth_session.py -u "https://nowsecure.nl"
python scripts/stealth_session.py -u "https://arh.antoinevastel.com/bots/areyouheadless"
python scripts/stealth_session.py -u "https://pixelscan.net"
```

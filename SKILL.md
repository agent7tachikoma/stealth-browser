---
name: stealth-browser
description: Ultimate stealth browser automation with anti-detection, Cloudflare bypass, CAPTCHA solving, persistent sessions, and silent operation. Use for any web automation requiring bot detection evasion, login persistence, headless browsing, or bypassing security measures. Triggers on "bypass cloudflare", "solve captcha", "stealth browse", "silent automation", "persistent login", "anti-detection", or any task needing undetectable browser automation. When user asks to "login to X website", automatically use headed mode for login, then save session for future headless reuse.
---

# Stealth Browser Automation

Silent, undetectable browser automation with anti-detection, session persistence, and challenge bypass.

## Strategy: Headless First, Headed Fallback

1. Always attempt **headless** mode first (silent, no UI)
2. Fall back to **headed** mode only when manual intervention is needed (CAPTCHA, login)
3. Save sessions after headed login for future headless reuse

---

## Quick Reference (CLI)

```bash
# Stealth browse (headless, default)
python scripts/stealth_session.py --url https://example.com --headless

# Save session after visiting a page
python scripts/stealth_session.py --url https://example.com --session mysite --save --headless

# Load saved session
python scripts/stealth_session.py --url https://example.com --session mysite --load --headless

# Headed mode (for manual login / CAPTCHA)
python scripts/stealth_session.py --url https://example.com/login --session mysite --save --headed

# Verify stealth patches
python scripts/stealth_session.py --url https://bot.sannysoft.com --verify-stealth --headless

# Smart login (auto headless->headed fallback)
python scripts/smart_login.py https://example.com/login mysite [account] [password]

# Interactive login (headed, save session)
python scripts/login_session.py login -u https://example.com/login -s mysite

# Use saved session
python scripts/login_session.py use -u https://example.com/dashboard -s mysite

# Session management
python scripts/session_manager.py list
python scripts/session_manager.py show mysite
python scripts/session_manager.py delete mysite

# Cloudflare bypass
python scripts/cf_bypass.py https://example.com --method drission
python scripts/cf_bypass.py https://example.com --test

# CAPTCHA solving (requires API keys)
python scripts/solve_captcha.py --type recaptcha2 --sitekey KEY --url https://example.com

# Proxy management
python scripts/proxy_rotate.py get --type residential
python scripts/proxy_rotate.py test http://proxy:8080
python scripts/proxy_rotate.py myip

# Task runner
python scripts/task_runner.py list
python scripts/task_runner.py status mytask

# Run tests
python scripts/test_stealth.py
```

---

## Python API Snippets

### Stealth Browsing (headless)

```python
import sys; sys.path.insert(0, 'scripts')
from stealth_session import get_drissionpage
from stealth_utils import random_user_agent, human_like_delay

page = get_drissionpage(headless=True)
page.get("https://example.com")
human_like_delay()
print(page.title, page.url)
page.quit()
```

### With undetected-chromedriver backend

```python
from stealth_session import get_undetected_chrome

driver = get_undetected_chrome(headless=True, proxy="http://proxy:8080")
driver.get("https://example.com")
print(driver.title)
driver.quit()
```

### Session Save / Load Cycle

```python
from stealth_session import get_drissionpage, save_session, load_session

# Save after browsing
page = get_drissionpage(headless=True)
page.get("https://example.com")
save_session(page, "mysite", backend="drission")
page.quit()

# Load later
page = get_drissionpage(headless=True)
page.get("https://example.com")  # navigate to domain first
load_session(page, "mysite", backend="drission")
page.refresh()
page.quit()
```

### SessionManager (advanced persistence)

```python
from session_manager import SessionManager

sm = SessionManager("mysite")

# Import from active browser
sm.import_from_browser(page, browser_type="drission")

# Apply to new browser
sm.apply_to_browser(new_page, browser_type="drission")

# Access data
cookies = sm.get_cookies()
cookies_for_domain = sm.get_cookies(domain="example.com")
ls = sm.get_local_storage()
```

### Smart Login (headless-first with fallback)

```python
from smart_login import smart_login

# Tries: 1) saved session 2) auto-login headless 3) headed manual
page = smart_login("https://example.com/login", "mysite", account="user", password="pass")
if page:
    print(page.title)
    page.quit()
```

### Cloudflare Bypass

```python
from cf_bypass import bypass_cloudflare_drission, get_cf_clearance, apply_cf_cookies_to_session
import requests

# Direct bypass (headless)
result = bypass_cloudflare_drission("https://example.com", headless=True, timeout=30)
# Returns: {cookies, user_agent, content, url, success}

# Auto-try all methods (drission -> cloudscraper -> flaresolverr)
result = get_cf_clearance("https://example.com", method="auto")

# Apply CF cookies to requests session
session = requests.Session()
apply_cf_cookies_to_session(session, result)
resp = session.get("https://example.com/api/data")
```

FlareSolverr (for stubborn sites):
```bash
docker run -d --name flaresolverr -p 8191:8191 ghcr.io/flaresolverr/flaresolverr
curl -X POST http://localhost:8191/v1 \
  -H "Content-Type: application/json" \
  -d '{"cmd":"request.get","url":"https://example.com","maxTimeout":60000}'
```

### CAPTCHA Solving

```python
from solve_captcha import solve_recaptcha_v2, solve_hcaptcha, solve_turnstile, inject_captcha_token

# reCAPTCHA v2
token = solve_recaptcha_v2(site_key="6Ld...", page_url="https://example.com", provider="2captcha")

# hCaptcha
token = solve_hcaptcha(site_key="...", page_url="https://example.com")

# Cloudflare Turnstile
token = solve_turnstile(site_key="...", page_url="https://example.com")

# Inject token into page
inject_captcha_token(page, token, captcha_type="recaptcha")  # or "hcaptcha", "turnstile"
```

### Proxy Rotation

```python
from proxy_rotate import ProxyPool, test_proxy, get_my_ip

pool = ProxyPool()  # loads from ~/.openclaw/secrets/proxies.json
proxy = pool.get_proxy(proxy_type="residential")

# Use with stealth browser
page = get_drissionpage(headless=True, proxy=proxy)

# Track results
pool.mark_success(proxy)  # or pool.mark_failed(proxy)

# Test proxy
result = test_proxy("http://proxy:8080")  # {success, ip, latency_ms}
print(get_my_ip())
```

### Stealth Utilities

```python
from stealth_utils import (
    random_user_agent, random_viewport_size, human_like_delay,
    inject_stealth_js, simulate_human_typing, test_stealth_indicator, STEALTH_JS
)

random_user_agent()          # Random Chrome UA (118-122, Win/Mac/Linux)
random_viewport_size()       # Random (width, height) tuple
human_like_delay(100, 500)   # Sleep 100-500ms
inject_stealth_js(page, backend='drission')  # or 'undetected'
simulate_human_typing(element, "text", backend='drission', wpm=80)
test_stealth_indicator(page, backend='drission')  # {webdriver_hidden, plugins_present, ...}
```

### Task Runner (resume from breakpoint)

```python
from task_runner import TaskRunner, run_with_timeout

task = TaskRunner("scrape_products")
task.set_total(100)
for item in items:
    if task.is_completed(item):
        continue
    # ... process item ...
    task.mark_completed(item)
task.finish()

# Run shell command with timeout + retry
result = run_with_timeout(["curl", "-s", "https://example.com"], timeout=30)
```

---

## Login Workflow

When user asks to login to any website:

```bash
# Step 1: Try headless with existing session
python scripts/stealth_session.py -u "https://site.com/dashboard" -s sitename --load --headless

# Step 2: If no session exists, use smart login (auto headless->headed)
python scripts/smart_login.py https://site.com/login sitename

# Step 3: Or open headed browser for manual login
python scripts/stealth_session.py -u "https://site.com/login" -s sitename --headed --save

# Step 4: Future use — headless with saved session
python scripts/stealth_session.py -u "https://site.com/dashboard" -s sitename --load --headless
```

Sessions stored in: `~/.openclaw/browser-sessions/<name>.json`

---

## Configuration

### CAPTCHA API Keys

Store in `~/.openclaw/secrets/captcha.json`:
```json
{"2captcha": "YOUR_KEY", "anticaptcha": "YOUR_KEY", "capsolver": "YOUR_KEY"}
```

### Proxy Configuration

Store in `~/.openclaw/secrets/proxies.json`:
```json
{
  "rotating": "http://user:pass@proxy:8080",
  "residential": ["socks5://user:pass@resi1:port", "socks5://user:pass@resi2:port"],
  "datacenter": ["http://user:pass@dc1:port"]
}
```

---

## File Structure

```
scripts/
├── stealth_utils.py      # Shared: STEALTH_JS, random_user_agent, human_like_delay, etc.
├── stealth_session.py    # Main: get_drissionpage(), get_undetected_chrome(), save/load_session()
├── session_manager.py    # SessionManager class, list/delete sessions
├── cf_bypass.py          # bypass_cloudflare_drission(), get_cf_clearance(), cloudscraper
├── solve_captcha.py      # solve_recaptcha_v2/v3(), solve_hcaptcha(), solve_turnstile()
├── proxy_rotate.py       # ProxyPool, test_proxy(), get_my_ip()
├── task_runner.py        # TaskRunner (resume), run_with_timeout()
├── login_session.py      # Interactive login: login_and_save(), use_saved_session()
├── smart_login.py        # smart_login() — headless-first with headed fallback
└── test_stealth.py       # Test suite for all components
```

## Best Practices

1. **Headless first** — only use headed for manual login or CAPTCHA
2. **Save sessions** after successful login for future headless reuse
3. **Use `stealth_utils`** functions (random_user_agent, human_like_delay, inject_stealth_js) in all scripts
4. **Rotate User-Agents** per session — `random_user_agent()`
5. **Test stealth** on https://bot.sannysoft.com before production use

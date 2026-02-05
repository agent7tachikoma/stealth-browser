---
name: stealth-browser
description: Ultimate stealth browser automation with anti-detection, Cloudflare bypass, CAPTCHA solving, persistent sessions, and silent operation. Use for any web automation requiring bot detection evasion, login persistence, headless browsing, or bypassing security measures. Triggers on "bypass cloudflare", "solve captcha", "stealth browse", "silent automation", "persistent login", "anti-detection", or any task needing undetectable browser automation. When user asks to "login to X website", automatically use headed mode for login, then save session for future headless reuse.
---

# Stealth Browser Automation v2.0

Silent, undetectable web automation combining multiple anti-detection layers.

**✓ FIXED:** Cookie handling for undetected-chromedriver, type safety, security vulnerabilities
**✓ ENHANCED:** WebGL/Canvas/Audio fingerprint protection, viewport randomization, human-like delays
**✓ NEW:** Automatic backend fallback, stealth verification, comprehensive test suite

---

## Agent Container (Pre-installed Environment) 🚀

**Everything ready to use** - Chrome 120, Python 3.12, Node.js, all tools installed.

### Quick Start

```bash
# Build and run
docker build -f Dockerfile.agent -t stealth-agent .
docker run -it -v $(pwd)/sessions:/workspace/sessions stealth-agent

# Inside container
test-stealth                    # Run tests
stealth                         # Enter stealth-browser directory
python scripts/stealth_session.py --url https://example.com --headless
```

### Pre-installed Tools

| Tool | Version | Path |
|------|---------|------|
| Chrome | 120.0.6099.224 | `/opt/chrome/chrome` |
| ChromeDriver | 120.0.6099.224 | `/opt/chrome/chromedriver` |
| Python | 3.12 | `/workspace/venv/bin/python` |
| Node.js | 20.x | `node` |
| opencode-ai | latest | `opencode` |
| vim, git, jq | latest | standard paths |

### Available Aliases

```bash
test-stealth     # Run test suite
stealth          # cd to stealth-browser + activate venv
ll, la, ..       # Standard shortcuts
```

### Environment

- **User**: `agent` (UID 1000, GID 1000)
- **Home**: `/home/agent`
- **Workspace**: `/workspace`
- **Sessions**: `/workspace/sessions` (mount this for persistence)
- **Projects**: `/workspace/projects`

---

## Quick Login Workflow (IMPORTANT)

When user asks to login to any website:

1. **Open in headed mode** (visible browser for manual login):
```bash
python scripts/stealth_session.py -u "{LOGIN_URL}" -s sitename --headed
```

2. **User logs in manually** in the visible browser

3. **Save session** after login confirmed:
```bash
python scripts/stealth_session.py -u "{TARGET_URL}" -s sitename --headed --save
```

4. **Future use** - load saved session (headless):
```bash
python scripts/stealth_session.py -u "{TARGET_URL}" -s sitename --load
```

Sessions stored in: `~/.openclaw/browser-sessions/<sitename>.json`

## Execution Strategy (IMPORTANT)

### 1. Silent First, Visible on Failure
- Prioritize headless mode for silent attempts
- Switch to headed visible mode only if failed or CAPTCHA required
- Avoid interrupting user operations

### 2. Resume from Breakpoint
Use `task_runner.py` to manage long task state:
```python
from task_runner import TaskRunner
task = TaskRunner('my_task')
task.set_total(100)
for i in items:
    if task.is_completed(i):
        continue  # Skip completed
    # Process...
    task.mark_completed(i)
task.finish()
```

### 3. Timeout Handling
- Default page timeout: 30 seconds
- Save progress every 50 items for long tasks
- Auto-retry 3 times on failure

### 4. Attempt Logging
All login attempts logged to: `~/.openclaw/browser-sessions/attempts.json`

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                  Stealth Browser v2.0                │
├─────────────────────────────────────────────────────┤
│  Layer 1: Anti-Detection Engine (ENHANCED)           │
│  - undetected-chromedriver                          │
│  - DrissionPage                                     │
│  - Browser fingerprint spoofing                     │
│  - WebGL/Canvas/Audio fingerprint masking           │
│  - Viewport randomization                           │
│  - Plugin/mimeTypes spoofing                        │
│  - Chrome runtime simulation                        │
├─────────────────────────────────────────────────────┤
│  Layer 2: Challenge Bypass                          │
│  - Cloudflare Turnstile/JS Challenge               │
│  - hCaptcha / reCAPTCHA integration                │
│  - 2Captcha / Anti-Captcha API                     │
├─────────────────────────────────────────────────────┤
│  Layer 3: Session Persistence                       │
│  - Cookie storage (JSON/SQLite)                    │
│  - localStorage sync                               │
│  - Multi-profile management                        │
│  - FIXED: Cookie format compatibility              │
├─────────────────────────────────────────────────────┤
│  Layer 4: Proxy & Identity                         │
│  - Rotating residential proxies                    │
│  - User-Agent rotation                             │
│  - Timezone/Locale spoofing                        │
│  - Human-like delays                               │
├─────────────────────────────────────────────────────┤
│  Layer 5: Resilience (NEW)                          │
│  - Automatic backend fallback                      │
│  - Retry logic with exponential backoff            │
│  - Stealth patch verification                      │
└─────────────────────────────────────────────────────┘
```

## Bug Fixes & Improvements (v2.0)

### Critical Bug Fixes
- **Fixed cookie handling**: undetected-chromedriver returns list from `get_cookies()`, now properly converted to dict format
- **Fixed type safety**: Added `Optional[str]` annotations where None is valid
- **Fixed security vulnerability**: Removed `shell=True` from task_runner (now defaults to `shell=False`)

### Anti-Detection Enhancements
- **WebGL/Canvas fingerprint protection**: Added subtle noise to prevent fingerprinting
- **Plugin spoofing**: Simulates realistic Chrome plugin list
- **Viewport randomization**: Random window sizes (1366x768 to 1920x1080)
- **User-Agent rotation**: Randomizes Chrome version (118-122) and OS
- **Human-like delays**: 100-500ms random delays between actions
- **Chrome runtime simulation**: Complete chrome.app and chrome.runtime objects
- **Hardware spoofing**: deviceMemory=8GB, hardwareConcurrency=8 cores

### New Features
- **Automatic backend fallback**: If DrissionPage fails, automatically tries undetected-chromedriver (and vice versa)
- **Stealth verification**: `--verify-stealth` flag to test if patches are working
- **Browser path override**: `--browser-path` to specify custom Chrome location
- **Comprehensive test suite**: `python scripts/test_stealth.py` to verify all fixes

### Files Added/Modified
- **NEW**: `Dockerfile.agent` - Pre-configured agent environment
- **NEW**: `scripts/stealth_utils.py` - Shared stealth utilities and constants
- **UPDATED**: `scripts/stealth_session.py` - Bug fixes + enhanced anti-detection
- **UPDATED**: `scripts/session_manager.py` - Type safety fixes
- **UPDATED**: `scripts/task_runner.py` - Security fix (shell=True removed)
- **UPDATED**: `scripts/solve_captcha.py` - Type safety fixes
- **UPDATED**: `requirements.txt` - Cleaned up dependencies
- **NEW**: `scripts/test_stealth.py` - Test suite for all improvements

## Usage (Agent Container - Pre-installed)

All dependencies installed. Just run the container and start using.

### Running Scripts

```bash
# Stealth browsing
python scripts/stealth_session.py --url https://example.com --headless

# With session persistence
python scripts/stealth_session.py --url https://example.com --session mysite --save

# Load saved session
python scripts/stealth_session.py --url https://example.com --session mysite --load --headless

# Verify stealth is working
python scripts/stealth_session.py --test-stealth --verify-stealth --headless
```

### Session Management

```bash
# List saved sessions
python scripts/session_manager.py list

# View session details
python scripts/session_manager.py show mysession

# Delete session
python scripts/session_manager.py delete mysession
```

### CAPTCHA Solving (requires API keys)

```bash
# Configure keys in ~/.openclaw/secrets/captcha.json first
python scripts/solve_captcha.py --type recaptcha2 --sitekey KEY --url https://example.com
```

### Cloudflare Bypass

```bash
# Test if site has CF protection
python scripts/cf_bypass.py https://example.com --test

# Bypass CF
python scripts/cf_bypass.py https://example.com --method drission
```

## Configuration (Optional)

### CAPTCHA API Keys

Store in `~/.openclaw/secrets/captcha.json`:
```json
{
  "2captcha": "YOUR_2CAPTCHA_KEY",
  "anticaptcha": "YOUR_ANTICAPTCHA_KEY",
  "capsolver": "YOUR_CAPSOLVER_KEY"
}
```

### Proxy Configuration

Store in `~/.openclaw/secrets/proxies.json`:
```json
{
  "rotating": "http://{USERNAME}:{PASSWORD}@{PROXY_HOST}:{PORT}",
  "residential": ["socks5://{USERNAME}:{PASSWORD}@{RESIDENTIAL_PROXY_1}:{PORT}", "socks5://{USERNAME}:{PASSWORD}@{RESIDENTIAL_PROXY_2}:{PORT}"],
  "datacenter": "http://{USERNAME}:{PASSWORD}@{DATACENTER_PROXY}:{PORT}"
}
```

---

---

## Alternative: Standard Docker Setup

For multi-container orchestration or VNC access:

```bash
# Using Docker Compose
docker compose up -d                    # Headless
docker compose --profile vnc up -d      # With VNC on port 5900

# Or run standalone container
docker run -d -v $(pwd)/sessions:/sessions stealth-browser:latest --test
```

See [references/install.md](references/install.md) for full Docker setup details.

---

## Quick Reference

### Verify Everything Works

```bash
test-stealth                    # Run all tests
python scripts/stealth_session.py --test-stealth --verify-stealth
```

### Common Commands

```bash
# Test anti-detection
python scripts/stealth_session.py --test-stealth --verify-stealth

# Browse with stealth
python scripts/stealth_session.py --url https://example.com --headless

# Save session after login
python scripts/stealth_session.py --url https://site.com/login --session site --save --headed

# Use saved session
python scripts/stealth_session.py --url https://site.com/dashboard --session site --load --headless

# Bypass Cloudflare
python scripts/cf_bypass.py https://example.com --method drission

# List sessions
python scripts/session_manager.py list

# Check proxy
python scripts/proxy_rotate.py test http://proxy:8080
```

## Core Operations

### Python API Usage

```python
from stealth_session import get_drissionpage
from stealth_utils import random_user_agent

# Initialize with stealth
page = get_drissionpage(
    headless=True,
    user_agent=random_user_agent(),
    proxy="http://proxy:8080"
)

# Navigate
page.get("https://example.com")

# Save session
from session_manager import SessionManager
sm = SessionManager("mysite")
sm.import_from_browser(page)
```

### CAPTCHA Solving

```python
from solve_captcha import solve_recaptcha_v2

token = solve_recaptcha_v2(
    site_key="6Ld...",
    page_url="https://example.com",
    provider="2captcha"  # or "anticaptcha", "capsolver"
)
```

### Cloudflare Bypass

```python
from cf_bypass import bypass_cloudflare_drission

result = bypass_cloudflare_drission(
    url="https://example.com",
    headless=True,
    timeout=30
)
# Returns: {cookies, user_agent, content, success}
```

For stubborn Cloudflare sites, use FlareSolverr:

```bash
# Start FlareSolverr
docker run -d --name flaresolverr -p 8191:8191 ghcr.io/flaresolverr/flaresolverr

# Request clearance
curl -X POST http://localhost:8191/v1 \
  -H "Content-Type: application/json" \
  -d '{"cmd":"request.get","url":"{CF_PROTECTED_URL}","maxTimeout":60000}'
```

### Session Persistence

Sessions stored in `/workspace/sessions/` (or `~/.openclaw/browser-sessions/`):

```python
from session_manager import SessionManager

# Save current session
sm = SessionManager("mysite")
sm.import_from_browser(page)  # From DrissionPage

# Load session
sm.apply_to_browser(page)
```

**CLI:**
```bash
python scripts/session_manager.py list          # List sessions
python scripts/session_manager.py show mysite   # View details
python scripts/session_manager.py delete mysite # Remove
```

## Optional Configuration

**CAPTCHA API Keys** - Add to `~/.openclaw/secrets/captcha.json`:
```json
{
  "2captcha": "YOUR_KEY",
  "anticaptcha": "YOUR_KEY", 
  "capsolver": "YOUR_KEY"
}
```

**Proxy Configuration** - Add to `~/.openclaw/secrets/proxies.json`:
```json
{
  "rotating": "http://user:pass@proxy:8080",
  "residential": ["socks5://...", "socks5://..."]
}
```

Get API keys:
- 2Captcha: https://2captcha.com
- Anti-Captcha: https://anti-captcha.com
- CapSolver: https://capsolver.com

## Files Structure

```
stealth-browser/
├── Dockerfile.agent              # Pre-configured agent environment
├── SKILL.md                      # This documentation
├── requirements.txt              # Python dependencies
├── scripts/
│   ├── stealth_session.py        # Main stealth browser
│   ├── stealth_utils.py          # Shared utilities & patches
│   ├── test_stealth.py           # Test suite
│   ├── solve_captcha.py          # CAPTCHA solving
│   ├── session_manager.py        # Session persistence
│   ├── proxy_rotate.py           # Proxy rotation
│   ├── cf_bypass.py              # Cloudflare bypass
│   ├── task_runner.py            # Task management
│   ├── docker-entrypoint.sh      # Container entrypoint
│   ├── login_session.py          # Login utilities
│   └── smart_login.py            # Smart login helper
└── references/
    └── install.md                # Docker installation guide
```

## Testing Anti-Detection

### Quick Tests

```bash
# Run these to verify stealth is working:
python scripts/stealth_session.py --url "https://bot.sannysoft.com"
python scripts/stealth_session.py --url "https://nowsecure.nl"
python scripts/stealth_session.py --url "https://arh.antoinevastel.com/bots/areyouheadless"
python scripts/stealth_session.py --url "https://pixelscan.net"
```

### Comprehensive Test Suite (NEW)

```bash
# Run all tests to verify fixes and enhancements
python scripts/test_stealth.py

# Tests include:
# ✓ Stealth JS syntax validation
# ✓ Viewport randomization
# ✓ User-Agent randomization
# ✓ Human-like delays
# ✓ Session manager type fixes
# ✓ Task runner security fix
# ✓ CAPTCHA solver types
# ✓ Import verification
```

### Verify Stealth Patches

```bash
# Check if stealth patches are working correctly
python scripts/stealth_session.py --url "https://bot.sannysoft.com" --verify-stealth --headless

# This will output:
# ✓ All stealth checks passed
#   - webdriver_hidden: True
#   - plugins_present: True
#   - chrome_object: True
#   - webgl_spoofed: True
```

## Best Practices

1. **Always use headless: 'new'** not `headless: true` (less detectable)
2. **Rotate User-Agents** matching browser version - use `random_user_agent()`
3. **Add random delays** between actions - use `human_like_delay()`
4. **Use residential proxies** for sensitive targets
5. **Save sessions** after successful login
6. **Test on https://bot.sannysoft.com** before production use
7. **Enable stealth verification** (`--verify-stealth`) for critical automation
8. **Use automatic fallback** (`--fallback`) for resilience
9. **Randomize viewport** - `random_viewport_size()` prevents fingerprinting
10. **Run test suite** (`python scripts/test_stealth.py`) after any modifications

# Headed Mode (Visible Browser)

For sites requiring manual login or CAPTCHA solving.

> **⚠️ Requires GUI:** Headed mode only works on systems with a display (desktop/laptop). On headless servers/VPS without X11/Wayland, use `--headless` mode only or tunnel the browser via SSH X11 forwarding.

## Login Workflow

```bash
# 1. Open visible browser
python scripts/stealth_session.py -u "https://site.com/login" -s sitename --headed

# 2. User logs in manually

# 3. Save session
python scripts/stealth_session.py -u "https://site.com" -s sitename --headed --save

# 4. Future: headless reuse
python scripts/stealth_session.py -u "https://site.com" -s sitename --load
```

## Smart Login (Auto-fallback)

```bash
python scripts/smart_login.py -u "https://site.com/login" -s sitename -a "user" -p "pass"
```

Tries headless first, switches to headed if CAPTCHA detected.

## Session Files

```python
# Load manually
from DrissionPage import ChromiumPage
page = ChromiumPage()
page.cookies.load("~/.openclaw/browser-sessions/sitename.json")
page.get("https://site.com")  # Already logged in
```

## Headed vs Headless

| Mode | Use When | Command |
|------|----------|---------|
| Headless | Automation, known flows | `--headless` (default) |
| Headed | First login, CAPTCHA, debugging | `--headed` |

## Debugging

```bash
# Watch automation
python scripts/stealth_session.py -u "{URL}" --headed --save

# Check saved sessions
ls ~/.openclaw/browser-sessions/
cat ~/.openclaw/browser-sessions/attempts.json
```

# -*- coding: utf-8 -*-
"""
Smart Login Script - Try headless first, show window on failure
Supports resume from breakpoint and error recovery
"""
from DrissionPage import ChromiumPage, ChromiumOptions
import time
import json
import sys
from pathlib import Path
from datetime import datetime

from stealth_utils import (
    random_user_agent, random_viewport_size, inject_stealth_js,
    human_like_delay, simulate_human_typing
)

SESSIONS_DIR = Path.home() / '.openclaw' / 'browser-sessions'
ATTEMPTS_LOG = Path.home() / '.openclaw' / 'browser-sessions' / 'attempts.json'


def log_attempt(url, success, method, notes=''):
    """Log attempted login to history file"""
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
    attempts = []
    if ATTEMPTS_LOG.exists():
        attempts = json.loads(ATTEMPTS_LOG.read_text())

    attempts.append({
        'url': url,
        'success': success,
        'method': method,  # headless / headed
        'notes': notes,
        'timestamp': time.time()
    })
    ATTEMPTS_LOG.write_text(json.dumps(attempts, indent=2, ensure_ascii=False))


def get_browser(headless=True):
    """Get stealth browser instance with anti-detection"""
    options = ChromiumOptions()
    if headless:
        options.headless()

    width, height = random_viewport_size()
    options.set_argument('--disable-blink-features=AutomationControlled')
    options.set_argument('--disable-automation')
    options.set_argument('--no-sandbox')
    options.set_argument('--disable-dev-shm-usage')
    options.set_argument('--disable-infobars')
    options.set_argument('--disable-notifications')
    options.set_argument('--disable-popup-blocking')
    options.set_argument('--ignore-certificate-errors')
    options.set_argument(f'--window-size={width},{height}')
    options.set_user_agent(random_user_agent())

    page = ChromiumPage(options)
    inject_stealth_js(page, backend='drission')
    return page


def save_session(page, name):
    """Save browser session (cookies + metadata)"""
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
    session_data = {
        'name': name,
        'url': page.url,
        'title': page.title,
        'cookies': dict(page.cookies()),  # Convert using dict()
        'timestamp': time.time()
    }
    path = SESSIONS_DIR / f'{name}.json'
    path.write_text(json.dumps(session_data, indent=2, ensure_ascii=False))
    print(f'Session saved: {path}')
    return path


def load_session(page, name):
    """Load saved session cookies into browser"""
    path = SESSIONS_DIR / f'{name}.json'
    if not path.exists():
        return False
    data = json.loads(path.read_text())
    for k, v in data.get('cookies', {}).items():
        try:
            page.set.cookies({k: v})
        except:
            pass
    return True


def smart_login(url, session_name, account=None, password=None):
    """
    Smart login - Try headless first, show window on failure

    Strategy:
      1. Try loading existing session (headless)
      2. Try auto-login with credentials (headless)
      3. Open visible browser for manual login (headed fallback)
    """
    print(f'=== Login to {url} ===')

    # Step 1: Try loading existing session silently
    print('1. Trying to load existing session silently...')
    page = get_browser(headless=True)
    try:
        page.get(url)
        human_like_delay(1000, 2000)

        if load_session(page, session_name):
            page.refresh()
            human_like_delay(2000, 3000)
            # Check if login successful (simple check: not on login page)
            if 'login' not in page.url.lower() and 'passport' not in page.url.lower():
                print('Existing session valid, login successful!')
                log_attempt(url, True, 'headless', 'session_reuse')
                return page

        print('No valid session found')
    except Exception as e:
        print(f'Silent attempt failed: {e}')
    finally:
        page.quit()

    # Step 2: If account and password provided, try silent auto-login
    if account and password:
        print('2. Trying silent auto-login...')
        page = get_browser(headless=True)
        try:
            page.get(url)
            human_like_delay(2000, 3000)

            # Find input fields
            inputs = page.eles('tag:input')
            text_input = None
            pwd_input = None
            for inp in inputs:
                t = inp.attr('type') or ''
                if t == 'text' or t == 'tel' or t == 'email':
                    if not text_input:
                        text_input = inp
                if t == 'password':
                    pwd_input = inp

            if text_input and pwd_input:
                text_input.clear()
                simulate_human_typing(text_input, account, backend='drission')
                human_like_delay(200, 400)
                pwd_input.clear()
                simulate_human_typing(pwd_input, password, backend='drission')
                human_like_delay(200, 400)

                # Find login button and click
                btn = page.ele('tag:button') or page.ele('.btn') or page.ele('[type=submit]')
                if btn:
                    try:
                        page.run_js('arguments[0].click()', btn)
                    except:
                        btn.click()

                human_like_delay(3000, 5000)

                # Check if successful
                if 'login' not in page.url.lower() and 'passport' not in page.url.lower():
                    print('Silent login successful!')
                    save_session(page, session_name)
                    log_attempt(url, True, 'headless', 'auto_login')
                    return page
                else:
                    print('May need CAPTCHA, switching to visible mode')
        except Exception as e:
            print(f'Silent login failed: {e}')
        finally:
            page.quit()

    # Step 3: Show window for manual operation (headed fallback)
    print('3. Opening browser window, please login manually...')
    page = get_browser(headless=False)
    try:
        page.get(url)

        # If account and password provided, fill them in first
        if account and password:
            human_like_delay(2000, 3000)
            inputs = page.eles('tag:input')
            for inp in inputs:
                t = inp.attr('type') or ''
                if t in ('text', 'tel', 'email'):
                    inp.clear()
                    simulate_human_typing(inp, account, backend='drission')
                elif t == 'password':
                    inp.clear()
                    simulate_human_typing(inp, password, backend='drission')

            # Click login button
            human_like_delay(300, 600)
            btns = page.eles('tag:button')
            for btn in btns:
                txt = btn.text.lower() if btn.text else ''
                if 'login' in txt or 'sign in' in txt:
                    try:
                        page.run_js('arguments[0].click()', btn)
                        print('Auto-clicked login button')
                    except:
                        pass
                    break

        # Wait for login to complete
        print('Waiting for login to complete... (auto-save after redirect detected)')
        original_url = page.url
        for i in range(120):  # Wait up to 2 minutes
            time.sleep(1)
            current = page.url
            if 'login' not in current.lower() and 'passport' not in current.lower():
                if current != original_url:
                    print('Login success detected!')
                    time.sleep(2)  # Wait for cookies to be written
                    break
            if i % 15 == 0 and i > 0:
                print(f'Waiting... {i} seconds')

        save_session(page, session_name)
        log_attempt(url, True, 'headed', 'manual_login')
        print('Login complete, session saved')
        return page

    except Exception as e:
        print(f'Error: {e}')
        log_attempt(url, False, 'headed', str(e))
        page.quit()
        return None


if __name__ == '__main__':
    import sys
    if len(sys.argv) < 3:
        print('Usage: python smart_login.py <url> <session_name> [account] [password]')
        sys.exit(1)

    url = sys.argv[1]
    name = sys.argv[2]
    account = sys.argv[3] if len(sys.argv) > 3 else None
    password = sys.argv[4] if len(sys.argv) > 4 else None

    page = smart_login(url, name, account, password)
    if page:
        print(f'Current page: {page.title}')
        print(f'URL: {page.url}')
        page.quit()

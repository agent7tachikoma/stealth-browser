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

SESSIONS_DIR = Path.home() / '.openclaw' / 'browser-sessions'
ATTEMPTS_LOG = Path.home() / '.openclaw' / 'browser-sessions' / 'attempts.json'

# Set output encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

def log_attempt(url, success, method, notes=''):
    """Log attempted websites"""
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
    """Get browser instance"""
    options = ChromiumOptions()
    if headless:
        options.headless()
    options.set_argument('--disable-blink-features=AutomationControlled')
    options.set_argument('--no-sandbox')
    options.set_argument('--disable-dev-shm-usage')
    options.set_user_agent(
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/120.0.0.0 Safari/537.36'
    )
    return ChromiumPage(options)

def save_session(page, name):
    """Save session"""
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
    """Load session"""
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
    """
    print(f'=== Login to {url} ===')
    
    # Step 1: Try loading existing session silently
    print('1. Trying to load existing session silently...')
    page = get_browser(headless=True)
    try:
        page.get(url)
        time.sleep(2)
        
        if load_session(page, session_name):
            page.refresh()
            time.sleep(3)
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
            time.sleep(3)
            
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
                text_input.input(account)
                time.sleep(0.3)
                pwd_input.clear()
                pwd_input.input(password)
                time.sleep(0.3)
                
                # Find login button and click
                btn = page.ele('tag:button') or page.ele('.btn') or page.ele('[type=submit]')
                if btn:
                    try:
                        page.run_js('arguments[0].click()', btn)
                    except:
                        btn.click()
                
                time.sleep(5)
                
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
    
    # Step 3: Show window for manual operation
    print('3. Opening browser window, please login manually...')
    page = get_browser(headless=False)
    try:
        page.get(url)
        
        # If account and password provided, fill them in first
        if account and password:
            time.sleep(3)
            inputs = page.eles('tag:input')
            for inp in inputs:
                t = inp.attr('type') or ''
                if t in ('text', 'tel', 'email'):
                    inp.clear()
                    inp.input(account)
                elif t == 'password':
                    inp.clear()
                    inp.input(password)
            
            # Click login button
            time.sleep(0.5)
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
        print(f'当前页面: {page.title}')
        print(f'URL: {page.url}')
        page.quit()

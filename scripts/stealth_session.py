#!/usr/bin/env python3
"""
Stealth Browser Session Manager - FIXED & ENHANCED
Supports undetected-chromedriver and DrissionPage backends with advanced anti-detection
"""

import argparse
import json
import sys
import time
import random
from pathlib import Path

# Import our stealth utilities
from stealth_utils import (
    STEALTH_JS, human_like_delay, random_viewport_size, 
    random_user_agent, inject_stealth_js, test_stealth_indicator
)

SESSIONS_DIR = Path.home() / ".openclaw" / "browser-sessions"
SECRETS_DIR = Path.home() / ".openclaw" / "secrets"


def get_drissionpage(headless=True, proxy=None, user_agent=None, browser_path=None):
    """Initialize DrissionPage with enhanced stealth options"""
    from DrissionPage import ChromiumPage, ChromiumOptions
    
    options = ChromiumOptions()
    
    if headless:
        options.headless()
    
    # Set browser path if provided
    if browser_path:
        options.set_browser_path(browser_path)
    
    # Anti-detection flags - comprehensive
    options.set_argument('--disable-blink-features=AutomationControlled')
    options.set_argument('--disable-dev-shm-usage')
    options.set_argument('--no-sandbox')
    options.set_argument('--disable-infobars')
    options.set_argument('--disable-extensions')
    options.set_argument('--disable-gpu')
    options.set_argument('--lang=en-US')
    options.set_argument('--disable-features=IsolateOrigins,site-per-process')
    options.set_argument('--disable-web-security')
    options.set_argument('--allow-running-insecure-content')
    options.set_argument('--disable-notifications')
    options.set_argument('--disable-popup-blocking')
    options.set_argument('--disable-save-password-bubble')
    options.set_argument('--disable-single-click-autofill')
    options.set_argument('--ignore-certificate-errors')
    options.set_argument('--disable-blink-features=AutomationControlled')
    options.set_argument('--disable-automation')
    
    # Window size - randomize slightly for fingerprint diversity
    width, height = random_viewport_size()
    options.set_argument(f'--window-size={width},{height}')
    options.set_argument(f'--viewport-size={width},{height}')
    
    if user_agent:
        options.set_user_agent(user_agent)
    else:
        options.set_user_agent(random_user_agent())
    
    if proxy:
        options.set_proxy(proxy)
    
    page = ChromiumPage(options)
    
    # Inject stealth JS
    inject_stealth_js(page, backend='drission')
    
    return page


def get_undetected_chrome(headless=True, proxy=None, user_agent=None, browser_path=None):
    """Initialize undetected-chromedriver with enhanced options"""
    import undetected_chromedriver as uc
    
    options = uc.ChromeOptions()
    
    if headless:
        options.add_argument('--headless=new')
    
    # Comprehensive anti-detection flags
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-infobars')
    options.add_argument('--disable-extensions')
    options.add_argument('--disable-gpu')
    options.add_argument('--lang=en-US')
    options.add_argument('--disable-features=IsolateOrigins,site-per-process')
    options.add_argument('--disable-notifications')
    options.add_argument('--disable-popup-blocking')
    options.add_argument('--ignore-certificate-errors')
    options.add_argument('--disable-automation')
    
    # Window size randomization
    width, height = random_viewport_size()
    options.add_argument(f'--window-size={width},{height}')
    
    if user_agent:
        options.add_argument(f'--user-agent={user_agent}')
    else:
        options.add_argument(f'--user-agent={random_user_agent()}')
    
    if proxy:
        options.add_argument(f'--proxy-server={proxy}')
    
    # Use newer uc version options
    driver_kwargs = {
        'options': options,
    }
    
    # Add browser path if provided
    if browser_path:
        driver_kwargs['browser_executable_path'] = browser_path
    
    driver = uc.Chrome(**driver_kwargs)
    
    # Inject stealth JS
    inject_stealth_js(driver, backend='undetected')
    
    return driver


def save_session(driver_or_page, session_name, backend='drission'):
    """
    Save cookies and localStorage for session persistence - FIXED
    
    Bug fix: undetected-chromedriver returns list from get_cookies(),
    not dict. Need to convert to dict format for consistency.
    """
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
    session_path = SESSIONS_DIR / f"{session_name}.json"
    
    session_data = {
        "cookies": {},
        "localStorage": {},
        "backend": backend,
        "timestamp": time.time()
    }
    
    if backend == 'drission':
        try:
            session_data["cookies"] = driver_or_page.cookies.as_dict()
        except Exception as e:
            print(f"Warning: Could not save cookies: {e}", file=sys.stderr)
        try:
            ls = driver_or_page.run_js("return JSON.stringify(localStorage);")
            session_data["localStorage"] = json.loads(ls) if ls else {}
        except:
            pass
    else:  # selenium/undetected
        try:
            # BUG FIX: undetected-chromedriver returns list, convert to dict
            cookies_list = driver_or_page.get_cookies()
            cookies_dict = {}
            for cookie in cookies_list:
                cookies_dict[cookie['name']] = {
                    'value': cookie['value'],
                    'domain': cookie.get('domain', ''),
                    'path': cookie.get('path', '/'),
                    'secure': cookie.get('secure', False),
                    'httpOnly': cookie.get('httpOnly', False),
                    'expiry': cookie.get('expiry')
                }
            session_data["cookies"] = cookies_dict
        except Exception as e:
            print(f"Warning: Could not save cookies: {e}", file=sys.stderr)
        try:
            ls = driver_or_page.execute_script("return JSON.stringify(localStorage);")
            session_data["localStorage"] = json.loads(ls) if ls else {}
        except:
            pass
    
    session_path.write_text(json.dumps(session_data, indent=2))
    print(f"Session saved: {session_path}")
    return session_path


def load_session(driver_or_page, session_name, backend='drission'):
    """Load cookies and localStorage from saved session"""
    session_path = SESSIONS_DIR / f"{session_name}.json"
    
    if not session_path.exists():
        print(f"No session found: {session_name}")
        return False
    
    try:
        session_data = json.loads(session_path.read_text())
    except json.JSONDecodeError as e:
        print(f"Error: Invalid session file: {e}")
        return False
    
    if backend == 'drission':
        for name, value in session_data.get("cookies", {}).items():
            try:
                if isinstance(value, dict):
                    driver_or_page.cookies.set({name: value.get('value', '')})
                else:
                    driver_or_page.cookies.set({name: value})
            except Exception as e:
                print(f"Warning: Could not set cookie {name}: {e}", file=sys.stderr)
        
        ls_data = session_data.get("localStorage", {})
        if ls_data:
            for k, v in ls_data.items():
                try:
                    v_escaped = json.dumps(v) if not isinstance(v, str) else f'"{v}"'
                    driver_or_page.run_js(f"localStorage.setItem('{k}', {v_escaped});")
                except:
                    pass
    else:  # selenium/undetected
        for name, cookie_data in session_data.get("cookies", {}).items():
            try:
                if isinstance(cookie_data, dict):
                    cookie_dict = {
                        'name': name,
                        'value': cookie_data.get('value', ''),
                        'domain': cookie_data.get('domain'),
                        'path': cookie_data.get('path', '/'),
                        'secure': cookie_data.get('secure', False),
                        'httpOnly': cookie_data.get('httpOnly', False)
                    }
                    # Remove None values for selenium
                    cookie_dict = {k: v for k, v in cookie_dict.items() if v is not None}
                    driver_or_page.add_cookie(cookie_dict)
                else:
                    driver_or_page.add_cookie({'name': name, 'value': str(cookie_data)})
            except Exception as e:
                print(f"Warning: Could not set cookie {name}: {e}", file=sys.stderr)
        
        ls_data = session_data.get("localStorage", {})
        if ls_data:
            for k, v in ls_data.items():
                try:
                    v_escaped = json.dumps(v) if not isinstance(v, str) else f'"{v}"'
                    driver_or_page.execute_script(f"localStorage.setItem('{k}', {v_escaped});")
                except:
                    pass
    
    print(f"Session loaded: {session_name}")
    return True


def get_proxy():
    """Get proxy from configuration"""
    proxy_file = SECRETS_DIR / "proxies.json"
    if proxy_file.exists():
        config = json.loads(proxy_file.read_text())
        proxies = config.get("residential", [])
        if proxies:
            return random.choice(proxies)
        return config.get("rotating")
    return None


def main():
    parser = argparse.ArgumentParser(description='Stealth Browser Session')
    parser.add_argument('--url', '-u', help='URL to open')
    parser.add_argument('--session', '-s', help='Session name for persistence')
    parser.add_argument('--backend', '-b', choices=['drission', 'undetected'], 
                        default='drission', help='Browser backend')
    parser.add_argument('--headless', action='store_true', default=True,
                        help='Run headless (default: True)')
    parser.add_argument('--headed', action='store_true', 
                        help='Show browser window')
    parser.add_argument('--proxy', '-p', help='Proxy URL')
    parser.add_argument('--rotate-proxy', action='store_true',
                        help='Use rotating proxy from config')
    parser.add_argument('--save', action='store_true', 
                        help='Save session after operation')
    parser.add_argument('--load', action='store_true',
                        help='Load existing session')
    parser.add_argument('--screenshot', help='Take screenshot to path')
    parser.add_argument('--wait', type=int, default=5,
                        help='Wait seconds after page load')
    parser.add_argument('--test-stealth', action='store_true',
                        help='Test anti-detection on bot.sannysoft.com')
    parser.add_argument('--browser-path', help='Path to Chrome/Chromium executable')
    parser.add_argument('--verify-stealth', action='store_true',
                        help='Verify stealth patches are working')
    parser.add_argument('--fallback', action='store_true', default=True,
                        help='Auto-fallback to other backend on failure (default: True)')
    
    args = parser.parse_args()
    
    headless = not args.headed
    proxy = args.proxy
    
    if args.rotate_proxy:
        proxy = get_proxy()
        if proxy:
            print(f"Using proxy: {proxy[:30]}...")
    
    # Initialize browser with fallback support
    browser = None
    backend = args.backend
    
    try:
        if backend == 'drission':
            browser = get_drissionpage(
                headless=headless, 
                proxy=proxy, 
                browser_path=args.browser_path
            )
        else:
            browser = get_undetected_chrome(
                headless=headless, 
                proxy=proxy,
                browser_path=args.browser_path
            )
    except Exception as e:
        print(f"Failed to initialize {backend}: {e}", file=sys.stderr)
        
        if args.fallback:
            # Try fallback to other backend
            fallback = 'undetected' if backend == 'drission' else 'drission'
            print(f"Trying fallback backend: {fallback}")
            try:
                if fallback == 'drission':
                    browser = get_drissionpage(headless=headless, proxy=proxy, browser_path=args.browser_path)
                else:
                    browser = get_undetected_chrome(headless=headless, proxy=proxy, browser_path=args.browser_path)
                backend = fallback
                print(f"Fallback to {fallback} successful")
            except Exception as e2:
                print(f"Fallback also failed: {e2}", file=sys.stderr)
                return 1
        else:
            return 1
    
    try:
        # Load session if requested
        if args.load and args.session:
            # Navigate to domain first
            if args.url:
                if backend == 'drission':
                    browser.get(args.url)
                else:
                    browser.get(args.url)
            load_session(browser, args.session, backend)
            # Refresh to apply cookies
            if backend == 'drission':
                browser.refresh()
            else:
                browser.refresh()
        
        # Navigate
        url = args.url
        if args.test_stealth:
            url = "https://bot.sannysoft.com"
        
        if url:
            print(f"Opening: {url}")
            human_like_delay(200, 400)  # Pre-navigation delay
            
            if backend == 'drission':
                browser.get(url)
                browser.wait.doc_loaded()
            else:
                browser.get(url)
            
            human_like_delay()  # Post-navigation delay
            time.sleep(args.wait)
        
        # Verify stealth if requested
        if args.verify_stealth:
            print("\nVerifying stealth patches...")
            stealth_status = test_stealth_indicator(browser, backend)
            if stealth_status.get('all_good'):
                print("✓ All stealth checks passed")
            else:
                print("⚠ Some stealth checks failed:")
                for check, passed in stealth_status.items():
                    if check != 'all_good' and not passed:
                        print(f"  ✗ {check}")
        
        # Screenshot
        if args.screenshot:
            if backend == 'drission':
                browser.get_screenshot(args.screenshot)
            else:
                browser.save_screenshot(args.screenshot)
            print(f"Screenshot saved: {args.screenshot}")
        
        # Save session if requested
        if args.save and args.session:
            save_session(browser, args.session, backend)
        
        # Print current URL and title
        if backend == 'drission':
            print(f"Title: {browser.title}")
            print(f"URL: {browser.url}")
        else:
            print(f"Title: {browser.title}")
            print(f"URL: {browser.current_url}")
        
        return 0
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
        
    finally:
        try:
            if backend == 'drission':
                browser.quit()
            else:
                browser.quit()
        except:
            pass


if __name__ == "__main__":
    sys.exit(main())

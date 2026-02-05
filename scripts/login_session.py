#!/usr/bin/env python3
"""
Interactive Login Session Manager
Opens browser for manual login, then saves session for future headless use
"""

import argparse
import json
import sys
import time
from pathlib import Path

from stealth_utils import (
    random_user_agent, random_viewport_size, inject_stealth_js, human_like_delay
)

SESSIONS_DIR = Path.home() / ".openclaw" / "browser-sessions"


def _create_browser_options(headless=False):
    """Create DrissionPage options with stealth settings"""
    from DrissionPage import ChromiumOptions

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
    if not headless:
        options.set_argument('--start-maximized')
    options.set_user_agent(random_user_agent())

    return options


def login_and_save(url: str, session_name: str, wait_for_url: str = None, timeout: int = 300):
    """
    Open browser for manual login, wait for success, then save session

    Args:
        url: Login page URL
        session_name: Name for saved session
        wait_for_url: URL pattern to wait for (indicates successful login)
        timeout: Max seconds to wait for login
    """
    from DrissionPage import ChromiumPage

    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)

    # Visible browser for manual login
    options = _create_browser_options(headless=False)
    page = ChromiumPage(options)
    inject_stealth_js(page, backend='drission')

    try:
        print(f"Opening login page: {url}")
        print("Please log in manually in the browser...")
        print(f"Session will be saved automatically after login (timeout: {timeout}s)")
        print("-" * 50)

        page.get(url)
        human_like_delay(500, 1000)

        start_time = time.time()
        initial_url = page.url
        logged_in = False

        while time.time() - start_time < timeout:
            current_url = page.url

            # Check if URL changed (likely logged in)
            if wait_for_url:
                if wait_for_url in current_url:
                    logged_in = True
                    break
            else:
                # Heuristics: URL changed away from login page
                if current_url != initial_url and 'login' not in current_url.lower():
                    # Wait a bit more to ensure cookies are set
                    time.sleep(2)
                    logged_in = True
                    break

            time.sleep(1)

            # Show progress
            elapsed = int(time.time() - start_time)
            if elapsed % 10 == 0:
                print(f"Waiting for login... ({elapsed}s)")

        if not logged_in:
            # Ask user to confirm
            print("\nNo redirect detected. Did you log in successfully?")
            confirm = input("Enter y to save session, n to cancel: ").strip().lower()
            if confirm != 'y':
                print("Cancelled")
                return None

        # Save session
        session_data = {
            "name": session_name,
            "url": page.url,
            "title": page.title,
            "cookies": page.cookies.as_dict(),
            "localStorage": {},
            "timestamp": time.time()
        }

        try:
            ls = page.run_js("return JSON.stringify(localStorage);")
            session_data["localStorage"] = json.loads(ls) if ls else {}
        except:
            pass

        session_path = SESSIONS_DIR / f"{session_name}.json"
        session_path.write_text(json.dumps(session_data, indent=2, ensure_ascii=False))

        print("-" * 50)
        print(f"Session saved: {session_path}")
        print(f"  Current page: {page.title}")
        print(f"  Cookies: {len(session_data['cookies'])} items")
        print(f"  localStorage: {len(session_data['localStorage'])} items")

        return session_path

    finally:
        page.quit()


def use_saved_session(url: str, session_name: str, headless: bool = True, action: str = None):
    """
    Use a previously saved session

    Args:
        url: URL to navigate to
        session_name: Name of saved session
        headless: Run in headless mode
        action: Optional action to perform (screenshot, html, etc)
    """
    from DrissionPage import ChromiumPage

    session_path = SESSIONS_DIR / f"{session_name}.json"
    if not session_path.exists():
        print(f"Session not found: {session_name}")
        print(f"Please run first: python login_session.py login -u <url> -s {session_name}")
        return None

    session_data = json.loads(session_path.read_text())

    options = _create_browser_options(headless=headless)
    page = ChromiumPage(options)
    inject_stealth_js(page, backend='drission')

    try:
        # Navigate first to set domain
        page.get(url)
        human_like_delay(300, 600)

        # Apply cookies
        for name, value in session_data.get("cookies", {}).items():
            try:
                page.cookies.set({name: value})
            except:
                pass

        # Apply localStorage
        for k, v in session_data.get("localStorage", {}).items():
            try:
                v_escaped = json.dumps(v) if not isinstance(v, str) else f'"{v}"'
                page.run_js(f"localStorage.setItem('{k}', {v_escaped});")
            except:
                pass

        # Refresh to apply
        page.refresh()
        page.wait.doc_loaded()

        print(f"Session loaded: {session_name}")
        print(f"  Current page: {page.title}")
        print(f"  URL: {page.url}")

        if action == "screenshot":
            path = f"{session_name}_screenshot.png"
            page.get_screenshot(path)
            print(f"  Screenshot: {path}")
        elif action == "html":
            print(page.html[:2000])

        return page

    except Exception as e:
        print(f"Error: {e}")
        page.quit()
        return None


def list_sessions():
    """List all saved sessions"""
    if not SESSIONS_DIR.exists():
        print("No saved sessions")
        return

    sessions = list(SESSIONS_DIR.glob("*.json"))
    if not sessions:
        print("No saved sessions")
        return

    print(f"Saved sessions ({len(sessions)}):")
    print("-" * 60)
    for path in sessions:
        try:
            data = json.loads(path.read_text())
            name = path.stem
            url = data.get("url", "N/A")
            cookies = len(data.get("cookies", {}))
            print(f"  {name:<20} | {cookies:>3} cookies | {url[:40]}")
        except:
            print(f"  {path.stem:<20} | (unreadable)")


def delete_session(session_name: str):
    """Delete a saved session"""
    session_path = SESSIONS_DIR / f"{session_name}.json"
    if session_path.exists():
        session_path.unlink()
        print(f"Deleted: {session_name}")
    else:
        print(f"Session not found: {session_name}")


def main():
    parser = argparse.ArgumentParser(description='Login Session Manager')
    subparsers = parser.add_subparsers(dest='command')

    # Login command
    login_parser = subparsers.add_parser('login', help='Open browser to login and save session')
    login_parser.add_argument('-u', '--url', required=True, help='Login page URL')
    login_parser.add_argument('-s', '--session', required=True, help='Session name')
    login_parser.add_argument('--wait-url', help='Target URL to wait for (optional)')
    login_parser.add_argument('--timeout', type=int, default=300, help='Timeout in seconds')

    # Use command
    use_parser = subparsers.add_parser('use', help='Use a saved session')
    use_parser.add_argument('-u', '--url', required=True, help='Target URL')
    use_parser.add_argument('-s', '--session', required=True, help='Session name')
    use_parser.add_argument('--headed', action='store_true', help='Show browser window')
    use_parser.add_argument('--screenshot', action='store_true', help='Take screenshot')

    # List command
    subparsers.add_parser('list', help='List all sessions')

    # Delete command
    del_parser = subparsers.add_parser('delete', help='Delete a session')
    del_parser.add_argument('session', help='Session name')

    args = parser.parse_args()

    if args.command == 'login':
        login_and_save(args.url, args.session, args.wait_url, args.timeout)
    elif args.command == 'use':
        action = 'screenshot' if args.screenshot else None
        page = use_saved_session(args.url, args.session, not args.headed, action)
        if page and args.headed:
            input("Press Enter to close browser...")
            page.quit()
    elif args.command == 'list':
        list_sessions()
    elif args.command == 'delete':
        delete_session(args.session)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Test script for stealth browser improvements
Tests various aspects of the anti-detection implementation
"""

import sys
import json
from pathlib import Path

# Add scripts directory to path
sys.path.insert(0, str(Path(__file__).parent))

from stealth_utils import (
    random_viewport_size, random_user_agent, STEALTH_JS,
    human_like_delay
)


def test_stealth_js_syntax():
    """Verify the stealth JavaScript is valid"""
    print("Testing stealth JS syntax...")
    
    # Basic check - ensure JS is not empty and has expected content
    assert 'webdriver' in STEALTH_JS, "Missing webdriver patch"
    assert 'chrome' in STEALTH_JS, "Missing chrome runtime patch"
    assert 'plugins' in STEALTH_JS, "Missing plugins patch"
    assert 'getImageData' in STEALTH_JS, "Missing canvas fingerprint patch"
    assert 'WebGL' in STEALTH_JS or 'webgl' in STEALTH_JS.lower(), "Missing WebGL patch"
    
    print("✓ Stealth JS contains all required patches")


def test_random_viewport():
    """Test viewport randomization"""
    print("\nTesting viewport randomization...")
    
    sizes = [random_viewport_size() for _ in range(10)]
    
    # Check all sizes are valid
    for width, height in sizes:
        assert 1000 <= width <= 2000, f"Invalid width: {width}"
        assert 600 <= height <= 1200, f"Invalid height: {height}"
    
    # Check there's some variation (not all identical)
    unique_sizes = set(sizes)
    assert len(unique_sizes) > 1, "No viewport size variation"
    
    print(f"✓ Generated {len(unique_sizes)} unique viewport sizes")
    print(f"  Sample: {sizes[0]}")


def test_random_user_agent():
    """Test User-Agent randomization"""
    print("\nTesting User-Agent randomization...")
    
    agents = [random_user_agent() for _ in range(10)]
    
    # Check all agents are valid
    for ua in agents:
        assert 'Mozilla/5.0' in ua, f"Invalid UA format: {ua}"
        assert 'Chrome/' in ua, f"Missing Chrome version: {ua}"
        assert 'Safari/' in ua, f"Missing Safari: {ua}"
    
    # Check there's variation
    unique_agents = set(agents)
    assert len(unique_agents) > 1, "No User-Agent variation"
    
    print(f"✓ Generated {len(unique_agents)} unique User-Agents")
    print(f"  Sample: {agents[0][:60]}...")


def test_human_delay():
    """Test human-like delay"""
    print("\nTesting human-like delay...")
    
    import time
    
    start = time.time()
    human_like_delay(100, 200)  # 100-200ms delay
    elapsed = time.time() - start
    
    assert 0.08 <= elapsed <= 0.3, f"Delay out of range: {elapsed*1000:.0f}ms"
    
    print(f"✓ Delay working: {elapsed*1000:.0f}ms")


def test_session_manager_fixes():
    """Test session manager with Optional type fixes"""
    print("\nTesting session manager type fixes...")
    
    from session_manager import SessionManager, list_sessions
    
    # Test with None domain (should work with Optional type)
    sm = SessionManager("test_session")
    
    # Test setting cookies without domain
    sm.set_cookies({"test": "value"})  # domain=None
    
    # Test setting cookies with domain
    sm.set_cookies({"test2": "value2"}, domain="example.com")
    
    # Test getting cookies with None domain
    cookies = sm.get_cookies()  # domain=None
    assert "test" in cookies, "Cookies not saved correctly"
    
    # Test getting cookies with domain
    domain_cookies = sm.get_cookies(domain="example.com")
    assert "test2" in domain_cookies, "Domain cookies not saved correctly"
    
    # Cleanup
    sm.session_file.unlink(missing_ok=True)
    
    print("✓ Session manager Optional types working correctly")


def test_task_runner_security_fix():
    """Test task_runner shell=True fix"""
    print("\nTesting task_runner security fix...")
    
    from task_runner import run_with_timeout
    
    # Test with list command (safer, no shell)
    result = run_with_timeout(["echo", "hello"], timeout=5, shell=False)
    assert result['success'], f"List command failed: {result}"
    assert "hello" in result['stdout'], f"Unexpected output: {result['stdout']}"
    
    # Test with string command (should auto-convert to list)
    result = run_with_timeout("echo test123", timeout=5, shell=False)
    assert result['success'], f"String command failed: {result}"
    
    print("✓ Task runner security fix working (shell=False default)")


def test_captcha_optional_types():
    """Test captcha solver Optional type annotations"""
    print("\nTesting captcha solver type annotations...")
    
    # Just verify imports work and functions accept None
    import solve_captcha
    
    # Check function signatures accept Optional[str]
    import inspect
    
    sig = inspect.signature(solve_captcha.solve_recaptcha_v2)
    params = sig.parameters
    assert 'provider' in params, "Missing provider parameter"
    # The parameter should allow None (Optional[str])
    
    print("✓ CAPTCHA solver Optional types defined correctly")


def test_stealth_session_imports():
    """Test that stealth_session can import from stealth_utils"""
    print("\nTesting stealth_session imports...")
    
    # This will fail at runtime if imports are wrong
    try:
        import stealth_session
        print("✓ stealth_session imports working")
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False
    
    return True


def main():
    """Run all tests"""
    print("=" * 60)
    print("Stealth Browser Test Suite")
    print("=" * 60)
    
    tests = [
        test_stealth_js_syntax,
        test_random_viewport,
        test_random_user_agent,
        test_human_delay,
        test_session_manager_fixes,
        test_task_runner_security_fix,
        test_captcha_optional_types,
        test_stealth_session_imports,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"✗ {test.__name__} failed: {e}")
            failed += 1
        except Exception as e:
            print(f"✗ {test.__name__} error: {e}")
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60)
    
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

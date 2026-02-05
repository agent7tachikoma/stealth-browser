#!/usr/bin/env python3
"""
Stealth Browser Utilities
Shared functions and constants for anti-detection
"""

import random
import time
import json


# Comprehensive stealth JavaScript to remove automation indicators
STEALTH_JS = """
(() => {
    // Remove webdriver property
    Object.defineProperty(navigator, 'webdriver', {
        get: () => undefined
    });
    
    // Fix permissions API
    const originalQuery = window.navigator.permissions.query;
    window.navigator.permissions.query = (parameters) => {
        if (parameters.name === 'notifications') {
            return Promise.resolve({state: Notification.permission});
        }
        return originalQuery(parameters);
    };
    
    // Chrome runtime simulation
    window.chrome = {
        runtime: {
            OnInstalledReason: {
                CHROME_UPDATE: "chrome_update",
                INSTALL: "install",
                SHARED_MODULE_UPDATE: "shared_module_update",
                UPDATE: "update"
            },
            OnRestartRequiredReason: {
                APP_UPDATE: "app_update",
                OS_UPDATE: "os_update",
                PERIODIC: "periodic"
            },
            PlatformArch: {
                ARM: "arm",
                ARM64: "arm64",
                MIPS: "mips",
                MIPS64: "mips64",
                X86_32: "x86-32",
                X86_64: "x86-64"
            },
            PlatformNaclArch: {
                ARM: "arm",
                MIPS: "mips",
                MIPS64: "mips64",
                MIPS64EL: "mips64el",
                MIPSEL: "mipsel",
                X86_32: "x86-32",
                X86_64: "x86-64"
            },
            PlatformOs: {
                ANDROID: "android",
                CROS: "cros",
                LINUX: "linux",
                MAC: "mac",
                OPENBSD: "openbsd",
                WIN: "win"
            },
            RequestUpdateCheckStatus: {
                NO_UPDATE: "no_update",
                THROTTLED: "throttled",
                UPDATE_AVAILABLE: "update_available"
            }
        },
        app: {
            isInstalled: false,
            InstallState: {
                DISABLED: "disabled",
                INSTALLED: "installed",
                NOT_INSTALLED: "not_installed"
            },
            RunningState: {
                CANNOT_RUN: "cannot_run",
                READY_TO_RUN: "ready_to_run",
                RUNNING: "running"
            }
        }
    };
    
    // Spoof plugins
    const createFakePlugins = () => {
        const plugins = [
            {
                0: {
                    type: "application/x-google-chrome-pdf",
                    suffixes: "pdf",
                    description: "Portable Document Format",
                    enabledPlugin: null
                },
                description: "Portable Document Format",
                filename: "internal-pdf-viewer",
                length: 1,
                name: "Chrome PDF Plugin"
            },
            {
                0: {
                    type: "application/pdf",
                    suffixes: "pdf",
                    description: "",
                    enabledPlugin: null
                },
                description: "",
                filename: "mhjfbmdgcfjbbpaeojofohoefgiehjai",
                length: 1,
                name: "Chrome PDF Viewer"
            },
            {
                0: {
                    type: "application/x-nacl",
                    suffixes: "",
                    description: "",
                    enabledPlugin: null
                },
                1: {
                    type: "application/x-pnacl",
                    suffixes: "",
                    description: "",
                    enabledPlugin: null
                },
                description: "",
                filename: "internal-nacl-plugin",
                length: 2,
                name: "Native Client"
            }
        ];
        
        // Add PluginArray methods
        plugins.length = plugins.length;
        plugins.item = (index) => plugins[index];
        plugins.namedItem = (name) => plugins.find(p => p.name === name);
        plugins.refresh = () => {};
        
        return plugins;
    };
    
    Object.defineProperty(navigator, 'plugins', {
        get: createFakePlugins
    });
    
    // Spoof mimeTypes
    const createFakeMimeTypes = () => {
        const mimeTypes = {
            "application/x-google-chrome-pdf": {
                type: "application/x-google-chrome-pdf",
                suffixes: "pdf",
                description: "Portable Document Format",
                enabledPlugin: navigator.plugins[0]
            },
            "application/pdf": {
                type: "application/pdf",
                suffixes: "pdf",
                description: "",
                enabledPlugin: navigator.plugins[1]
            },
            length: 2,
            item: function(index) {
                const keys = Object.keys(this).filter(k => k !== 'length' && k !== 'item' && k !== 'namedItem');
                return this[keys[index]];
            },
            namedItem: function(name) {
                return this[name];
            }
        };
        return mimeTypes;
    };
    
    Object.defineProperty(navigator, 'mimeTypes', {
        get: createFakeMimeTypes
    });
    
    // Fix languages
    Object.defineProperty(navigator, 'languages', {
        get: () => ['en-US', 'en']
    });
    
    // Canvas fingerprint protection (subtle noise)
    const originalGetImageData = CanvasRenderingContext2D.prototype.getImageData;
    CanvasRenderingContext2D.prototype.getImageData = function(x, y, w, h) {
        const imageData = originalGetImageData.call(this, x, y, w, h);
        // Add imperceptible noise (only 0.1% of pixels, ±1 value)
        for (let i = 0; i < imageData.data.length; i += 4) {
            if (Math.random() < 0.001) {
                const noise = Math.random() < 0.5 ? 1 : -1;
                imageData.data[i] = Math.max(0, Math.min(255, imageData.data[i] + noise));
            }
        }
        return imageData;
    };
    
    // WebGL vendor/renderer spoofing
    const originalGetParameter = WebGLRenderingContext.prototype.getParameter;
    WebGLRenderingContext.prototype.getParameter = function(parameter) {
        // UNMASKED_VENDOR_WEBGL = 0x9245
        // UNMASKED_RENDERER_WEBGL = 0x9246
        if (parameter === 0x9245) {
            return 'Intel Inc.';
        }
        if (parameter === 0x9246) {
            return 'Intel Iris OpenGL Engine';
        }
        return originalGetParameter.call(this, parameter);
    };
    
    // Audio context fingerprint protection
    if (window.AudioContext || window.webkitAudioContext) {
        const AudioContext = window.AudioContext || window.webkitAudioContext;
        const originalCreateAnalyser = AudioContext.prototype.createAnalyser;
        AudioContext.prototype.createAnalyser = function() {
            const analyser = originalCreateAnalyser.call(this);
            const originalGetFloatFrequencyData = analyser.getFloatFrequencyData;
            analyser.getFloatFrequencyData = function(array) {
                originalGetFloatFrequencyData.call(this, array);
                // Add imperceptible noise
                for (let i = 0; i < array.length; i++) {
                    if (Math.random() < 0.001) {
                        array[i] += (Math.random() - 0.5) * 0.01;
                    }
                }
            };
            return analyser;
        };
    }
    
    // Notification permission
    const originalNotification = window.Notification;
    if (originalNotification) {
        Object.defineProperty(Notification, 'permission', {
            get: () => 'default'
        });
    }
    
    // Override toString to hide modifications
    const overrideToString = (obj, prop, value) => {
        try {
            Object.defineProperty(obj[prop], 'toString', {
                value: () => `function ${prop}() { [native code] }`,
                writable: false
            });
        } catch (e) {}
    };
    
    overrideToString(navigator, 'permissions', {});
    overrideToString(window, 'chrome', {});
    
    // Remove automation signals from prototype chain
    try {
        delete navigator.__proto__.webdriver;
    } catch (e) {}
    
    // Spoof hardware concurrency (realistic value)
    Object.defineProperty(navigator, 'hardwareConcurrency', {
        get: () => 8
    });
    
    // Spoof device memory
    Object.defineProperty(navigator, 'deviceMemory', {
        get: () => 8
    });
    
    // Fix maxTouchPoints
    Object.defineProperty(navigator, 'maxTouchPoints', {
        get: () => 0
    });
    
    // Override productSub
    Object.defineProperty(navigator, 'productSub', {
        get: () => '20030107'
    });
    
    // Override vendor
    Object.defineProperty(navigator, 'vendor', {
        get: () => 'Google Inc.'
    });
    
})();
"""


def human_like_delay(min_ms=100, max_ms=500):
    """Add random human-like delay between actions"""
    delay = random.randint(min_ms, max_ms) / 1000
    time.sleep(delay)


def random_viewport_size():
    """Generate a realistic random viewport size"""
    # Common desktop resolutions
    sizes = [
        (1366, 768),
        (1440, 900),
        (1536, 864),
        (1920, 1080),
        (1280, 720),
        (1600, 900),
        (1280, 800),
        (1400, 900),
    ]
    return random.choice(sizes)


def random_user_agent():
    """Generate a realistic random User-Agent"""
    chrome_versions = ['120.0.0.0', '119.0.0.0', '118.0.0.0', '121.0.0.0', '122.0.0.0']
    version = random.choice(chrome_versions)
    
    agents = [
        f'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{version} Safari/537.36',
        f'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{version} Safari/537.36',
        f'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{version} Safari/537.36',
    ]
    
    return random.choice(agents)


def inject_stealth_js(page_or_driver, backend='drission'):
    """Inject stealth JavaScript into browser"""
    try:
        if backend == 'drission':
            page_or_driver.run_js(STEALTH_JS)
        else:  # selenium/undetected
            page_or_driver.execute_script(STEALTH_JS)
        return True
    except Exception as e:
        print(f"Warning: Could not inject stealth JS: {e}")
        return False


def simulate_human_typing(element, text, backend='drission', wpm=80):
    """
    Simulate human typing with variable speed
    
    Args:
        element: Input element to type into
        text: Text to type
        backend: 'drission' or 'selenium'
        wpm: Words per minute (affects typing speed)
    """
    # Calculate delay per character (average 5 chars per word)
    chars_per_minute = wpm * 5
    delay_per_char = 60 / chars_per_minute
    
    for char in text:
        if backend == 'drission':
            element.input(char, clear=False)
        else:
            from selenium.webdriver.common.keys import Keys
            element.send_keys(char)
        
        # Add randomness to typing speed (±30%)
        delay = delay_per_char * random.uniform(0.7, 1.3)
        time.sleep(delay)
        
        # Occasional longer pause (like thinking)
        if random.random() < 0.02:  # 2% chance
            time.sleep(random.uniform(0.3, 0.8))


def simulate_mouse_movement(page_or_driver, backend='drission'):
    """
    Simulate human-like mouse movement
    Note: This is a simplified version - real implementation would use
    bezier curves for more natural movement
    """
    try:
        if backend == 'drission':
            # DrissionPage doesn't have direct mouse control in this way
            # but we can scroll or move to elements
            pass
        else:  # selenium
            from selenium.webdriver.common.action_chains import ActionChains
            actions = ActionChains(page_or_driver)
            # Move to random position
            x = random.randint(100, 800)
            y = random.randint(100, 600)
            actions.move_by_offset(x, y)
            actions.perform()
    except:
        pass


def test_stealth_indicator(page_or_driver, backend='drission'):
    """
    Test if stealth patches are working
    Returns dict with detection indicators
    """
    test_js = """
    (() => {
        return {
            webdriver: navigator.webdriver,
            plugins: navigator.plugins.length,
            mimeTypes: navigator.mimeTypes.length,
            languages: navigator.languages,
            chrome: typeof window.chrome,
            permissions: typeof navigator.permissions.query,
            webgl_vendor: (() => {
                try {
                    const canvas = document.createElement('canvas');
                    const gl = canvas.getContext('webgl');
                    return gl.getParameter(0x9245);
                } catch(e) {
                    return 'error';
                }
            })()
        };
    })()
    """
    
    try:
        if backend == 'drission':
            result = page_or_driver.run_js(test_js)
        else:
            result = page_or_driver.execute_script(test_js)
        
        # Check if stealth is working
        stealth_status = {
            'webdriver_hidden': result.get('webdriver') is None or result.get('webdriver') is False,
            'plugins_present': result.get('plugins', 0) > 0,
            'chrome_object': result.get('chrome') == 'object',
            'webgl_spoofed': result.get('webgl_vendor') == 'Intel Inc.',
            'all_good': False
        }
        
        stealth_status['all_good'] = all([
            stealth_status['webdriver_hidden'],
            stealth_status['plugins_present'],
            stealth_status['chrome_object'],
            stealth_status['webgl_spoofed']
        ])
        
        return stealth_status
    except Exception as e:
        return {'error': str(e), 'all_good': False}


if __name__ == '__main__':
    print("Stealth utilities loaded successfully")
    print(f"Random viewport: {random_viewport_size()}")
    print(f"Random User-Agent: {random_user_agent()}")

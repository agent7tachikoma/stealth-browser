#!/bin/bash
set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
CHROME_VERSION=${CHROME_VERSION:-120.0.6099.224}
HEADLESS=${HEADLESS:-true}
SESSIONS_DIR=${SESSIONS_DIR:-/sessions}

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Verify Chrome installation
verify_chrome() {
    log_info "Verifying Chrome installation..."
    
    if [ ! -f "$CHROME_BIN" ]; then
        log_error "Chrome not found at $CHROME_BIN"
        exit 1
    fi
    
    local chrome_version
    chrome_version=$($CHROME_BIN --version 2>/dev/null | head -n1)
    log_success "Chrome: $chrome_version"
    
    if [ ! -f "$CHROMEDRIVER_PATH" ]; then
        log_error "ChromeDriver not found at $CHROMEDRIVER_PATH"
        exit 1
    fi
    
    local driver_version
    driver_version=$($CHROMEDRIVER_PATH --version 2>/dev/null | head -n1)
    log_success "ChromeDriver: $driver_version"
}

# Verify Python environment
verify_python() {
    log_info "Verifying Python environment..."
    
    python3 --version
    
    # Check critical imports
    python3 -c "import undetected_chromedriver" 2>/dev/null && log_success "undetected-chromedriver OK" || log_warn "undetected-chromedriver import failed"
    python3 -c "from DrissionPage import ChromiumPage" 2>/dev/null && log_success "DrissionPage OK" || log_warn "DrissionPage import failed"
    python3 -c "import requests" 2>/dev/null && log_success "requests OK" || log_warn "requests import failed"
}

# Setup sessions directory
setup_sessions() {
    log_info "Setting up sessions directory..."
    
    mkdir -p "$SESSIONS_DIR"
    chmod 777 "$SESSIONS_DIR"
    
    # Create .openclaw symlink for compatibility
    if [ ! -d "$HOME/.openclaw" ]; then
        ln -sf "$SESSIONS_DIR" "$HOME/.openclaw"
    fi
    
    log_success "Sessions directory ready: $SESSIONS_DIR"
}

# Setup secrets directory
setup_secrets() {
    log_info "Setting up secrets..."
    
    local secrets_dir="$HOME/.openclaw/secrets"
    mkdir -p "$secrets_dir"
    chmod 700 "$secrets_dir"
    
    # Create template files if they don't exist
    if [ ! -f "$secrets_dir/captcha.json" ] && [ -n "$CAPTCHA_2CAPITCHA" ] || [ -n "$CAPTCHA_ANTICAPTCHA" ] || [ -n "$CAPTCHA_CAPSOLVER" ]; then
        cat > "$secrets_dir/captcha.json" <<EOF
{
  "2captcha": "${CAPTCHA_2CAPITCHA:-}",
  "anticaptcha": "${CAPTCHA_ANTICAPTCHA:-}",
  "capsolver": "${CAPTCHA_CAPSOLVER:-}"
}
EOF
        log_info "Created captcha.json from environment variables"
    fi
    
    if [ ! -f "$secrets_dir/proxies.json" ] && [ -n "$PROXY_ROTATING" ]; then
        cat > "$secrets_dir/proxies.json" <<EOF
{
  "rotating": "${PROXY_ROTATING:-}"
}
EOF
        log_info "Created proxies.json from environment variables"
    fi
}

# Run test suite
run_tests() {
    log_info "Running test suite..."
    
    if python3 scripts/test_stealth.py; then
        log_success "All tests passed!"
        return 0
    else
        log_error "Some tests failed"
        return 1
    fi
}

# Start Xvfb for headed mode
start_xvfb() {
    if [ "$HEADLESS" = "false" ]; then
        log_info "Starting Xvfb for headed mode..."
        Xvfb :99 -screen 0 1920x1080x24 -ac +extension GLX +render -noreset &
        export DISPLAY=:99
        sleep 2
        log_success "Xvfb started on DISPLAY :99"
    fi
}

# Print help
print_help() {
    cat <<EOF
Stealth Browser Docker Container

Usage:
  docker run stealth-browser [OPTIONS] [COMMAND]

Options:
  --test              Run test suite (default)
  --help              Show this help message
  --verify            Verify stealth patches only
  --chrome-version    Show Chrome version
  --bash              Start interactive bash shell

Commands:
  python scripts/stealth_session.py [ARGS]   Run stealth session
  python scripts/cf_bypass.py [ARGS]         Run Cloudflare bypass
  python scripts/solve_captcha.py [ARGS]     Run CAPTCHA solver
  python scripts/session_manager.py [ARGS]   Manage sessions

Examples:
  # Test stealth
  docker run stealth-browser --test

  # Run stealth session
  docker run stealth-browser python scripts/stealth_session.py --url https://example.com --headless

  # Verify stealth only
  docker run stealth-browser --verify

  # Interactive shell
  docker run -it stealth-browser --bash

Environment Variables:
  CHROME_VERSION      Chrome version (default: $CHROME_VERSION)
  HEADLESS            Run in headless mode (default: true)
  SESSIONS_DIR        Sessions directory (default: /sessions)
  VNC_PASSWORD        VNC password for headed mode
  CAPTCHA_2CAPITCHA   2Captcha API key
  CAPTCHA_ANTICAPTCHA Anti-Captcha API key
  CAPTCHA_CAPSOLVER   CapSolver API key
  PROXY_ROTATING      Rotating proxy URL

Volumes:
  /sessions           Persistent storage for browser sessions

For VNC access (headed mode):
  docker compose --profile vnc up -d
  vncviewer localhost:5900 (password: secret)

More info: https://github.com/yourusername/stealth-browser
EOF
}

# Main entrypoint
main() {
    # Change to app directory
    cd /app
    
    # Show banner
    echo -e "${GREEN}"
    echo "╔════════════════════════════════════════════════╗"
    echo "║     Stealth Browser Automation v2.0            ║"
    echo "║     Ubuntu 24.04 LTS + Chrome $CHROME_VERSION   ║"
    echo "╚════════════════════════════════════════════════╝"
    echo -e "${NC}"
    
    # Run verifications
    verify_chrome
    verify_python
    setup_sessions
    setup_secrets
    
    # Handle arguments
    case "${1:-}" in
        --test|-t)
            start_xvfb
            run_tests
            ;;
        --verify|-v)
            start_xvfb
            log_info "Verifying stealth patches..."
            python3 scripts/stealth_session.py --test-stealth --verify-stealth --headless --wait 3
            ;;
        --chrome-version)
            $CHROME_BIN --version
            $CHROMEDRIVER_PATH --version
            ;;
        --bash|-b)
            start_xvfb
            log_info "Starting interactive bash shell..."
            exec /bin/bash
            ;;
        --help|-h|"")
            print_help
            ;;
        python|python3)
            start_xvfb
            exec "$@"
            ;;
        *)
            start_xvfb
            exec "$@"
            ;;
    esac
}

# Run main
main "$@"

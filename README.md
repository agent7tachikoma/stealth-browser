# Stealth Browser

Stealth browser automation with anti-detection, Cloudflare bypass, CAPTCHA solving, and persistent sessions.

## Quick Start

### Docker Compose (Recommended)

```bash
# Clone and enter project
git clone <repository-url> stealth-browser
cd stealth-browser

# Create sessions directory and env file
mkdir -p sessions && chmod 777 sessions
cp .env.example .env

# Start headless (default)
docker compose up -d

# Verify
docker compose exec stealth-browser python scripts/test_stealth.py
```

### Docker Run

```bash
# Build
docker build -t stealth-browser .

# Run
docker run -d \
  --name stealth-browser \
  -v $(pwd)/sessions:/sessions \
  -e HEADLESS=true \
  stealth-browser:latest --test
```

### Agent Container

Pre-configured dev environment with Chrome, Python, Node.js, and opencode-ai:

```bash
docker build -f Dockerfile.agent -t stealth-agent .
docker run -it -v $(pwd)/sessions:/workspace/sessions stealth-agent
```

## Services

| Service | Profile | Description |
|---------|---------|-------------|
| `stealth-browser` | default | Headless stealth browser |
| `stealth-browser-vnc` | `vnc` | Headed mode with VNC on port 5900 |
| `flaresolverr` | `flaresolverr` | Cloudflare bypass service on port 8191 |

```bash
# Headless only (default)
docker compose up -d

# With VNC for headed mode
docker compose --profile vnc up -d

# With FlareSolverr
docker compose --profile flaresolverr up -d

# All services
docker compose --profile vnc --profile flaresolverr up -d
```

## VNC Access (Headed Mode)

For manual login or visual debugging:

```bash
docker compose --profile vnc up -d
vncviewer localhost:5900   # Password: secret (or $VNC_PASSWORD)
```

## Configuration

Copy `.env.example` to `.env` and edit as needed:

| Variable | Default | Description |
|----------|---------|-------------|
| `CHROME_VERSION` | `120.0.6099.224` | Chrome for Testing version |
| `HEADLESS` | `true` | Headless mode |
| `SESSIONS_HOST_PATH` | `./sessions` | Host path for session storage |
| `CAPTCHA_2CAPITCHA` | - | 2Captcha API key |
| `CAPTCHA_ANTICAPTCHA` | - | Anti-Captcha API key |
| `CAPTCHA_CAPSOLVER` | - | CapSolver API key |
| `PROXY_ROTATING` | - | Rotating proxy URL |
| `VNC_PASSWORD` | `secret` | VNC password for headed mode |

## Troubleshooting

**Container exits immediately:**
```bash
docker compose logs stealth-browser
docker run -it --rm stealth-browser --bash
```

**Chrome not found:**
```bash
docker run --rm stealth-browser --chrome-version
```

**Permission denied on /sessions:**
```bash
chmod 777 sessions/
```

## File Structure

```
stealth-browser/
├── Dockerfile                # Production image
├── Dockerfile.agent          # Agent dev environment
├── docker-compose.yml        # Service orchestration
├── docker-entrypoint.sh      # Container entrypoint
├── .env.example              # Configuration template
├── requirements.txt          # Python dependencies
├── SKILL.md                  # Agent automation docs & API reference
├── scripts/
│   ├── stealth_utils.py      # Shared stealth utilities
│   ├── stealth_session.py    # Main stealth browser session
│   ├── session_manager.py    # Session persistence
│   ├── cf_bypass.py          # Cloudflare bypass
│   ├── solve_captcha.py      # CAPTCHA solving
│   ├── proxy_rotate.py       # Proxy rotation
│   ├── task_runner.py        # Task management with resume
│   ├── login_session.py      # Interactive login manager
│   ├── smart_login.py        # Smart login (headless-first)
│   └── test_stealth.py       # Test suite
└── sessions/                 # Persistent session storage
```

## Documentation

- **[SKILL.md](SKILL.md)** — Agent automation reference: Python API, code snippets, and usage patterns

# Anti-Detection Test Sites

Use these sites to verify your stealth browser configuration is working correctly.

## Essential Tests

### 1. bot.sannysoft.com
**What it tests:** General bot detection, automation flags
**Pass criteria:** All checks green, "Bot detected" = NO

```bash
python scripts/stealth_session.py -u "https://bot.sannysoft.com" --headed
```

### 2. nowsecure.nl
**What it tests:** Cloudflare challenge, basic automation detection
**Pass criteria:** Page loads without CAPTCHA, shows "you are not a robot"

```bash
python scripts/stealth_session.py -u "https://nowsecure.nl" --headed
```

### 3. arh.antoinevastel.com/bots/areyouheadless
**What it tests:** Headless Chrome detection
**Pass criteria:** "You are not using headless Chrome"

```bash
python scripts/stealth_session.py -u "https://arh.antoinevastel.com/bots/areyouheadless" --headed
```

### 4. pixelscan.net
**What it tests:** Comprehensive fingerprint consistency
**Pass criteria:** Low uniqueness score, no red flags

```bash
python scripts/stealth_session.py -u "https://pixelscan.net" --headed
```

## Advanced Tests

| Site | Tests | Command |
|------|-------|---------|
| browserleaks.com/webrtc | WebRTC IP leaks | `python scripts/stealth_session.py -u "https://browserleaks.com/webrtc"` |
| browserleaks.com/canvas | Canvas fingerprint | Same as above |
| amiunique.org | Full fingerprint | Same as above |
| ipinfo.io | IP/location check | `curl https://ipinfo.io` |

## Automated Testing

Run all essential tests:

```bash
#!/bin/bash
SITES=(
  "https://bot.sannysoft.com"
  "https://nowsecure.nl"
  "https://arh.antoinevastel.com/bots/areyouheadless"
  "https://pixelscan.net"
)

for site in "${SITES[@]}"; do
  echo "Testing: $site"
  python scripts/stealth_session.py -u "$site" --headed &
  sleep 5
done
```

## Interpreting Results

### Red Flags (Fix Required)
- "Headless Chrome detected"
- "Selenium/WebDriver detected"
- WebRTC showing real IP behind proxy
- Canvas fingerprint inconsistent across reloads

### Yellow Flags (Consider Improving)
- High uniqueness score on pixelscan
- Rare User-Agent string
- Timezone doesn't match IP geolocation

### Green (Good)
- All bot detection = NO
- Consistent fingerprints across sessions
- IP/location/timezone alignment

# Browser Fingerprints

Browser fingerprinting is a technique websites use to identify unique visitors based on browser characteristics.

## What Gets Fingerprinted

| Attribute | What It Is | How We Mask It |
|-----------|-----------|----------------|
| User-Agent | Browser/OS version | Rotate to match Chrome on Windows |
| Canvas | Rendering differences | Noise injection via undetected-chromedriver |
| WebGL | GPU/rendering info | Spoofed renderer strings |
| Audio | Audio processing differences | Consistent fake audio context |
| Fonts | Installed font list | Standardized font stack |
| Screen | Resolution/color depth | Common laptop resolutions |
| Timezone | Local time offset | Match proxy location |
| WebRTC | Local IP discovery | Disabled or masked |

## Configuration

### User-Agent Rotation

```python
from DrissionPage import ChromiumOptions

options = ChromiumOptions()
options.set_user_agent(
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
    '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
)
```

### WebRTC Leak Protection

```python
# Disable WebRTC to prevent IP leaks
options.set_argument('--disable-webrtc')
# Or use extension to mask WebRTC IPs
```

### Timezone Spoofing

```python
# Match timezone to proxy location
options.set_argument('--timezone=America/New_York')
```

## Testing Fingerprints

Verify your fingerprint is consistent:

1. **bot.sannysoft.com** - General fingerprint test
2. **browserleaks.com** - WebRTC, Canvas, Fonts
3. **amiunique.org** - Comprehensive fingerprint analysis

## Best Practices

1. **Match components:** User-Agent should match screen resolution (e.g., mobile UA → mobile viewport)
2. **Consistent profile:** Use same fingerprint for entire session
3. **Rotate per session:** Don't reuse fingerprints across different accounts
4. **Test before production:** Always verify on fingerprint test sites

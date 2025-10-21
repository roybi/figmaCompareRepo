# Authentication Support

The Figma comparison tool now supports authentication for both web pages and Figma API access.

## Web Authentication

The tool supports multiple authentication methods for web pages:

### 1. Username/Password Login
```python
args = {
    "figma_url": "your_figma_url",
    "web_url": "your_protected_url", 
    "web_username": "your_username",
    "web_password": "your_password",
    "web_login_url": "https://site.com/login"  # optional, if different from target URL
}
```

### 2. Cookies
```python
args = {
    "figma_url": "your_figma_url",
    "web_url": "your_protected_url",
    "web_cookies": {
        "session_id": "abc123",
        "auth_token": "xyz789"
    }
}
```

### 3. Custom Headers
```python
args = {
    "figma_url": "your_figma_url", 
    "web_url": "your_protected_url",
    "web_headers": {
        "Authorization": "Bearer token123",
        "X-API-Key": "key456"
    }
}
```

## Figma Authentication

### Custom Figma Token
```python
args = {
    "figma_url": "your_figma_url",
    "web_url": "your_web_url",
    "figma_token": "your_custom_figma_token"  # overrides .env FIGMA_TOKEN
}
```

### Additional Figma Headers
```python
args = {
    "figma_url": "your_figma_url",
    "web_url": "your_web_url", 
    "figma_headers": {
        "X-Custom-Header": "value"
    }
}
```

## Auto-Login Features

The web authentication includes smart form detection that works with:

- **Multiple username field patterns**: `username`, `email`, `id="username"`, etc.
- **Multiple password field patterns**: `type="password"`, `name="password"`, etc.
- **Multiple submit button patterns**: `type="submit"`, Login buttons, Sign in buttons
- **Hebrew login buttons**: התחבר, כניסה (for Hebrew sites)
- **Fallback mechanisms**: Enter key press if no submit button found

## Usage Examples

### Protected Internal Site
```python
# For sites requiring login credentials
args = {
    "figma_url": "https://www.figma.com/design/...",
    "web_url": "https://your-protected-site.com/page",
    "web_username": "your_username", 
    "web_password": "your_password",
    "web_login_url": "https://your-protected-site.com/login"
}
```

### Using Existing Session Cookies
```python
# If you already have session cookies from browser
args = {
    "figma_url": "https://www.figma.com/design/...",
    "web_url": "https://your-protected-site.com/page",
    "web_cookies": {
        "JSESSIONID": "your_session_id",
        "AUTH_TOKEN": "your_auth_token"
    }
}
```

## Testing

Use the enhanced test script:

```bash
# Interactive test with prompts for auth details
python test_mcp_server_with_auth.py

# Automated test (modify credentials in script)
python test_mcp_server_with_auth.py --auto
```

## Environment Variables (Recommended)

For better security, use environment variables instead of hardcoding credentials:

1. Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

2. Edit `.env` with your actual credentials:
```bash
# .env file
FIGMA_TOKEN=your_actual_figma_token
WEB_USERNAME=your_actual_username
WEB_PASSWORD=your_actual_password
WEB_LOGIN_URL=https://your-site.com/login
```

3. Use the tool without specifying credentials (they'll be loaded from .env):
```python
args = {
    "figma_url": "https://www.figma.com/design/...",
    "web_url": "https://your-protected-site.com/page"
    # Credentials automatically loaded from .env
}
```

## Security Notes

- **Never commit credentials** to version control
- **Use .env files** for sensitive tokens and passwords
- **Add .env to .gitignore** to prevent accidental commits
- **Consider using cookies/tokens** instead of passwords when possible
- **Test with minimal permissions** first
- **The .env file is already in .gitignore** for security
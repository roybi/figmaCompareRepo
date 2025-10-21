from playwright.async_api import async_playwright
from typing import Optional, Dict

class WebScreenshot:
    @staticmethod
    async def capture(
        url: str, 
        width: int = 1920, 
        height: int = 1080,
        username: Optional[str] = None,
        password: Optional[str] = None,
        login_url: Optional[str] = None,
        cookies: Optional[Dict] = None,
        headers: Optional[Dict] = None
    ) -> bytes:
        """Capture web page screenshot with optional authentication"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False)
            page = await browser.new_page(viewport={"width": width, "height": height})
            
            try:
                # Set custom headers if provided
                if headers:
                    await page.set_extra_http_headers(headers)
                
                # Set cookies if provided
                if cookies:
                    await page.context.add_cookies([
                        {"name": k, "value": v, "url": url} for k, v in cookies.items()
                    ])
                
                # Handle login if credentials provided
                if username and password:
                    login_target = login_url or url
                    await page.goto(login_target, timeout=60000)
                    
                    # Try common login form patterns
                    try:
                        # Wait for and fill username field
                        username_selectors = [
                            'input[type="text"]', 'input[name="username"]', 
                            'input[name="email"]', 'input[id="username"]', 
                            'input[id="email"]', 'input[placeholder*="username" i]',
                            'input[placeholder*="email" i]'
                        ]
                        
                        username_filled = False
                        for selector in username_selectors:
                            try:
                                await page.wait_for_selector(selector, timeout=5000)
                                await page.fill(selector, username)
                                username_filled = True
                                break
                            except:
                                continue
                        
                        if not username_filled:
                            raise Exception("Could not find username field")
                        
                        # Wait for and fill password field
                        password_selectors = [
                            'input[type="password"]', 'input[name="password"]', 
                            'input[id="password"]'
                        ]
                        
                        password_filled = False
                        for selector in password_selectors:
                            try:
                                await page.wait_for_selector(selector, timeout=5000)
                                await page.fill(selector, password)
                                password_filled = True
                                break
                            except:
                                continue
                        
                        if not password_filled:
                            raise Exception("Could not find password field")
                        
                        # Submit form with improved selectors and error handling
                        submit_selectors = [
                            'button[type="submit"]', 'input[type="submit"]',
                            'button:has-text("Login")', 'button:has-text("Sign in")',
                            'button[class*="submit"]', 'button[class*="login"]',
                            'input[value*="Sign"]', 'input[value*="Login"]',
                            # Hebrew login buttons - using CSS selectors to avoid encoding issues
                            'button:contains("התחבר")', 'button:contains("כניסה")',
                            # Generic button selectors as fallback
                            'form button:first-of-type', 'button', 'input[type="button"]'
                        ]
                        
                        form_submitted = False
                        for selector in submit_selectors:
                            try:
                                element = await page.wait_for_selector(selector, timeout=2000)
                                if element:
                                    await element.click()
                                    form_submitted = True
                                    print(f"Successfully clicked submit button with selector: {selector}")
                                    break
                            except Exception as e:
                                print(f"Failed to click selector '{selector}': {e}")
                                continue
                        
                        if not form_submitted:
                            print("No submit button found, trying Enter key...")
                            # Try pressing Enter as fallback
                            await page.keyboard.press('Enter')
                        
                        # Add longer wait and better error handling for post-login
                        try:
                            # Wait for either navigation or error message
                            await page.wait_for_load_state('networkidle', timeout=15000)
                            
                            # Check if we're still on login page (login failed)
                            current_url = page.url
                            if 'login' in current_url.lower():
                                # Look for error messages
                                error_elements = await page.query_selector_all('[class*="error"], [class*="alert"], .text-danger, .alert-danger')
                                if error_elements:
                                    for elem in error_elements:
                                        error_text = await elem.inner_text()
                                        if error_text.strip():
                                            raise Exception(f"Login failed: {error_text}")
                                print("Warning: Still on login page after submit - credentials may be incorrect")
                        except Exception as nav_error:
                            print(f"Post-login navigation warning: {nav_error}")
                        
                        # Wait for navigation after login
                        await page.wait_for_load_state('networkidle', timeout=30000)
                        
                    except Exception as e:
                        print(f"Warning: Auto-login failed: {e}")
                        # Continue anyway - maybe the page doesn't require login
                
                # Navigate to target URL if different from login URL
                if login_url and login_url != url:
                    await page.goto(url, wait_until="networkidle", timeout=60000)
                elif not (username and password):
                    await page.goto(url, wait_until="networkidle", timeout=60000)
                
                screenshot_bytes = await page.screenshot(full_page=False)
                return screenshot_bytes
                
            finally:
                await browser.close()
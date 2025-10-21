"""
Secure Authentication Manager
Handles credentials securely using environment variables and validation
"""

import os
import json
from typing import Optional, Dict, Any
from dotenv import load_dotenv

class AuthManager:
    """Manages authentication credentials securely"""
    
    def __init__(self):
        # Load environment variables from .env file
        load_dotenv()
        
    def get_web_credentials(self, override_username: Optional[str] = None, 
                           override_password: Optional[str] = None,
                           override_login_url: Optional[str] = None,
                           override_cookies: Optional[Dict] = None,
                           override_headers: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Get web authentication credentials with override support
        Priority: override parameters > environment variables
        """
        credentials = {}
        
        # Username/Password authentication
        username = override_username or os.getenv('WEB_USERNAME')
        password = override_password or os.getenv('WEB_PASSWORD')
        login_url = override_login_url or os.getenv('WEB_LOGIN_URL')
        
        if username and password:
            credentials.update({
                'username': username,
                'password': password,
                'login_url': login_url
            })
        
        # Cookie authentication
        cookies = override_cookies
        if not cookies:
            env_cookies = os.getenv('WEB_COOKIES')
            if env_cookies:
                try:
                    cookies = json.loads(env_cookies)
                except json.JSONDecodeError:
                    print("Warning: Invalid WEB_COOKIES format in environment")
        
        if cookies:
            credentials['cookies'] = cookies
        
        # Header authentication
        headers = override_headers
        if not headers:
            env_headers = os.getenv('WEB_HEADERS')
            if env_headers:
                try:
                    headers = json.loads(env_headers)
                except json.JSONDecodeError:
                    print("Warning: Invalid WEB_HEADERS format in environment")
        
        if headers:
            credentials['headers'] = headers
        
        return credentials
    
    def get_figma_credentials(self, override_token: Optional[str] = None,
                             override_headers: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Get Figma authentication credentials with override support
        Priority: override parameters > environment variables
        """
        credentials = {}
        
        # Figma token
        token = override_token or os.getenv('FIGMA_TOKEN')
        if token:
            credentials['token'] = token
        
        # Additional Figma headers
        headers = override_headers
        if not headers:
            env_headers = os.getenv('FIGMA_HEADERS')
            if env_headers:
                try:
                    headers = json.loads(env_headers)
                except json.JSONDecodeError:
                    print("Warning: Invalid FIGMA_HEADERS format in environment")
        
        if headers:
            credentials['headers'] = headers
        
        return credentials
    
    def validate_credentials(self, credentials: Dict[str, Any]) -> bool:
        """Validate that credentials are properly formatted"""
        # Check if at least one authentication method is provided
        has_auth = any([
            credentials.get('username') and credentials.get('password'),
            credentials.get('cookies'),
            credentials.get('headers')
        ])
        
        return has_auth
    
    @staticmethod
    def get_secure_env_path() -> str:
        """Get the path for .env file"""
        return os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
    
    @staticmethod
    def create_env_template():
        """Create a .env template file if it doesn't exist"""
        env_path = AuthManager.get_secure_env_path()
        if not os.path.exists(env_path):
            template_content = """# Figma API Configuration
FIGMA_TOKEN=your_figma_token_here

# Web Authentication (Optional)
# For sites requiring login credentials
WEB_USERNAME=your_username_here
WEB_PASSWORD=your_password_here
WEB_LOGIN_URL=https://your-site.com/login

# Alternative: Use cookies instead of username/password
# WEB_COOKIES={"session_id": "abc123", "auth_token": "xyz789"}

# Alternative: Use custom headers for API authentication  
# WEB_HEADERS={"Authorization": "Bearer token123", "X-API-Key": "key456"}

# Security Note: This file should NOT be committed to version control
"""
            with open(env_path, 'w', encoding='utf-8') as f:
                f.write(template_content)
            print(f"Created .env template at: {env_path}")
            print("Please edit this file with your actual credentials")
            return True
        return False
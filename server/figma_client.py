import requests
import os
from typing import Optional, Dict
from dotenv import load_dotenv

load_dotenv()

class FigmaClient:
    def __init__(self, custom_token: Optional[str] = None, custom_headers: Optional[Dict] = None):
        # Use custom token if provided, otherwise fall back to env variable
        self.token = custom_token or os.getenv('FIGMA_TOKEN')
        if not self.token:
            raise ValueError("FIGMA_TOKEN not set in .env and no custom token provided")
        
        # Set up headers
        self.headers = {'X-Figma-Token': self.token}
        
        # Add any custom headers provided
        if custom_headers:
            self.headers.update(custom_headers)
            
        self.base_url = 'https://api.figma.com/v1'
    
    def parse_figma_url(self, figma_url: str) -> tuple:
        """Extract file_key and node_id from Figma URL"""
        parts = figma_url.split('/')
        file_key = parts[4] if len(parts) > 4 else None
        
        node_id = None
        if 'node-id=' in figma_url:
            node_id = figma_url.split('node-id=')[1].split('&')[0]
            node_id = node_id.replace('%3A', ':')
            # Convert dashes to colons for Figma API
            if ':' not in node_id and '-' in node_id:
                node_id = node_id.replace('-', ':', 1)
        
        if not file_key or not node_id:
            raise ValueError("Invalid Figma URL")
        
        return file_key, node_id
    
    def get_frame_info(self, file_key: str, node_id: str) -> dict:
        """Get frame information"""
        url = f"{self.base_url}/files/{file_key}/nodes?ids={node_id}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        
        data = response.json()
        node_data = data['nodes'][node_id]['document']
        
        return {
            'name': node_data.get('name', 'Untitled'),
            'width': int(node_data.get('absoluteBoundingBox', {}).get('width', 0)),
            'height': int(node_data.get('absoluteBoundingBox', {}).get('height', 0))
        }
    
    def get_screenshot(self, file_key: str, node_id: str, scale: int = 2) -> bytes:
        """Get Figma frame screenshot"""
        url = f"{self.base_url}/images/{file_key}?ids={node_id}&scale={scale}&format=png"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        
        image_url = response.json()['images'][node_id]
        if not image_url:
            raise ValueError(f"No image for node {node_id}")
        
        img_response = requests.get(image_url)
        img_response.raise_for_status()
        return img_response.content
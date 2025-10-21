import cv2
import numpy as np
from PIL import Image
import io

class ImageComparison:
    def __init__(self):
        self.visual_threshold = 5.0
        self.color_threshold = 30.0
        self.layout_threshold = 10.0
    
    def compare(self, figma_bytes: bytes, web_bytes: bytes) -> list:
        """Compare images and return differences"""
        differences = []
        
        figma_img = self._bytes_to_array(figma_bytes)
        web_img = self._bytes_to_array(web_bytes)
        
        # Check dimensions
        dim_diff = self._check_dimensions(figma_img, web_img)
        if dim_diff:
            differences.append(dim_diff)
        
        # Align for comparison
        figma_resized, web_resized = self._align_images(figma_img, web_img)
        
        # Visual difference
        visual_diff = self._check_visual_difference(figma_resized, web_resized)
        if visual_diff:
            differences.append(visual_diff)
        
        # Color difference
        color_diff = self._check_color_difference(figma_resized, web_resized)
        if color_diff:
            differences.append(color_diff)
        
        # Layout difference
        layout_diff = self._check_layout_difference(figma_resized, web_resized)
        if layout_diff:
            differences.append(layout_diff)
        
        return differences if differences else [self._no_differences()]
    
    def _bytes_to_array(self, img_bytes: bytes) -> np.ndarray:
        img = Image.open(io.BytesIO(img_bytes))
        return np.array(img)
    
    def _check_dimensions(self, figma_img: np.ndarray, web_img: np.ndarray) -> dict:
        figma_h, figma_w = figma_img.shape[:2]
        web_h, web_w = web_img.shape[:2]
        
        if (figma_w, figma_h) != (web_w, web_h):
            return {
                'title': 'Dimension Mismatch',
                'description': f'Design: {figma_w}x{figma_h}px. Implementation: {web_w}x{web_h}px. Sizes do not match.'
            }
        return None
    
    def _align_images(self, img1: np.ndarray, img2: np.ndarray) -> tuple:
        h1, w1 = img1.shape[:2]
        h2, w2 = img2.shape[:2]
        
        if (w1, h1) == (w2, h2):
            return img1, img2
        
        target_w = min(w1, w2)
        target_h = min(h1, h2)
        
        return cv2.resize(img1, (target_w, target_h)), cv2.resize(img2, (target_w, target_h))
    
    def _check_visual_difference(self, figma_img: np.ndarray, web_img: np.ndarray) -> dict:
        figma_gray = cv2.cvtColor(figma_img, cv2.COLOR_RGB2GRAY) if len(figma_img.shape) == 3 else figma_img
        web_gray = cv2.cvtColor(web_img, cv2.COLOR_RGB2GRAY) if len(web_img.shape) == 3 else web_img
        
        diff = cv2.absdiff(figma_gray, web_gray)
        diff_percentage = (np.sum(diff) / (diff.size * 255)) * 100
        
        if diff_percentage > self.visual_threshold:
            severity = "High" if diff_percentage > 20 else "Medium"
            return {
                'title': f'Visual Difference ({severity})',
                'description': f'{diff_percentage:.2f}% of pixels differ. Visual discrepancies detected in elements, spacing, or styling.'
            }
        return None
    
    def _check_color_difference(self, figma_img: np.ndarray, web_img: np.ndarray) -> dict:
        figma_avg = np.mean(figma_img, axis=(0, 1))
        web_avg = np.mean(web_img, axis=(0, 1))
        color_diff = np.linalg.norm(figma_avg - web_avg)
        
        if color_diff > self.color_threshold:
            return {
                'title': 'Color Scheme Mismatch',
                'description': f'Color variance: {color_diff:.2f} units. Overall color palette does not match design.'
            }
        return None
    
    def _check_layout_difference(self, figma_img: np.ndarray, web_img: np.ndarray) -> dict:
        figma_gray = cv2.cvtColor(figma_img, cv2.COLOR_RGB2GRAY) if len(figma_img.shape) == 3 else figma_img
        web_gray = cv2.cvtColor(web_img, cv2.COLOR_RGB2GRAY) if len(web_img.shape) == 3 else web_img
        
        figma_edges = cv2.Canny(figma_gray, 100, 200)
        web_edges = cv2.Canny(web_gray, 100, 200)
        
        edge_diff = cv2.absdiff(figma_edges, web_edges)
        edge_diff_percentage = (np.sum(edge_diff) / (edge_diff.size * 255)) * 100
        
        if edge_diff_percentage > self.layout_threshold:
            return {
                'title': 'Layout Structure Difference',
                'description': f'{edge_diff_percentage:.2f}% difference in layout elements. Positioning or alignment differs.'
            }
        return None
    
    def _no_differences(self) -> dict:
        return {
            'title': 'No Significant Differences',
            'description': 'Implementation closely matches the design.'
        }
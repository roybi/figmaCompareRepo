import io
from datetime import datetime
from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Font, Alignment, PatternFill
from PIL import Image
import os

class ExcelReporter:
    def __init__(self):
        self.wb = Workbook()
        self.ws = self.wb.active
        self.ws.title = "Comparison Report"
        self.current_row = 1
        self._setup_header()
    
    def _setup_header(self):
        headers = ['Title', 'Description', 'Expected (Figma)', 'Actual (Live)']
        
        self.ws.column_dimensions['A'].width = 30
        self.ws.column_dimensions['B'].width = 60
        self.ws.column_dimensions['C'].width = 40
        self.ws.column_dimensions['D'].width = 40
        
        for col, header in enumerate(headers, 1):
            cell = self.ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True, size=12, color="FFFFFF")
            cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            cell.alignment = Alignment(horizontal='center', vertical='center')
        
        self.current_row = 2
    
    def add_comparison(self, title: str, description: str, 
                      figma_image_bytes: bytes, web_image_bytes: bytes):
        
        title_cell = self.ws.cell(row=self.current_row, column=1, value=title)
        title_cell.font = Font(bold=True, size=11)
        title_cell.alignment = Alignment(vertical='top')
        
        desc_cell = self.ws.cell(row=self.current_row, column=2, value=description)
        desc_cell.alignment = Alignment(wrap_text=True, vertical='top')
        
        self._add_image(figma_image_bytes, self.current_row, 3)
        self._add_image(web_image_bytes, self.current_row, 4)
        
        self.ws.row_dimensions[self.current_row].height = 225
        self.current_row += 1
    
    def _add_image(self, image_bytes: bytes, row: int, col: int):
        try:
            img = Image.open(io.BytesIO(image_bytes))
            max_width = 300
            ratio = max_width / img.width
            new_height = int(img.height * ratio)
            img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
            
            img_byte_arr = io.BytesIO()
            img.save(img_byte_arr, format='PNG')
            img_byte_arr.seek(0)
            
            xl_image = XLImage(img_byte_arr)
            cell_address = self.ws.cell(row=row, column=col).coordinate
            xl_image.anchor = cell_address
            self.ws.add_image(xl_image)
        except Exception as e:
            self.ws.cell(row=row, column=col, value=f"Error: {str(e)}")
    
    def save(self, filename: str = None) -> str:
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"comparison_{timestamp}.xlsx"
        
        os.makedirs('outputs', exist_ok=True)
        filepath = f"outputs/{filename}"
        self.wb.save(filepath)
        return filepath
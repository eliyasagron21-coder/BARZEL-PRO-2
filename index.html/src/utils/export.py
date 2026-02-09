
import io
import openpyxl
from openpyxl.styles import Font, Alignment, Border, Side
import pandas as pd

def generate_excel_bom(data: list[dict], template_path: str = 'טבלת סיכום פורמט.xlsx') -> bytes:
    """
    Generates an Excel file filled with BOM data based on the provided template.
    
    Args:
        data: List of dictionaries containing parsed rebar data.
              Expected keys: 'Desc', 'Type', 'Diameter', 'Length (cm)', 'Qty', 'Total Weight'
        template_path: Path to the Excel template file.
        
    Returns:
        bytes: The content of the generated Excel file.
    """
    try:
        # Load the template
        wb = openpyxl.load_workbook(template_path)
        ws = wb.active
        
        # Start writing data from row 4 (index 3 if 0-based, but openpyxl is 1-based usually)
        # Based on inspection: Header is likely row 3. So data starts row 4.
        start_row = 4
        
        # Style to copy (from the first data row if possible, or define default)
        thin_border = Border(left=Side(style='thin'), 
                             right=Side(style='thin'), 
                             top=Side(style='thin'), 
                             bottom=Side(style='thin'))
        center_align = Alignment(horizontal='center', vertical='center')
        
        for i, item in enumerate(data):
            row_idx = start_row + i
            
            # Map data to columns based on inspection
            # Col A (1): Name (Desc)
            # Col B (2): Type (Type)
            # Col C (3): Diameter (Diameter)
            # Col D (4): Length (m) -> item['Length (cm)'] / 100
            # Col E (5): Number (Qty)
            # Col F (6): Weight (Total Weight)
            
            # Extract values
            desc = item.get('Desc', '')
            row_type = item.get('Type', '')
            diameter = item.get('Diameter', '')
            length_cm = item.get('Length (cm)', 0)
            length_m = length_cm / 100.0 if length_cm else 0
            qty = item.get('Qty', 0)
            weight = item.get('Total Weight', 0)
            
            # Write to cells
            ws.cell(row=row_idx, column=1, value=desc).alignment = center_align
            ws.cell(row=row_idx, column=2, value=row_type).alignment = center_align
            ws.cell(row=row_idx, column=3, value=diameter).alignment = center_align
            ws.cell(row=row_idx, column=4, value=length_m).alignment = center_align
            ws.cell(row=row_idx, column=5, value=qty).alignment = center_align
            ws.cell(row=row_idx, column=6, value=weight).alignment = center_align
            
            # Apply borders
            for col in range(1, 7):
                ws.cell(row=row_idx, column=col).border = thin_border

        # Save to buffer
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()
        
    except Exception as e:
        # In case of error (e.g. template not found), return empty bytes or raise
        # For now, let's allow it to propagate or logging it might be better
        print(f"Error generating Excel: {e}")
        return b""

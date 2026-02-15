import pdfplumber

def get_precise_signature_boxes(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        page = pdf.pages[0]
        lines = page.lines
        
        # 1. Find the horizontal lines for the signature row 'SIGN:'
        # Based on your data, the row is between y=282 and y=342
        y_top = 282.37
        y_bottom = 342.1
        
        # 2. Extract vertical lines that define the columns
        # Index 72: 41.42 | Index 73: 184.06 | Index 74: 314.25 | Index 77: 575.66 | Index 69: 774.33
        x_coords = [41.42, 184.06, 314.25, 575.66, 774.33]
        
        # 3. Form the signature rectangles (x0, y0, x1, y1)
        # We add +2 padding to stay inside the lines
        sig_boxes = [
            {"label": "SUB CONTRACTOR", "coords": (x_coords[0]+2, y_top+2, x_coords[1]-2, y_bottom-2)},
            {"label": "CONTRACTOR",     "coords": (x_coords[1]+2, y_top+2, x_coords[2]-2, y_bottom-2)},
            {"label": "CLIENT",         "coords": (x_coords[3]+2, y_top+2, x_coords[4]-2, y_bottom-2)}
        ]
        
        print(f"{'Label':<20} | {'Coordinates (x0, y0, x1, y1)':<30}")
        print("-" * 60)
        for box in sig_boxes:
            print(f"{box['label']:<20} | {box['coords']}")

if __name__ == "__main__":
    get_precise_signature_boxes("Support_Fitup_Report.pdf")
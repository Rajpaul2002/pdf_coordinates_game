import pdfplumber
import fitz

def extract_and_verify_empty_shells(pdf_path):
    print(f"--- Engineering Analysis: {pdf_path} ---\n")
    
    with pdfplumber.open(pdf_path) as pdf:
        page = pdf.pages[0]
        
        # 1. Identify the 'Floor' and 'Ceiling' of the signature row
        h_lines = sorted(
            [l for l in page.lines if l['top'] == l['bottom']], 
            key=lambda x: x['top'], 
            reverse=True
        )
        
        if len(h_lines) < 2: return

        floor_y = h_lines[0]['top'] # 
        # Skip the 16.5pt 'Date' row to find the main signature ceiling
        ceiling_y = next(l['top'] for l in h_lines if floor_y - l['top'] > 50)
        
        # 2. Extract Vertical walls for this row
        walls = sorted([
            l for l in page.lines 
            if l['x0'] == l['x1'] 
            and l['top'] <= ceiling_y + 5 
            and l['bottom'] >= floor_y - 5
        ], key=lambda x: x['x0'])

        print(f"{'Box Label':<20} | {'X0':<8} | {'Y0':<8} | {'Width':<8} | {'Height':<8}")
        print("-" * 65)

        verified_count = 0
        for i in range(len(walls) - 1):
            a, c = walls[i]['x0'], walls[i+1]['x0']
            
            # Prevent zero-area errors from vertical line segments
            if abs(a - c) < 1.0: continue

            # Define the rectangle area
            rect = fitz.Rect(a, ceiling_y, c, floor_y)

            # --- OPTIMIZATION: The Zero-Text Constraint ---
            # We crop the box and extract text. If len > 0, it's not our target.
            box_content = page.within_bbox((a, ceiling_y, c, floor_y)).extract_text()
            
            if box_content and len(box_content.strip()) > 0:
                # This skips "Legend", "NAME:", "SIGN:", etc.
                continue

            # Apply your width filter to ensure it's a standard column
            if 100 < rect.width < 250:
                verified_count += 1
                print(f"Empty Shell {verified_count:<3} | {round(rect.x0, 2):<8} | {round(rect.y0, 2):<8} | {round(rect.width, 2):<8} | {round(rect.height, 2):<8}")

if __name__ == "__main__":
    for i in range(2,14):
        extract_and_verify_empty_shells(str(i)+".pdf")
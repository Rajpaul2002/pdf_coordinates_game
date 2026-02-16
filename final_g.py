
import pdfplumber
 
def get_verified_shells(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        page = pdf.pages[0]
        h_lines = sorted([l for l in page.lines if l['top'] == l['bottom']],
                         key=lambda x: x['top'], reverse=True)
       
        if len(h_lines) < 2: return {}
 
        floor_y = h_lines[0]['top']
        # Locating the signature ceiling (skipping the 16.5pt Date row)
        ceiling_y = next(l['top'] for l in h_lines if floor_y - l['top'] > 50)
       
        walls = sorted([l for l in page.lines if l['x0'] == l['x1']
                        and l['top'] <= ceiling_y + 5
                        and l['bottom'] >= floor_y - 5], key=lambda x: x['x0'])
 
        shells = []
        for i in range(len(walls) - 1):
            a, c = walls[i]['x0'], walls[i+1]['x0']
            if abs(a - c) < 1.0: continue
 
            # Zero-Text Constraint: Ensure the box is truly empty
            box_content = page.within_bbox((a, ceiling_y, c, floor_y)).extract_text()
            if box_content and len(box_content.strip()) > 0: continue
 
            if 100 < (c - a) < 250:
                shells.append((a, ceiling_y, c, floor_y))
       
        # Mapping shells to roles based on X-order
        return {
            "SUB CONTRACTOR": shells[0] if len(shells) > 0 else None,
            "CONTRACTOR":     shells[1] if len(shells) > 1 else None,
            "CLIENT":         shells[2] if len(shells) > 2 else None
        }
   
# ans=get_verified_shells("ABCD121-FT-000128_merged.pdf")
# print(ans)
for i in range(1,14):
    ans=get_verified_shells(str(i)+".pdf")
    print(ans)
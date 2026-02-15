import fitz  # PyMuPDF
from final_g import get_verified_shells

def execute_signing(input_pdf, output_pdf, signature_map):
    # 1. Get the dynamic coordinates from our engine
    coords_map = get_verified_shells(input_pdf)
    
    if not coords_map:
        print("Error: Could not detect empty signature shells.")
        return

    doc = fitz.open(input_pdf)
    page = doc[0]

    for role, coords in coords_map.items():
        if coords and role in signature_map:
            # Create the Rect object: (x0, y0, x1, y1)
            # We add 3 points of padding so the signature doesn't touch the grid lines
            rect = fitz.Rect(coords[0] + 3, coords[1] + 3, coords[2] - 3, coords[3] - 3)
            
            img_path = signature_map[role]
            print(f"Signing {role} in box: {rect} (Width: {rect.width:.2f}, Height: {rect.height:.2f})")
            
            # Insert the image - PyMuPDF automatically scales it to fit the Rect
            page.insert_image(rect, filename=img_path)

    doc.save(output_pdf)
    doc.close()
    print(f"\nSuccess! Final report saved as: {output_pdf}")

if __name__ == "__main__":
    # Your real file names [cite: 5, 13, 14]
    my_sigs = {
        "SUB CONTRACTOR": "project_getting_coordinates_page-0001 (1).jpg",
        "CONTRACTOR":     "project_getting_coordinates_page-0001 (1).jpg",
        "CLIENT":         "project_getting_coordinates_page-0001 (1).jpg"
    }
    
    execute_signing("Support_Fitup_Report.pdf", "Final_Signed_Report.pdf", my_sigs)
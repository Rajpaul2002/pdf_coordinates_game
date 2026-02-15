import fitz  # PyMuPDF

def discover_and_sign_precise(input_pdf, output_pdf, signature_map):
    try:
        doc = fitz.open(input_pdf)
        page = doc[0]
        page_height = page.rect.height
        
        # 1. Focus search on the bottom 40% of the page to avoid header/footer noise
        search_region = fitz.Rect(0, page_height * 0.6, page.rect.width, page_height)
        
        # 2. Find "SIGN:" labels ONLY in the bottom region
        all_sign_labels = page.search_for("SIGN", clip=search_region)
        if not all_sign_labels:
            print("Error: Could not find 'SIGN:' labels in the signature section.")
            return

        # 3. Process each signature column based on specific unique headers
        # We search for headers to get X, and the nearest 'SIGN:' for Y
        targets = [
            {"header": "SUB CONTRACTOR", "key": "SUB CONTRACTOR"},
            {"header": "CONTRACTOR",     "key": "CONTRACTOR"},
            {"header": "CLIENT",         "key": "CLIENT"}
        ]

        for target in targets:
            # Search for the header text only in the signature region
            header_inst = page.search_for(target["header"], clip=search_region)
            
            if header_inst and target["key"] in signature_map:
                # For 'CONTRACTOR', we must ignore the instance found in 'SUB CONTRACTOR'
                idx = 0
                if target["header"] == "CONTRACTOR" and len(header_inst) > 1:
                    # In your PDF, 'SUB CONTRACTOR' usually comes first 
                    idx = 1
                
                anchor_x = header_inst[idx].x0
                
                # Find the 'SIGN:' label that is closest horizontally to this header
                # This handles the case where Client's 'SIGN:' is on a different row
                closest_sign = min(all_sign_labels, key=lambda s: abs(s.x0 - anchor_x))
                target_y = closest_sign.y0

                # Construct the placement rectangle 
                # Shift X right to move past 'SIGN:' label; adjust Y to center
                rect = fitz.Rect(
                    anchor_x + 42,  # Adjusted based on your test results
                    target_y - 8,   # Slight upward shift for better centering
                    anchor_x + 155, # Fixed width to fit the column
                    target_y + 45   # Fixed height
                )
                
                img_path = signature_map[target["key"]]
                print(f"Placing {target['key']} signature at {rect}...")
                page.insert_image(rect, filename=img_path)

        doc.save(output_pdf)
        doc.close()
        print(f"\nSuccess! Fixed PDF saved as: {output_pdf}")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    my_signatures = {
        "SUB CONTRACTOR": "project_getting_coordinates_page-0001 (1).jpg",
        "CONTRACTOR": "project_getting_coordinates_page-0001 (1).jpg",
        "CLIENT": "project_getting_coordinates_page-0001 (1).jpg"
    }
    discover_and_sign_precise("ABCD121-FT-000128_merged.pdf", "automated_output_fixed.pdf", my_signatures)
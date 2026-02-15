import fitz

def get_dynamic_signature_boxes(pdf_path, ref_width=792.0):
    doc = fitz.open(pdf_path)
    page = doc[0]
    current_width = page.rect.width
    scale = current_width / ref_width
    
    # 1. Search for the text "SIGN:" to get the exact vertical (Y) alignment
    # In your PDF, there are two "SIGN:" labels (one for Sub-Contractor/Contractor and one for Client)
    sign_instances = page.search_for("SIGN")
    
    if not sign_instances:
        print("Could not find 'SIGN' labels in PDF.")
        return []

    # Use the y-coordinate of the first "SIGN:" found
    target_y = sign_instances[0].y0 
    
    # 2. Define the horizontal (X) zones based on your tested values
    # We apply the scale to your known X and Width values
    zones = [
        {"name": "Sub-Contractor", "x": 42},
        {"name": "Contractor",     "x": 184},
        {"name": "Client",         "x": 574}
    ]
    
    # These widths and heights were provided by you
    fixed_w = 145 
    fixed_h = 60

    discovered_boxes = []
    for zone in zones:
        rect = fitz.Rect(
            zone["x"] * scale,
            target_y * scale - 5, # Adjust slightly upward to center in the box
            (zone["x"] + fixed_w) * scale,
            (target_y + fixed_h) * scale - 5
        )
        discovered_boxes.append({"name": zone["name"], "rect": rect})
        
    return discovered_boxes

# --- Function Calling ---
boxes = get_dynamic_signature_boxes("project_getting_coordinates.pdf")
for b in boxes:
    print(f"Signature Area for {b['name']}: {b['rect']}")
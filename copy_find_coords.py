import fitz  # PyMuPDF
import sys

def find_all_signature_containers(pdf_path, target_text):
    """
    Finds all rectangles that contain a given target text.

    Args:
        pdf_path (str): The path to the PDF file.
        target_text (str): The text to search for within a container.

    Returns:
        A tuple (list_of_coords, page_height) where list_of_coords is a list
        of coordinate tuples (x0, y0, x1, y1) for each container.
    """
    doc = fitz.open(pdf_path)
    page = doc.load_page(0)
    page_height = page.rect.height
    
    # 1. Find all text occurrences using search_for
    # This directly returns a list of Rect objects for each occurrence of the text.
    signature_text_rects = page.search_for(target_text)

    if not signature_text_rects:
        doc.close()
        print(f"No occurrences of '{target_text}' found.")
        return [], page_height

    # 2. Get all drawn rectangles on the page
    drawings = page.get_drawings()
    drawn_rects = [path['rect'] for path in drawings if path['rect']]

    found_containers = []
    # 3. For each signature text rectangle, find its container
    for text_rect in signature_text_rects:
        smallest_container = None
        
        potential_containers = []
        for drawn_rect in drawn_rects:
            # Check if the drawn rectangle contains the text_rect
            if drawn_rect.contains(text_rect):
                potential_containers.append(drawn_rect)
        
        # Find the smallest among potential containers that is not already found
        if potential_containers:
            # Sort by area and check for uniqueness
            potential_containers.sort(key=lambda r: r.get_area())
            
            for container in potential_containers:
                # Check if this container (or one identical to it) has already been found
                # This is important to avoid duplicate containers if multiple text_rects
                # fall into the same physical container on the page.
                is_duplicate = False
                for existing_container in found_containers:
                    if existing_container == container: # Compare fitz.Rect objects directly
                        is_duplicate = True
                        break
                if not is_duplicate:
                    smallest_container = container
                    break # Found the smallest unique container

        if smallest_container:
            found_containers.append(smallest_container)
            
    doc.close()
    return found_containers, page_height

if __name__ == "__main__":
    pdf_file = "project_getting_coordinates.pdf"
    target_signature_text = "CLIENT"
    
    containers, page_h = find_all_signature_containers(pdf_file, target_signature_text)
    
    if containers:
        print(f"Found {len(containers)} signature containers. Coordinates with TOP-LEFT origin:")
        
        final_coords_list = []
        for i, container in enumerate(containers):
            # Convert Y coordinates to a top-left origin system
            y0_top = page_h - container.y1
            y1_top = page_h - container.y0
            
            coord_tuple = (round(container.x0), round(y0_top), round(container.x1), round(y1_top))
            final_coords_list.append(coord_tuple)
            
            print(f"  Container {i+1}: {coord_tuple}")
    else:
        print(f"Could not find any containers for text '{target_signature_text}'.")
import fitz
import sys
import os

# Add the directory containing geometry.py to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from geometry import get_string_coordinates

def insert_signature_placeholder(input_pdf_path, output_pdf_path, search_string_for_area):
    """
    Finds the coordinates of a specified string in a PDF and places a
    visual signature placeholder (rectangle and text) at that location.

    Args:
        input_pdf_path (str): Path to the input PDF file.
        output_pdf_path (str): Path to save the PDF with the placeholder.
        search_string_for_area (str): The string to search for to define the
                                      area where the placeholder should be placed.
    """
    print(f"Searching for '{search_string_for_area}' in {input_pdf_path}...")
    
    # Get coordinates for the search string
    # get_string_coordinates returns a list of (found_string, (x0, top, x1, bottom))
    found_coords_list = get_string_coordinates(input_pdf_path, [search_string_for_area])

    if not found_coords_list:
        print(f"Error: Could not find '{search_string_for_area}' in {input_pdf_path}.")
        return

    # Assuming the first found coordinate is the one we want
    # The bbox from get_string_coordinates is (x0, top, x1, bottom)
    # PyMuPDF expects (x0, y0, x1, y1) where y0 is bottom and y1 is top
    found_string, (x0_pdfplumber, top_pdfplumber, x1_pdfplumber, bottom_pdfplumber) = found_coords_list[0]

    # Adjust coordinates for PyMuPDF
    x0_fitz = x0_pdfplumber
    y0_fitz = bottom_pdfplumber  # bottom y-coordinate
    x1_fitz = x1_pdfplumber
    y1_fitz = top_pdfplumber     # top y-coordinate

    # Create a slightly larger rectangle for the signature box itself
    # This creates a box *around* the found text, leaving space for a signature
    # You might need to adjust these offsets based on desired visual
    offset = 10
    sig_x0 = x0_fitz - offset
    sig_y0 = y0_fitz - 3*offset # Extend downwards for signature area
    sig_x1 = x1_fitz + 3*offset # Extend rightwards
    sig_y1 = y1_fitz + offset   # Extend upwards

    signature_rect = fitz.Rect(sig_x0, sig_y0, sig_x1, sig_y1)

    try:
        doc = fitz.open(input_pdf_path)
        # Assuming the string is on the first page. If not, you'd need to
        # find which page the string was found on from get_string_coordinates.
        page = doc[0] 

        # Draw a rectangle for the signature placeholder
        page.draw_rect(signature_rect, color=(1, 0, 0), width=1.5) # Red border

        # Add placeholder text inside the rectangle
        placeholder_text = "Signature Area"
        
        # Center the text within the signature_rect
        text_bbox = page.insert_textbox(signature_rect, placeholder_text, 
                                        fontname="helv", fontsize=10, 
                                        align=fitz.TEXT_ALIGN_CENTER,
                                        set_simple=True) # set_simple=True for basic text

        doc.save(output_pdf_path)
        doc.close()
        print(f"Signature placeholder added to '{input_pdf_path}' and saved to '{output_pdf_path}' successfully.")

    except Exception as e:
        print(f"An error occurred while processing the PDF: {e}")

if __name__ == "__main__":
    input_pdf = "cover_sheet.pdf"
    output_pdf = "signed_cover_sheet_placeholder.pdf"
    # Based on OCR, "PMC/OWNER" is a good candidate for a signature area
    search_term = "CONTRACTORS LOGO"
    
    insert_signature_placeholder(input_pdf, output_pdf, search_term)


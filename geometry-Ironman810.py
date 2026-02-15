import pdfplumber

def extract_all_lines(pdf_path):
    print(f"--- Line Geometry Dump: {pdf_path} ---\n")
    
    with pdfplumber.open(pdf_path) as pdf:
        page = pdf.pages[0]
        all_lines = page.lines
        
        if not all_lines:
            print("No line objects found. The table might be drawn as 'paths' or images.")
            return

        print(f"Found {len(all_lines)} total lines.\n")
        # x0, top = start point | x1, bottom = end point
        print(f"{'Index':<8} {'x0':<10} {'top':<10} {'x1':<10} {'bottom':<10} {'Type':<10}")
        print("-" * 60)

        for i, l in enumerate(all_lines):
            # Identify if it's horizontal or vertical
            l_type = "H" if l['top'] == l['bottom'] else "V"
            print(f"{i:<8} {round(l['x0'], 2):<10} {round(l['top'], 2):<10} {round(l['x1'], 2):<10} {round(l['bottom'], 2):<10} {l_type:<10}")

def get_string_coordinates(pdf_path, search_strings):
    """
    Extracts the bounding box coordinates for specified strings (words or phrases) within a PDF.

    Args:
        pdf_path (str): The path to the PDF file.
        search_strings (list): A list of strings (words or phrases) to search for.

    Returns:
        list: A list of tuples, where each tuple contains (found_string, (x0, top, x1, bottom)).
              Returns an empty list if no strings are found or PDF cannot be opened.
    """
    found_coordinates = []
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                words = page.extract_words()
                
                # Create a list of lowercase words for easier searching
                lower_words = [w['text'].lower() for w in words]

                for search_str in search_strings:
                    search_str_lower = search_str.lower()
                    search_words_split = search_str_lower.split()

                    # Iterate through the extracted words to find the start of a potential match
                    for i in range(len(lower_words)):
                        # Check if the current word matches the first word of the search phrase
                        if lower_words[i] == search_words_split[0]:
                            # Check if the remaining words also match
                            match = True
                            if len(search_words_split) > 1:
                                for j in range(1, len(search_words_split)):
                                    if i + j >= len(lower_words) or lower_words[i + j] != search_words_split[j]:
                                        match = False
                                        break
                            
                            if match:
                                # Found a match for the entire phrase
                                matched_word_objects = words[i : i + len(search_words_split)]
                                
                                # Calculate combined bounding box
                                x0 = min(w['x0'] for w in matched_word_objects)
                                top = min(w['top'] for w in matched_word_objects)
                                x1 = max(w['x1'] for w in matched_word_objects)
                                bottom = max(w['bottom'] for w in matched_word_objects)
                                
                                bbox = (x0, top, x1, bottom)
                                found_coordinates.append((search_str, bbox))
                                # To avoid multiple matches for the same instance,
                                # we can jump ahead in the words list, but for now,
                                # finding all occurrences is fine.
                                # For strict "first occurrence only" or non-overlapping,
                                # more complex logic would be needed.
    except Exception as e:
        print(f"Error processing PDF {pdf_path}: {e}")
    return found_coordinates

if __name__ == "__main__":
    filename = "345.pdf"
    # extract_all_lines(filename) # Commented out for now to focus on new function test

    # Test the new get_string_coordinates function
    pdf_to_search = "cover_sheet.pdf"
    search_terms = ["CONTRACTORS LOGO"]
    
    print(f"\n--- Searching for strings in {pdf_to_search} ---")
    found_coords = get_string_coordinates(pdf_to_search, search_terms)
    
    if found_coords:
        for text, coords in found_coords:
            print(f"Found '{text}' at coordinates: {coords}")
    else:
        print(f"No specified strings found in {pdf_to_search}.")

    filename = "345.pdf"
    extract_all_lines(filename)
import fitz
doc = fitz.open("project_getting_coordinates.pdf")
print(doc[0].rect.width)
import pyhanko.pdf_utils.layout as layout
import pyhanko.pdf_utils.generic as generic

print("--- Items in pyhanko.pdf_utils.layout ---")
print([item for item in dir(layout) if 'Rect' in item or 'Box' in item])

print("\n--- Items in pyhanko.pdf_utils.generic ---")
print([item for item in dir(generic) if 'Rect' in item or 'Box' in item])
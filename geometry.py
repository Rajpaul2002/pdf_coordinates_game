# import pdfplumber

# def extract_all_lines(pdf_path):
#     print(f"--- Line Geometry Dump: {pdf_path} ---\n")
    
#     with pdfplumber.open(pdf_path) as pdf:
#         page = pdf.pages[0]
#         all_lines = page.lines
        
#         if not all_lines:
#             print("No line objects found. The table might be drawn as 'paths' or images.")
#             return

#         print(f"Found {len(all_lines)} total lines.\n")
#         # x0, top = start point | x1, bottom = end point
#         print(f"{'Index':<8} {'x0':<10} {'top':<10} {'x1':<10} {'bottom':<10} {'Type':<10}")
#         print("-" * 60)

#         for i, l in enumerate(all_lines):
#             # Identify if it's horizontal or vertical
#             l_type = "H" if l['top'] == l['bottom'] else "V"
#             print(f"{i:<8} {round(l['x0'], 2):<10} {round(l['top'], 2):<10} {round(l['x1'], 2):<10} {round(l['bottom'], 2):<10} {l_type:<10}")

# if __name__ == "__main__":
#     filename = "Fitup_Base.pdf"
#     extract_all_lines(filename)

import pdfplumber

def extract_all_lines(pdf_path):
    print(f"\n--- Line Geometry Dump: {pdf_path} ---\n")

    with pdfplumber.open(pdf_path) as pdf:
        page = pdf.pages[0]

        lines = []

        # 1️⃣ Real line objects
        for l in page.lines:
            lines.append({
                "x0": l["x0"],
                "y0": l["top"],
                "x1": l["x1"],
                "y1": l["bottom"],
                "source": "LINE"
            })

        # 2️⃣ Thin rectangles → lines
        for r in page.rects:
            width = abs(r["x1"] - r["x0"])
            height = abs(r["bottom"] - r["top"])

            # Horizontal line
            if height < 1:
                lines.append({
                    "x0": r["x0"],
                    "y0": r["top"],
                    "x1": r["x1"],
                    "y1": r["top"],
                    "source": "RECT-H"
                })

            # Vertical line
            elif width < 1:
                lines.append({
                    "x0": r["x0"],
                    "y0": r["top"],
                    "x1": r["x0"],
                    "y1": r["bottom"],
                    "source": "RECT-V"
                })

        # 3️⃣ Curve-based paths
        for c in page.curves:
            for seg in c["segments"]:
                x0, y0, x1, y1 = seg
                lines.append({
                    "x0": x0,
                    "y0": y0,
                    "x1": x1,
                    "y1": y1,
                    "source": "CURVE"
                })

        if not lines:
            print("❌ No drawable lines found.")
            return

        print(f"✅ Found {len(lines)} line segments\n")
        print(f"{'Idx':<5} {'x0':<8} {'y0':<8} {'x1':<8} {'y1':<8} {'Type':<10}")
        print("-" * 55)

        for i, l in enumerate(lines):
            orientation = "H" if abs(l["y0"] - l["y1"]) < 1 else "V"
            print(
                f"{i:<5} "
                f"{round(l['x0'],2):<8} "
                f"{round(l['y0'],2):<8} "
                f"{round(l['x1'],2):<8} "
                f"{round(l['y1'],2):<8} "
                f"{l['source']}-{orientation}"
            )


if __name__ == "__main__":
    extract_all_lines("Fitup_Base.pdf")

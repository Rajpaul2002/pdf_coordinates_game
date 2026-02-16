# import pdfplumber

# def god_debug_lines(pdf_path):
#     with pdfplumber.open(pdf_path) as pdf:
#         page = pdf.pages[0]

#         print("\n==============================")
#         print("🔥 GOD DEBUG MODE: ALL LINES")
#         print("==============================\n")

#         lines = []

#         # PDF line objects
#         for l in page.lines:
#             lines.append((
#                 "LINE",
#                 l["x0"], l["top"], l["x1"], l["bottom"]
#             ))

#         # Rectangles → edges
#         for r in page.rects:
#             w = abs(r["x1"] - r["x0"])
#             h = abs(r["bottom"] - r["top"])

#             if h <= 1:  # horizontal edge
#                 lines.append((
#                     "RECT-H",
#                     r["x0"], r["top"], r["x1"], r["top"]
#                 ))
#             elif w <= 1:  # vertical edge
#                 lines.append((
#                     "RECT-V",
#                     r["x0"], r["top"], r["x0"], r["bottom"]
#                 ))

#         # Separate
#         h_lines = [l for l in lines if abs(l[2] - l[4]) < 1]
#         v_lines = [l for l in lines if abs(l[1] - l[3]) < 1]

#         print("🟦 HORIZONTAL LINES (sorted by Y)")
#         print("-" * 70)
#         for src, x0, y0, x1, y1 in sorted(h_lines, key=lambda x: x[2]):
#             print(
#                 f"{src:<7} y={y0:7.2f}  "
#                 f"x0={x0:7.2f} → x1={x1:7.2f}  "
#                 f"width={x1-x0:7.2f}"
#             )

#         print("\n🟥 VERTICAL LINES (sorted by X)")
#         print("-" * 70)
#         for src, x0, y0, x1, y1 in sorted(v_lines, key=lambda x: x[1]):
#             print(
#                 f"{src:<7} x={x0:7.2f}  "
#                 f"y0={y0:7.2f} → y1={y1:7.2f}  "
#                 f"height={y1-y0:7.2f}"
#             )

#         print("\n==============================")
#         print("🔥 END GOD DEBUG MODE")
#         print("==============================\n")


# if __name__ == "__main__":
#     god_debug_lines("Weld_Base.pdf")


import pdfplumber


# --------------------------------------------------
# Normalize all visible straight lines
# --------------------------------------------------
def get_all_lines(page, tol=1.0):
    lines = []

    # True PDF lines
    for l in page.lines:
        lines.append({
            "x0": l["x0"],
            "x1": l["x1"],
            "top": l["top"],
            "bottom": l["bottom"]
        })

    # Rectangles → lines
    for r in page.rects:
        w = abs(r["x1"] - r["x0"])
        h = abs(r["bottom"] - r["top"])

        # Horizontal edge
        if h <= tol:
            lines.append({
                "x0": r["x0"],
                "x1": r["x1"],
                "top": r["top"],
                "bottom": r["top"]
            })

        # Vertical edge
        elif w <= tol:
            lines.append({
                "x0": r["x0"],
                "x1": r["x0"],
                "top": r["top"],
                "bottom": r["bottom"]
            })

    return lines


# --------------------------------------------------
# FINAL Signature box detection (VERTICAL-WALL BASED)
# --------------------------------------------------
def get_verified_shells(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        page = pdf.pages[0]
        all_lines = get_all_lines(page)

        # 1️⃣ Collect tall vertical lines near bottom
        v_lines = [
            l for l in all_lines
            if abs(l["x0"] - l["x1"]) < 1
            and (l["bottom"] - l["top"]) > 100      # tall = real wall
            and l["bottom"] > page.height * 0.7     # bottom region
        ]

        # Sort left → right
        v_lines = sorted(v_lines, key=lambda l: l["x0"])

        if len(v_lines) < 4:
            return {}

        # 2️⃣ Derive vertical span from walls (KEY FIX)
        ceiling_y = max(l["top"] for l in v_lines)
        floor_y   = min(l["bottom"] for l in v_lines)

        # Safety check
        if floor_y - ceiling_y < 50:
            return {}

        # 3️⃣ Build boxes from adjacent walls
        shells = []
        for i in range(len(v_lines) - 1):
            x0 = v_lines[i]["x0"]
            x1 = v_lines[i + 1]["x0"]

            if 100 < (x1 - x0) < 300:
                shells.append((x0, ceiling_y, x1, floor_y))

        return {
            "SUB CONTRACTOR": shells[0] if len(shells) > 0 else None,
            "CONTRACTOR":     shells[1] if len(shells) > 1 else None,
            "CLIENT":         shells[2] if len(shells) > 2 else None
        }


# --------------------------------------------------
# Run
# --------------------------------------------------
if __name__ == "__main__":
    for i in range(2,14):
        result=get_verified_shells(str(i)+".pdf")
        print(result,i)

    print("\nDetected signature boxes:")
    for k, v in result.items():
        print(f"{k:15}: {v}")


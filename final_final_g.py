import pdfplumber
from utility_get_all_rects import get_all_lines

def get_verified_shells(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        page = pdf.pages[0]

        all_lines = get_all_lines(page)

        # Horizontal lines
        h_lines = sorted(
            [l for l in all_lines if abs(l["top"] - l["bottom"]) < 1],
            key=lambda x: x["top"],
            reverse=True
        )

        if len(h_lines) < 2:
            return {}

        floor_y = h_lines[0]["top"]

        # Skip small rows (date row logic preserved)
        ceiling_y = next(
            l["top"] for l in h_lines
            if floor_y - l["top"] > 50
        )

        # Vertical walls within bounds
        walls = sorted(
            [
                l for l in all_lines
                if abs(l["x0"] - l["x1"]) < 1
                and l["top"] <= ceiling_y + 5
                and l["bottom"] >= floor_y - 5
            ],
            key=lambda x: x["x0"]
        )

        shells = []

        for i in range(len(walls) - 1):
            a, c = walls[i]["x0"], walls[i+1]["x0"]
            if abs(a - c) < 5:
                continue

            box = (a, ceiling_y, c, floor_y)
            text = page.within_bbox(box).extract_text()

            # Zero-text constraint
            if text and text.strip():
                continue

            if 100 < (c - a) < 250:
                shells.append(box)

        return {
            "SUB CONTRACTOR": shells[0] if len(shells) > 0 else None,
            "CONTRACTOR":     shells[1] if len(shells) > 1 else None,
            "CLIENT":         shells[2] if len(shells) > 2 else None
        }


ans=get_verified_shells("Support_Fitup_Report.pdf")
print(ans)
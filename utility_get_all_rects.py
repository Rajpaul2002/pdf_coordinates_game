def get_all_lines(page, tol=1):
    lines = []

    # True PDF lines
    for l in page.lines:
        lines.append({
            "x0": l["x0"], "x1": l["x1"],
            "top": l["top"], "bottom": l["bottom"]
        })

    # Rectangles → lines
    for r in page.rects:
        w = abs(r["x1"] - r["x0"])
        h = abs(r["bottom"] - r["top"])

        # Horizontal rect
        if h <= tol:
            lines.append({
                "x0": r["x0"], "x1": r["x1"],
                "top": r["top"], "bottom": r["top"]
            })

        # Vertical rect
        elif w <= tol:
            lines.append({
                "x0": r["x0"], "x1": r["x0"],
                "top": r["top"], "bottom": r["bottom"]
            })

    # Curves → segments
    for c in page.curves:
        for x0, y0, x1, y1 in c["segments"]:
            lines.append({
                "x0": x0, "x1": x1,
                "top": y0, "bottom": y1
            })

    return lines



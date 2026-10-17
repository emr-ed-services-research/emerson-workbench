# -*- coding: utf-8 -*-
"""Clone Tom's slide-7 table and rebuild it to arbitrary shape."""
import copy
from pptx.util import Emu, Pt

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"


def _tbl_of(frame):
    return frame._element.find(".//" + A + "tbl")


def clone_table(donor_frame, dst_slide, left, top, width, height):
    el = copy.deepcopy(donor_frame._element)
    dst_slide.shapes._spTree.append(el)
    for sh in dst_slide.shapes:
        if sh._element is el:
            sh.left, sh.top, sh.width, sh.height = (
                Emu(left), Emu(top), Emu(width), Emu(height))
            return sh
    raise RuntimeError("clone failed")


def reshape(frame, ncols, nrows, col_widths, row_height):
    """Donor is 4 cols x 8 rows. Trim/extend to ncols x nrows."""
    tbl = _tbl_of(frame)
    grid = tbl.find(A + "tblGrid")
    cols = grid.findall(A + "gridCol")
    rows = tbl.findall(A + "tr")

    # columns
    while len(cols) > ncols:
        grid.remove(cols[-1])
        for tr in rows:
            tcs = tr.findall(A + "tc")
            tr.remove(tcs[-1])
        cols = grid.findall(A + "gridCol")
    while len(cols) < ncols:
        grid.append(copy.deepcopy(cols[-1]))
        for tr in rows:
            tcs = tr.findall(A + "tc")
            tr.append(copy.deepcopy(tcs[-1]))
        cols = grid.findall(A + "gridCol")
    for c, w in zip(cols, col_widths):
        c.set("w", str(int(w)))

    # rows — clone row 1 (a body row) as the template
    rows = tbl.findall(A + "tr")
    body_tmpl = rows[1] if len(rows) > 1 else rows[0]
    while len(tbl.findall(A + "tr")) > nrows:
        tbl.remove(tbl.findall(A + "tr")[-1])
    while len(tbl.findall(A + "tr")) < nrows:
        tbl.append(copy.deepcopy(body_tmpl))
    for tr in tbl.findall(A + "tr"):
        tr.set("h", str(int(row_height)))
    return frame


def fill(frame, data, size=9.0, bold_header=True, margins=38100):
    """data: list of rows, each a list of cell strings. Row 0 is the header."""
    tbl = frame.table
    for ri, row in enumerate(data):
        for ci, text in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.margin_left = Emu(margins)
            cell.margin_right = Emu(margins)
            cell.margin_top = Emu(int(margins / 2))
            cell.margin_bottom = Emu(int(margins / 2))
            tf = cell.text_frame
            for p in list(tf.paragraphs)[1:]:
                p._p.getparent().remove(p._p)
            p0 = tf.paragraphs[0]
            base = p0.runs[0] if p0.runs else None
            name = base.font.name if base is not None else "Arial"
            try:
                colr = base.font.color.rgb if base is not None else None
            except Exception:
                colr = None
            for r in list(p0.runs):
                r._r.getparent().remove(r._r)
            run = p0.add_run()
            run.text = text
            run.font.name = name or "Arial"
            run.font.size = Pt(size)
            run.font.bold = True if (ri == 0 and bold_header) else False
            if colr is not None:
                run.font.color.rgb = colr
    return frame


def build(donor_frame, dst_slide, data, box, size=9.0, col_fracs=None):
    left, top, width, height = box
    ncols = len(data[0])
    nrows = len(data)
    if col_fracs is None:
        col_fracs = [1.0 / ncols] * ncols
    widths = [int(width * f) for f in col_fracs]
    widths[-1] = width - sum(widths[:-1])
    rh = int(height / nrows)
    f = clone_table(donor_frame, dst_slide, left, top, width, height)
    reshape(f, ncols, nrows, widths, rh)
    fill(f, data, size=size)
    return f

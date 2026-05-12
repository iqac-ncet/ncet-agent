# utils/doc_builder.py
# ============================================================
# Word Document Builder for NCET Activity Reports
# Generates fully formatted .docx with images + NAAC tables
# ============================================================

import io
import base64
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from PIL import Image as PILImage
from config.naac_mapping import PO_DESCRIPTIONS, SDG_DESCRIPTIONS, COLOR_THEMES


def hex_to_rgb(hex_color: str) -> RGBColor:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return RGBColor(r, g, b)


def set_cell_background(cell, fill_hex: str):
    """Set table cell background color via XML."""
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  fill_hex.lstrip("#"))
    tcPr.append(shd)


def set_cell_border(cell, **kwargs):
    """Set individual cell borders."""
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for side in ["top", "bottom", "left", "right"]:
        border = OxmlElement(f"w:{side}")
        border.set(qn("w:val"),   kwargs.get(f"{side}_style", "single"))
        border.set(qn("w:sz"),    str(kwargs.get(f"{side}_sz",  6)))
        border.set(qn("w:color"), kwargs.get(f"{side}_color", "1F4E79").lstrip("#"))
        tcBorders.append(border)
    tcPr.append(tcBorders)


def add_colored_paragraph(doc, text: str, color_hex: str,
                           bold=False, font_size=22,
                           align=WD_ALIGN_PARAGRAPH.LEFT,
                           space_before=6, space_after=6):
    para = doc.add_paragraph()
    para.alignment = align
    para.paragraph_format.space_before = Pt(space_before)
    para.paragraph_format.space_after  = Pt(space_after)
    run = para.add_run(text)
    run.bold           = bold
    run.font.size      = Pt(font_size)
    run.font.color.rgb = hex_to_rgb(color_hex)
    return para


def add_kv_table(doc, rows: list[tuple], theme: dict):
    """Add a key-value details table."""
    table = doc.add_table(rows=0, cols=2)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.LEFT

    for i, (label, value) in enumerate(rows):
        row  = table.add_row()
        cell_l, cell_r = row.cells

        # Label cell
        cell_l.width = Cm(6)
        run_l = cell_l.paragraphs[0].add_run(label)
        run_l.bold = True
        run_l.font.size = Pt(10)
        run_l.font.color.rgb = hex_to_rgb(theme["primary"])
        set_cell_background(cell_l, "EEF6FF" if i % 2 == 0 else "DCEEFB")

        # Value cell
        run_r = cell_r.paragraphs[0].add_run(str(value))
        run_r.font.size = Pt(10)
        set_cell_background(cell_r, "FFFFFF" if i % 2 == 0 else "F5F9FF")

    return table


def add_section_header(doc, text: str, color_hex: str, level=1):
    """Add a bold coloured section header with bottom border."""
    para = doc.add_paragraph()
    para.paragraph_format.space_before = Pt(12)
    para.paragraph_format.space_after  = Pt(4)
    run = para.add_run(text)
    run.bold           = True
    run.font.size      = Pt(13 if level == 1 else 11)
    run.font.color.rgb = hex_to_rgb(color_hex)

    # Bottom border
    pPr  = para._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"),   "single")
    bottom.set(qn("w:sz"),    "6")
    bottom.set(qn("w:color"), color_hex.lstrip("#"))
    pBdr.append(bottom)
    pPr.append(pBdr)
    return para


def add_banner(doc, title: str, subtitle: str, theme: dict):
    """Add a dark full-width title banner table."""
    table = doc.add_table(rows=1, cols=1)
    cell  = table.cell(0, 0)
    set_cell_background(cell, theme["primary"])
    set_cell_border(cell,
        top_color=theme["accent"], bottom_color=theme["accent"],
        left_color=theme["accent"], right_color=theme["accent"], top_sz=8)

    p1 = cell.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p1.add_run(title.upper())
    r1.bold = True
    r1.font.size = Pt(16)
    r1.font.color.rgb = hex_to_rgb("FFFFFF")

    p2 = cell.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = p2.add_run(subtitle)
    r2.font.size = Pt(11)
    r2.font.color.rgb = hex_to_rgb("CCCCCC")
    r2.italic = True

    return table


def add_images_grid(doc, images_b64: list[dict], max_width_inches=6.5):
    """Add images in a responsive grid (2 per row)."""
    if not images_b64:
        return

    # Convert base64 to PIL, resize, save to BytesIO
    pil_images = []
    for img_data in images_b64:
        try:
            raw   = base64.b64decode(img_data["data"])
            img   = PILImage.open(io.BytesIO(raw)).convert("RGB")
            buf   = io.BytesIO()
            img.save(buf, format="JPEG")
            buf.seek(0)
            pil_images.append(buf)
        except Exception as e:
            print(f"⚠️  Could not process image: {e}")

    if not pil_images:
        return

    # Layout: up to 2 per row
    cols = min(2, len(pil_images))
    img_width = Inches(max_width_inches / cols)

    for i in range(0, len(pil_images), cols):
        row_imgs = pil_images[i:i + cols]
        table = doc.add_table(rows=1, cols=cols)
        for j, buf in enumerate(row_imgs):
            cell = table.cell(0, j)
            cell.paragraphs[0].add_run().add_picture(buf, width=img_width)
            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph()


def add_colored_box(doc, title: str, items: list[str], theme: dict, box_color_hex: str):
    """Add a colored outcomes box with title and bullet items."""
    table = doc.add_table(rows=2, cols=1)

    # Title row
    title_cell = table.cell(0, 0)
    set_cell_background(title_cell, box_color_hex)
    p = title_cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(title)
    r.bold = True
    r.font.size = Pt(11)
    r.font.color.rgb = hex_to_rgb("FFFFFF")

    # Body row
    body_cell = table.cell(1, 0)
    set_cell_background(body_cell, "F0F8FF")
    for item in items:
        p = body_cell.add_paragraph(f"● {item}")
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after  = Pt(2)
        for run in p.runs:
            run.font.size = Pt(10)

    return table


def add_signature_block(doc, signatories: list[dict], theme: dict):
    """Add a signature table at the bottom."""
    cols = len(signatories)
    table = doc.add_table(rows=1, cols=cols)
    table.style = "Table Grid"

    for i, sig in enumerate(signatories):
        cell = table.cell(0, i)
        set_cell_background(cell, "EEF6FF" if i < cols - 1 else "FFF8E1")

        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.add_run("\n\n\n")  # Space for signature

        line = cell.add_paragraph("_" * 20)
        line.alignment = WD_ALIGN_PARAGRAPH.CENTER

        name = cell.add_paragraph(sig.get("name", ""))
        name.alignment = WD_ALIGN_PARAGRAPH.CENTER
        name.runs[0].bold = True if name.runs else None

        role = cell.add_paragraph(sig.get("role", ""))
        role.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in role.runs:
            r.font.size = Pt(9)

        inst = cell.add_paragraph(sig.get("institution", "NCET, Bengaluru"))
        inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in inst.runs:
            r.font.size = Pt(9)

    return table

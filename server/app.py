# server/app.py
# ============================================================
# NCET IQAC Activity Report Generator — Flask Server
# Receives webhook from Google Apps Script
# Calls Claude API, builds .docx, returns the file
# ============================================================

import os, io, json, base64, logging
from flask import Flask, request, send_file, jsonify
import anthropic
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

# Add parent directory to path
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config.naac_mapping import (
    EVENT_TYPE_MAPPING, PO_DESCRIPTIONS, SDG_DESCRIPTIONS,
    COLOR_THEMES
)
from utils.doc_builder import (
    add_banner, add_section_header, add_kv_table,
    add_images_grid, add_colored_box, add_signature_block,
    add_colored_paragraph, hex_to_rgb
)

# ─── Setup ───────────────────────────────────────────────────
logging.basicConfig(level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

app = Flask(__name__)

ANTHROPIC_CLIENT = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
SECRET_KEY       = os.environ.get("NCET_SECRET_KEY", "NCET_IQAC_2026")


# ─── ROUTE: Health Check ──────────────────────────────────────
@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "NCET Activity Report Agent is running ✅"})


# ─── ROUTE: Generate Report ───────────────────────────────────
@app.route("/generate", methods=["POST"])
def generate_report():
    try:
        payload   = request.get_json(force=True)
        secret    = payload.get("secret", "")
        form_data = payload.get("form_data", {})
        images    = payload.get("images", [])

        # Security check
        if secret != SECRET_KEY:
            logger.warning("Unauthorized request — wrong secret key")
            return jsonify({"error": "Unauthorized"}), 401

        logger.info(f"Generating report for: {form_data.get('event_title', 'Unknown')}")

        # STEP 1: Extract structured data using Claude Vision
        event_data = extract_event_data(form_data, images)
        logger.info(f"Event type detected: {event_data.get('event_type')}")

        # STEP 2: Generate narrative text
        text_data = generate_narratives(event_data)
        logger.info("Narratives generated")

        # STEP 3: Build the Word document
        docx_bytes = build_activity_report(event_data, text_data, images)
        logger.info("Document built successfully")

        # Return .docx file as binary response
        return send_file(
            io.BytesIO(docx_bytes),
            mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            as_attachment=True,
            download_name=f"NCET_ActivityReport_{event_data.get('date','')}.docx"
        )

    except Exception as e:
        logger.error(f"Error generating report: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


# ─── STEP 1: Extract Event Data via Claude Vision ─────────────
def extract_event_data(form_data: dict, images: list) -> dict:
    """
    Use Claude to analyze images + form text and return structured JSON.
    """
    content = []

    # System prompt
    content.append({"type": "text", "text": f"""
You are an IQAC documentation expert at Nagarjuna College of Engineering & Technology (NCET),
Bengaluru — a NAAC A+ autonomous institution affiliated to VTU.

Analyze the images (posters, certificates, event photos) and the form description below.
Extract complete event details and return ONLY a valid JSON object.

FORM DATA:
{json.dumps(form_data, indent=2, default=str)}

Return this exact JSON structure (fill all fields you can determine):
{{
  "event_title": "",
  "event_type": "expert_lecture | alumni_talk | industrial_visit | hackathon | cultural_event | fdp | research_publication | paper_presentation | sdp | health_awareness | reviewer_certificate | other",
  "organizing_dept": "",
  "organizing_bodies": [],
  "date": "",
  "date_range": "",
  "time": "",
  "venue": "",
  "mode": "Offline | Online | Hybrid",
  "level": "Institutional | State Level | National | International",
  "resource_persons": [
    {{"name": "", "designation": "", "institution": "", "expertise": ""}}
  ],
  "participants": {{
    "departments": [],
    "year_semester": "",
    "count": ""
  }},
  "key_topics": [],
  "result_or_award": "",
  "certificate_details": {{
    "cert_number": "",
    "issuing_body": "",
    "signatories": []
  }},
  "objectives": [],
  "outcomes_direct": [],
  "outcomes_indirect": [],
  "enclosures": [],
  "academic_year": "2025-26",
  "naac_relevance_notes": ""
}}

Important: Return ONLY the JSON. No explanation, no markdown.
"""})

    # Add images to the message
    for img in images[:5]:  # Max 5 images
        try:
            content.append({
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": img.get("mime_type", "image/jpeg"),
                    "data": img["data"]
                }
            })
        except Exception as e:
            logger.warning(f"Could not add image to Claude request: {e}")

    response = ANTHROPIC_CLIENT.messages.create(
        model="claude-opus-4-5",
        max_tokens=3000,
        messages=[{"role": "user", "content": content}]
    )

    raw = response.content[0].text.strip()
    # Clean any accidental markdown fences
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip().rstrip("```").strip()

    event_data = json.loads(raw)
    logger.info(f"Claude extracted event_type: {event_data.get('event_type')}")
    return event_data


# ─── STEP 2: Generate Narrative Text ─────────────────────────
def generate_narratives(event_data: dict) -> dict:
    """
    Use Claude to write newsletter, NAAC narratives, and pull quotes.
    """
    # Get NAAC mapping for this event type
    event_type = event_data.get("event_type", "other")
    mapping    = EVENT_TYPE_MAPPING.get(event_type, EVENT_TYPE_MAPPING["expert_lecture"])

    prompt = f"""
You are the IQAC Head at NCET, Bengaluru (NAAC A+ autonomous institution under VTU).
Write professional activity report content in formal institutional tone.

EVENT DATA:
{json.dumps(event_data, indent=2)}

NAAC MAPPING FOR THIS EVENT TYPE ({mapping['label']}):
- POs: {mapping['pos']}
- SDGs: {mapping['sdgs']}
- NAAC Criteria: {mapping['naac_criteria']}

Write and return ONLY valid JSON with these exact keys:

{{
  "newsletter_headline": "One impactful headline (max 15 words, ALL CAPS)",
  "newsletter_subheadline": "Descriptive subtitle (max 20 words)",
  "newsletter_intro_para": "Opening paragraph (100 words) — who, what, when, where",
  "newsletter_body_para1": "Second paragraph (100 words) — what happened, key highlights",
  "newsletter_body_para2": "Third paragraph (80 words) — impact, takeaways",
  "newsletter_closing_para": "Closing paragraph (60 words) — institutional pride",
  "iqac_pull_quote": "Inspiring institutional quote (40-50 words) about this achievement",
  "po_attainment_notes": {{
    "PO X": "One sentence explaining how this PO was attained"
  }},
  "sdg_relevance_notes": {{
    "SDG X": "One sentence explaining SDG relevance"
  }},
  "naac_criteria_notes": {{
    "C X.X.X": "One sentence explaining evidence for this criteria"
  }},
  "direct_outcomes": ["List of 5-6 direct outcomes as strings"],
  "indirect_outcomes": ["List of 4-5 indirect outcomes as strings"]
}}

Return ONLY valid JSON.
"""

    response = ANTHROPIC_CLIENT.messages.create(
        model="claude-opus-4-5",
        max_tokens=4000,
        system="You are an expert IQAC documentation writer. Return only valid JSON.",
        messages=[{"role": "user", "content": prompt}]
    )

    raw = response.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip().rstrip("```").strip()

    return json.loads(raw)


# ─── STEP 3: Build Word Document ──────────────────────────────
def build_activity_report(event_data: dict, text_data: dict,
                           images: list) -> bytes:
    """
    Assemble the complete Word document and return as bytes.
    """
    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin    = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin   = Inches(0.9)
        section.right_margin  = Inches(0.9)

    # Get color theme
    event_type = event_data.get("event_type", "expert_lecture")
    mapping    = EVENT_TYPE_MAPPING.get(event_type,
                    EVENT_TYPE_MAPPING["expert_lecture"])
    theme      = COLOR_THEMES.get(mapping["color_theme"], COLOR_THEMES["BLUE"])

    # ── HEADER INFO ──────────────────────────────────────────
    hdr = doc.sections[0].header
    hdr_para = hdr.paragraphs[0] if hdr.paragraphs else hdr.add_paragraph()
    hdr_para.text = ("NAGARJUNA COLLEGE OF ENGINEERING & TECHNOLOGY  |  "
                     "IQAC  |  Activity Report  |  2025–26")
    hdr_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in hdr_para.runs:
        run.font.size = Pt(8.5)

    # ── TITLE BANNER ─────────────────────────────────────────
    add_banner(doc,
        title    = event_data.get("event_title", ""),
        subtitle = f"{event_data.get('date','')}  |  {event_data.get('venue','')}  |  {event_data.get('organizing_dept','')}",
        theme    = theme
    )
    doc.add_paragraph()

    # ── PART I: NEWSLETTER ───────────────────────────────────
    add_section_header(doc, "PART – I: NEWSLETTER REPORT", theme["secondary"])

    # Headline box
    hl_para = doc.add_paragraph()
    hl_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = hl_para.add_run(text_data.get("newsletter_headline", ""))
    r.bold = True
    r.font.size = Pt(14)
    r.font.color.rgb = hex_to_rgb(theme["primary"])

    sub = doc.add_paragraph(text_data.get("newsletter_subheadline", ""))
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in sub.runs:
        run.italic = True
        run.font.size = Pt(11)

    doc.add_paragraph()

    # Images grid
    add_images_grid(doc, images)

    # Newsletter body
    for key in ["newsletter_intro_para", "newsletter_body_para1",
                "newsletter_body_para2", "newsletter_closing_para"]:
        text = text_data.get(key, "")
        if text:
            p = doc.add_paragraph(text)
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after  = Pt(4)
            for run in p.runs:
                run.font.size = Pt(11)

    # Pull quote
    doc.add_paragraph()
    quote_para = doc.add_paragraph()
    quote_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    q = quote_para.add_run(f'"{text_data.get("iqac_pull_quote", "")}"')
    q.italic = True
    q.font.size = Pt(11)
    attr = quote_para.add_run("\n— IQAC, Nagarjuna College of Engineering & Technology")
    attr.bold = True
    attr.font.size = Pt(10)
    attr.font.color.rgb = hex_to_rgb(theme["primary"])

    doc.add_paragraph()

    # ── PART II: NAAC / NBA DOCUMENTATION ───────────────────
    add_section_header(doc, "PART – II: NAAC / NBA DOCUMENTATION REPORT", theme["primary"])

    # 1. Event Details
    add_section_header(doc, "1.  Event Details", theme["secondary"], level=2)
    resource = event_data.get("resource_persons", [{}])
    rp = resource[0] if resource else {}
    add_kv_table(doc, [
        ("Name of the Activity",     event_data.get("event_title", "")),
        ("Category of Event",        mapping["label"]),
        ("Organizing Department",    event_data.get("organizing_dept", "")),
        ("Organizing Bodies",        ", ".join(event_data.get("organizing_bodies", []))),
        ("Date",                     event_data.get("date", event_data.get("date_range", ""))),
        ("Time",                     event_data.get("time", "")),
        ("Venue",                    event_data.get("venue", "")),
        ("Mode",                     event_data.get("mode", "Offline")),
        ("Level",                    event_data.get("level", "")),
        ("Resource Person",          rp.get("name", "")),
        ("Designation",              rp.get("designation", "")),
        ("Institution",              rp.get("institution", "")),
        ("Result / Award",           event_data.get("result_or_award", "—")),
        ("Academic Year",            event_data.get("academic_year", "2025–26")),
    ], theme)

    doc.add_paragraph()

    # 2. Participant Details
    add_section_header(doc, "2.  Participant Details", theme["secondary"], level=2)
    participants = event_data.get("participants", {})
    add_kv_table(doc, [
        ("Target Departments",  ", ".join(participants.get("departments", []))),
        ("Year / Semester",     participants.get("year_semester", "")),
        ("Approx. Count",       participants.get("count", "As per attendance sheet")),
    ], theme)

    doc.add_paragraph()

    # 3. Key Topics
    add_section_header(doc, "3.  Key Topics Covered", theme["secondary"], level=2)
    for i, topic in enumerate(event_data.get("key_topics", []), 1):
        p = doc.add_paragraph(f"{i}. {topic}")
        p.paragraph_format.left_indent = Inches(0.3)
        for run in p.runs:
            run.font.size = Pt(10.5)

    doc.add_paragraph()

    # 4. POs Attained
    add_section_header(doc, "4.  Programme Outcomes (POs) Attained", theme["secondary"], level=2)
    po_notes = text_data.get("po_attainment_notes", {})
    po_rows = []
    for po in mapping["pos"]:
        desc  = PO_DESCRIPTIONS.get(po, "")[:60] + "..."
        note  = po_notes.get(po, "High (3)")
        po_rows.append((po, f"{desc}\n→ {note}"))
    add_kv_table(doc, po_rows, theme)

    doc.add_paragraph()

    # 5. SDGs
    add_section_header(doc, "5.  Sustainable Development Goals (SDGs)", theme["secondary"], level=2)
    sdg_notes = text_data.get("sdg_relevance_notes", {})
    sdg_rows  = []
    for sdg in mapping["sdgs"]:
        name  = SDG_DESCRIPTIONS.get(sdg, "")
        note  = sdg_notes.get(sdg, "Relevant to this activity.")
        sdg_rows.append((f"{sdg} – {name}", note))
    add_kv_table(doc, sdg_rows, theme)

    doc.add_paragraph()

    # 6. NAAC Criteria Mapping
    add_section_header(doc, "6.  NAAC Criteria Mapping", theme["secondary"], level=2)
    naac_notes = text_data.get("naac_criteria_notes", {})
    naac_rows  = []
    for crit in mapping["naac_criteria"]:
        note = naac_notes.get(crit, "Evidence provided through this activity.")
        naac_rows.append((crit, note))
    add_kv_table(doc, naac_rows, theme)

    doc.add_paragraph()

    # 7. Outcomes
    add_section_header(doc, "7.  Outcomes of the Event", theme["secondary"], level=2)
    add_colored_box(doc, "DIRECT OUTCOMES",
                    text_data.get("direct_outcomes", []), theme, theme["primary"])
    doc.add_paragraph()
    add_colored_box(doc, "INDIRECT OUTCOMES / BROADER IMPACT",
                    text_data.get("indirect_outcomes", []), theme, theme["secondary"])

    doc.add_paragraph()

    # 8. Enclosures
    add_section_header(doc, "8.  List of Enclosures / Evidence", theme["secondary"], level=2)
    enclosures = event_data.get("enclosures", [
        "Event photographs (attached)",
        "Attendance sheet of participants",
        "Event poster / circular",
        "Feedback forms (to be compiled)"
    ])
    for i, enc in enumerate(enclosures, 1):
        p = doc.add_paragraph(f"{i}. {enc}")
        p.paragraph_format.left_indent = Inches(0.3)
        for run in p.runs:
            run.font.size = Pt(10.5)

    doc.add_paragraph()

    # 9. Signature Block
    add_section_header(doc, "9.  Prepared & Certified By", theme["secondary"], level=2)
    add_signature_block(doc, [
        {"name": "Event Coordinator",  "role": event_data.get("organizing_dept",""), "institution": "NCET, Bengaluru"},
        {"name": "Head of Department", "role": event_data.get("organizing_dept",""), "institution": "NCET, Bengaluru"},
        {"name": "Dr. Yogeesha H C",   "role": "Head, IQAC",                         "institution": "NCET, Bengaluru"},
    ], theme)

    doc.add_paragraph()
    date_para = doc.add_paragraph("Date: _______________     Place: Bengaluru     Seal:")
    for run in date_para.runs:
        run.font.size = Pt(10)

    # Serialize to bytes
    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.getvalue()


# ─── RUN ──────────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)

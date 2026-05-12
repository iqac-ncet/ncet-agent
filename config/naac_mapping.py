# config/naac_mapping.py
# ============================================================
# NAAC / NBA / SDG Mapping Configuration for NCET IQAC
# Maps event types to POs, SDGs, NAAC Criteria automatically
# ============================================================

EVENT_TYPE_MAPPING = {

    "expert_lecture": {
        "label": "Expert / Guest Lecture",
        "pos": ["PO 9", "PO 10", "PO 12"],
        "sdgs": ["SDG 4", "SDG 8", "SDG 17"],
        "naac_criteria": ["C 5.1.3", "C 5.3.2"],
        "nba_criteria": ["Criterion 5 – Student Co-curricular Activities"],
        "color_theme": "BLUE",
    },

    "alumni_talk": {
        "label": "Distinguished Alumni Talk",
        "pos": ["PO 9", "PO 10", "PO 11", "PO 12"],
        "sdgs": ["SDG 4", "SDG 8", "SDG 10", "SDG 17"],
        "naac_criteria": ["C 5.1.3", "C 5.3.2", "C 5.4.1", "C 5.4.2"],
        "nba_criteria": ["Criterion 5.4 – Alumni Engagement", "Criterion 5.5 – Co-curricular"],
        "color_theme": "ORANGE_NAVY",
    },

    "industrial_visit": {
        "label": "Industrial / Field Visit",
        "pos": ["PO 1", "PO 2", "PO 5", "PO 9", "PO 10", "PO 12"],
        "sdgs": ["SDG 4", "SDG 8", "SDG 9", "SDG 17"],
        "naac_criteria": ["C 1.3.2", "C 3.7.1", "C 5.1.3"],
        "nba_criteria": ["Criterion 5.3 – Industry Interaction", "Criterion 5.5"],
        "color_theme": "CISCO_BLUE",
    },

    "hackathon": {
        "label": "Hackathon / Competition",
        "pos": ["PO 1", "PO 2", "PO 3", "PO 4", "PO 5", "PO 9", "PO 10", "PO 12"],
        "sdgs": ["SDG 4", "SDG 8", "SDG 9", "SDG 17"],
        "naac_criteria": ["C 5.3.1", "C 5.3.2"],
        "nba_criteria": ["Criterion 5.3 – Awards in Technical Events"],
        "color_theme": "TECH_RED",
    },

    "cultural_event": {
        "label": "Cultural / Co-curricular Event",
        "pos": ["PO 6", "PO 9", "PO 10", "PO 11", "PO 12"],
        "sdgs": ["SDG 4", "SDG 10", "SDG 11", "SDG 17"],
        "naac_criteria": ["C 5.3.1", "C 5.3.2"],
        "nba_criteria": ["Criterion 5.6 – Awards in Cultural Activities"],
        "color_theme": "GOLD_MAROON",
    },

    "fdp": {
        "label": "Faculty Development Programme (FDP)",
        "pos": ["PO 10", "PO 12"],
        "sdgs": ["SDG 4", "SDG 8", "SDG 17"],
        "naac_criteria": ["C 6.3.2", "C 6.3.3"],
        "nba_criteria": ["Criterion 7 – Faculty R&D"],
        "color_theme": "GREEN",
    },

    "research_publication": {
        "label": "Research Paper / Journal Publication",
        "pos": ["PO 1", "PO 2", "PO 3", "PO 4", "PO 10", "PO 12"],
        "sdgs": ["SDG 4", "SDG 9", "SDG 17"],
        "naac_criteria": ["C 3.3.1", "C 3.3.2", "C 3.7.1"],
        "nba_criteria": ["Criterion 6 – Faculty Contributions", "Criterion 7 – R&D"],
        "color_theme": "DEEP_TEAL",
    },

    "paper_presentation": {
        "label": "Research Paper Presentation at Conference",
        "pos": ["PO 1", "PO 2", "PO 10", "PO 12"],
        "sdgs": ["SDG 4", "SDG 9", "SDG 17"],
        "naac_criteria": ["C 3.3.1", "C 3.3.2"],
        "nba_criteria": ["Criterion 6.3 – Faculty Publications"],
        "color_theme": "DEEP_BLUE",
    },

    "sdp": {
        "label": "Student Development Programme (SDP)",
        "pos": ["PO 1", "PO 2", "PO 3", "PO 5", "PO 9", "PO 10", "PO 12"],
        "sdgs": ["SDG 4", "SDG 8", "SDG 9", "SDG 17"],
        "naac_criteria": ["C 1.3.2", "C 1.2.1", "C 3.7.1", "C 5.1.3"],
        "nba_criteria": ["Criterion 5.5", "Criterion 3.3"],
        "color_theme": "PURPLE_TECH",
    },

    "health_awareness": {
        "label": "Health / Wellness Awareness Programme",
        "pos": ["PO 6", "PO 9", "PO 10", "PO 12"],
        "sdgs": ["SDG 3", "SDG 4", "SDG 10", "SDG 17"],
        "naac_criteria": ["C 5.1.3", "C 5.3.2", "C 7.1.2"],
        "nba_criteria": ["Criterion 5.5"],
        "color_theme": "GREEN_MEDICAL",
    },

    "reviewer_certificate": {
        "label": "Journal Reviewer / Recognition",
        "pos": ["PO 12"],
        "sdgs": ["SDG 4", "SDG 17"],
        "naac_criteria": ["C 3.1.3"],
        "nba_criteria": ["Criterion 6.3 – Faculty Recognition"],
        "color_theme": "FOREST_GREEN",
    },
}

# ─── PO Full Names ────────────────────────────────────────────
PO_DESCRIPTIONS = {
    "PO 1" : "Engineering Knowledge — Apply knowledge of mathematics, science, engineering fundamentals and an engineering specialization.",
    "PO 2" : "Problem Analysis — Identify, formulate, review research literature, and analyze complex engineering problems.",
    "PO 3" : "Design/Development of Solutions — Design solutions for complex engineering problems and design system components.",
    "PO 4" : "Conduct Investigations — Use research-based knowledge and research methods including design of experiments.",
    "PO 5" : "Modern Tool Usage — Create, select, and apply appropriate techniques, resources, and modern engineering and IT tools.",
    "PO 6" : "The Engineer and Society — Apply reasoning informed by contextual knowledge to assess societal, health, safety, legal, and cultural issues.",
    "PO 7" : "Environment and Sustainability — Understand the impact of professional engineering solutions in societal and environmental contexts.",
    "PO 8" : "Ethics — Apply ethical principles and commit to professional ethics and responsibilities.",
    "PO 9" : "Individual and Team Work — Function effectively as an individual, and as a member or leader in diverse teams.",
    "PO 10": "Communication Skills — Communicate effectively on complex engineering activities with the engineering community and society.",
    "PO 11": "Project Management and Finance — Demonstrate knowledge and understanding of engineering and management principles.",
    "PO 12": "Life-long Learning — Recognize the need for, and have the preparation and ability to engage in independent and life-long learning.",
}

# ─── SDG Full Names ───────────────────────────────────────────
SDG_DESCRIPTIONS = {
    "SDG 1" : "No Poverty",
    "SDG 3" : "Good Health and Well-Being",
    "SDG 4" : "Quality Education",
    "SDG 7" : "Affordable and Clean Energy",
    "SDG 8" : "Decent Work and Economic Growth",
    "SDG 9" : "Industry, Innovation and Infrastructure",
    "SDG 10": "Reduced Inequalities",
    "SDG 11": "Sustainable Cities and Communities",
    "SDG 13": "Climate Action",
    "SDG 16": "Peace, Justice and Strong Institutions",
    "SDG 17": "Partnerships for the Goals",
}

# ─── Color Themes ─────────────────────────────────────────────
COLOR_THEMES = {
    "BLUE"          : {"primary": "1F4E79", "secondary": "2E75B6", "light": "D6E4F0", "accent": "C9A227"},
    "ORANGE_NAVY"   : {"primary": "1A1A6E", "secondary": "E65100", "light": "FFF3E0", "accent": "C9A227"},
    "CISCO_BLUE"    : {"primary": "0D274D", "secondary": "1BA0D7", "light": "D6F0FA", "accent": "C9A227"},
    "TECH_RED"      : {"primary": "0A0A1A", "secondary": "CC2200", "light": "FDECEA", "accent": "C9A227"},
    "GOLD_MAROON"   : {"primary": "0D1B2A", "secondary": "B8860B", "light": "FFF8E1", "accent": "C9A227"},
    "GREEN"         : {"primary": "1B5E20", "secondary": "2E7D32", "light": "E8F5E9", "accent": "C9A227"},
    "DEEP_TEAL"     : {"primary": "004B5A", "secondary": "006D7F", "light": "D0EBF0", "accent": "C9A227"},
    "DEEP_BLUE"     : {"primary": "1A2A6C", "secondary": "2E75B6", "light": "D6E4F0", "accent": "E65100"},
    "PURPLE_TECH"   : {"primary": "1A0040", "secondary": "6A0DAD", "light": "EDE7F6", "accent": "C9A227"},
    "GREEN_MEDICAL" : {"primary": "1B4332", "secondary": "2D6A4F", "light": "D8F3DC", "accent": "E85D04"},
    "FOREST_GREEN"  : {"primary": "1B5E20", "secondary": "2E7D32", "light": "E8F5E9", "accent": "B8860B"},
}

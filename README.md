# NCET IQAC — Automated Activity Report Generator
## Complete Setup Guide

---

## ARCHITECTURE OVERVIEW

```
Faculty submits Google Form  
         ↓
Google Apps Script (trigger on submit)
         ↓  downloads images from Drive
         ↓  calls your server with JSON payload
         ↓
Flask Server / Google Colab
         ↓  Claude Vision → extracts event details
         ↓  Claude Text   → generates narratives
         ↓  python-docx   → builds Word document
         ↓
Google Drive (auto-saved)  +  Email (auto-sent)
```

---

## STEP-BY-STEP SETUP

### STEP 1 — Create the Google Form

Go to forms.google.com → Create new form titled:
**"NCET IQAC Activity Report Submission"**

Add these questions (exact names matter for the script):

| Question | Type | Required |
|---|---|---|
| Your Name | Short text | ✅ |
| Your Email | Short text | ✅ |
| Your Department | Dropdown (CSE/ISE/MBA/ECE/etc.) | ✅ |
| Event / Activity Title | Short text | ✅ |
| Event Type | Dropdown (Expert Lecture/Alumni Talk/Industrial Visit/Hackathon/FDP/Cultural/Research/SDP/Health/Other) | ✅ |
| Date of Event | Date | ✅ |
| Time | Short text | ✅ |
| Venue | Short text | ✅ |
| Resource Person / Speaker Name | Short text | No |
| Speaker Designation & Institution | Short text | No |
| Number of Participants | Short text | No |
| Key Topics Covered | Paragraph | No |
| Brief Description / Highlights | Paragraph | ✅ |
| Result / Award (if any) | Short text | No |
| Upload Photos (max 5) | File upload (images, max 5 files) | No |
| Upload Certificate / Poster | File upload (images, max 1 file) | No |

**Settings → Collect email addresses → Yes**  
**Settings → Restrict to NCET domain (optional)**

---

### STEP 2 — Google Apps Script Setup

1. In your Google Form → **⋮ → Script editor**
2. Delete all existing code
3. Paste the contents of `google_apps_script.js`
4. Update the CONFIG block at the top:

```javascript
const CONFIG = {
  SERVER_URL: "https://your-server.com/generate",  // ← Your server URL
  NOTIFY_EMAIL: "iqac@ncet.co.in",
  DRIVE_FOLDER_ID: "1ABC123...",  // ← Your Drive folder ID
  SECRET_KEY: "NCET_IQAC_2026",  // ← Must match server .env
};
```

5. Run **createTrigger()** once manually to set up the form trigger
6. Grant permissions when asked

---

### STEP 3 — Deploy the Python Server

#### Option A: Google Colab (Free, No Server Needed)

1. Upload `NCET_ActivityReport_Colab.ipynb` to Google Drive
2. Open in Google Colab
3. Add your `ANTHROPIC_API_KEY` to Colab Secrets
4. Sign up for a free account at ngrok.com → get auth token
5. Run all cells
6. Copy the ngrok URL → paste into Google Apps Script CONFIG
7. **Keep the notebook running** while expecting submissions

#### Option B: Render.com (Free Hosting, Always On)

1. Push this folder to GitHub
2. Go to render.com → New → Web Service
3. Connect your GitHub repo
4. Settings:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn server.app:app --bind 0.0.0.0:$PORT`
5. Environment Variables → Add:
   - `ANTHROPIC_API_KEY` = your key
   - `NCET_SECRET_KEY` = NCET_IQAC_2026
6. Deploy → copy the URL → paste into Apps Script

#### Option C: Railway.app (Simple, Free tier)

1. Push to GitHub
2. railway.app → New Project → Deploy from GitHub
3. Add environment variables
4. Deploy automatically

#### Option D: Local Server + ngrok (Testing)

```bash
cd ncet_agent
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API key

# Start server
python server/app.py

# In another terminal, expose publicly:
ngrok http 5000
# Copy the https URL to Apps Script
```

---

### STEP 4 — Google Drive Folder Setup

1. Create a folder in Google Drive: `NCET IQAC Activity Reports 2025-26`
2. Right-click → Share → **Anyone with link can view**
3. Copy the folder ID from the URL:
   `https://drive.google.com/drive/folders/[THIS_IS_THE_ID]`
4. Paste into Apps Script CONFIG

---

### STEP 5 — Test the Pipeline

1. Submit the Google Form with test data
2. Attach 1-2 test photos
3. Check:
   - ✅ Apps Script execution log (View → Logs)
   - ✅ Email received with .docx attachment
   - ✅ File saved in Google Drive folder
   - ✅ Activity Log sheet updated

---

## FILE STRUCTURE

```
ncet_agent/
├── server/
│   └── app.py                  ← Flask server (main agent)
├── config/
│   └── naac_mapping.py         ← PO/SDG/NAAC criteria database
├── utils/
│   └── doc_builder.py          ← Word document builder utilities
├── google_apps_script.js       ← Paste this in Google Apps Script
├── NCET_ActivityReport_Colab.ipynb  ← Alternative: run on Colab
├── requirements.txt
├── .env.example                ← Copy to .env with real keys
└── README.md                   ← This file
```

---

## CUSTOMIZATION

### Add a new event type:
Edit `config/naac_mapping.py` → add entry to `EVENT_TYPE_MAPPING`

### Change color theme for an event:
Edit `COLOR_THEMES` in `config/naac_mapping.py`

### Add more form fields:
1. Add question to Google Form
2. Add mapping in `parseFormResponse()` in Apps Script
3. Add to `extract_event_data()` prompt in `server/app.py`

### Change the IQAC signatory name:
In `server/app.py` → `build_activity_report()` → signature block

---

## TROUBLESHOOTING

| Problem | Solution |
|---|---|
| "Unauthorized" error | Secret key in Apps Script ≠ server .env |
| "Timeout" error | Increase timeout in Apps Script UrlFetchApp call |
| Images not processing | Check Drive file permissions — must be accessible by script |
| JSON parse error | Claude returned non-JSON — check Claude API key validity |
| Colab URL changed | Re-run Cell 4, update Apps Script URL |

---

## COSTS

| Component | Cost |
|---|---|
| Google Forms | Free |
| Google Apps Script | Free (6 min/execution limit) |
| Google Drive | Free (15 GB) |
| Google Colab | Free (with limits) |
| Render.com | Free tier available |
| Claude API | ~$0.15 per report (Claude Sonnet) |
| Total per report | ~₹13 |

---

*Developed for IQAC, Nagarjuna College of Engineering & Technology, Bengaluru*  
*NAAC A+ Autonomous Institution | VTU Affiliated*

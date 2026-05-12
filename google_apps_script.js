// ============================================================
// NCET IQAC Activity Report Generator
// Google Apps Script — paste this in script.google.com
// Linked to your Google Form
// ============================================================

// ─── CONFIGURATION — UPDATE THESE ───────────────────────────
const CONFIG = {
  SERVER_URL: "https://YOUR_SERVER_URL/generate",  // Your Python server URL
  NOTIFY_EMAIL: "iqac@ncet.co.in",                 // IQAC email to receive reports
  DRIVE_FOLDER_ID: "YOUR_GOOGLE_DRIVE_FOLDER_ID",  // Drive folder to save reports
  SECRET_KEY: "NCET_IQAC_2026",                    // Shared secret with server
};

// ─── MAIN TRIGGER ─────────────────────────────────────────────
// Set this as an onFormSubmit trigger in Apps Script
function onFormSubmit(e) {
  try {
    Logger.log("Form submitted. Processing...");
    
    // 1. Parse form response
    const formData = parseFormResponse(e);
    Logger.log("Form data: " + JSON.stringify(formData));
    
    // 2. Download uploaded images from Drive
    const imageData = downloadImages(formData.photo_urls);
    Logger.log("Downloaded " + imageData.length + " images");
    
    // 3. Send to Python server
    const reportBlob = callPythonServer(formData, imageData);
    
    // 4. Save report to Google Drive
    const fileUrl = saveToGoogleDrive(reportBlob, formData);
    
    // 5. Email the report back to submitter + IQAC
    sendReportEmail(formData, fileUrl, reportBlob);
    
    // 6. Log to tracking sheet
    logToSheet(formData, fileUrl);
    
    Logger.log("✅ Report generated successfully: " + fileUrl);
    
  } catch (err) {
    Logger.log("❌ ERROR: " + err.toString());
    sendErrorNotification(err, e);
  }
}

// ─── PARSE FORM RESPONSE ──────────────────────────────────────
function parseFormResponse(e) {
  const response = e.response;
  const items    = response.getItemResponses();
  const data     = {};

  // Map each form question to a field
  // Update field names to match your Google Form questions exactly
  const fieldMap = {
    "Your Name"                        : "submitter_name",
    "Your Email"                       : "submitter_email",
    "Your Department"                  : "department",
    "Event / Activity Title"           : "event_title",
    "Event Type"                       : "event_type",
    "Date of Event"                    : "event_date",
    "Time"                             : "event_time",
    "Venue"                            : "venue",
    "Resource Person / Speaker Name"   : "speaker_name",
    "Speaker Designation & Institution": "speaker_designation",
    "Number of Participants"           : "participant_count",
    "Key Topics Covered"               : "topics",
    "Brief Description / Highlights"   : "description",
    "Result / Award (if any)"          : "result",
    "Upload Photos (max 5)"            : "photo_urls",
    "Upload Certificate / Poster"      : "cert_url",
  };

  items.forEach(item => {
    const question = item.getItem().getTitle();
    const answer   = item.getResponse();
    const key      = fieldMap[question] || question.toLowerCase().replace(/ /g, "_");
    data[key]      = answer;
  });

  data.submitted_at = new Date().toISOString();
  data.form_id      = response.getId();
  return data;
}

// ─── DOWNLOAD IMAGES FROM DRIVE ───────────────────────────────
function downloadImages(photoUrls) {
  const imageData = [];
  
  if (!photoUrls) return imageData;
  
  // Google Forms stores file uploads as Drive file IDs
  const urls = Array.isArray(photoUrls) ? photoUrls : [photoUrls];
  
  urls.forEach((url, index) => {
    try {
      // Extract file ID from Drive URL or use directly
      const fileId = extractDriveFileId(url);
      if (!fileId) return;
      
      const file    = DriveApp.getFileById(fileId);
      const blob    = file.getBlob();
      const bytes   = blob.getBytes();
      const b64     = Utilities.base64Encode(bytes);
      const mime    = blob.getContentType() || "image/jpeg";
      
      imageData.push({
        name     : file.getName(),
        data     : b64,
        mime_type: mime,
        index    : index
      });
      
      Logger.log("Processed image: " + file.getName());
    } catch (err) {
      Logger.log("Could not process image " + index + ": " + err);
    }
  });
  
  return imageData;
}

function extractDriveFileId(url) {
  if (!url) return null;
  // Handle various Drive URL formats
  const patterns = [
    /\/d\/([a-zA-Z0-9_-]+)/,
    /id=([a-zA-Z0-9_-]+)/,
    /^([a-zA-Z0-9_-]{25,})$/   // Raw file ID
  ];
  for (const p of patterns) {
    const m = url.match(p);
    if (m) return m[1];
  }
  return null;
}

// ─── CALL PYTHON SERVER ──────────────────────────────────────
function callPythonServer(formData, imageData) {
  const payload = {
    secret       : CONFIG.SECRET_KEY,
    form_data    : formData,
    images       : imageData,
    timestamp    : new Date().toISOString()
  };

  const options = {
    method      : "post",
    contentType : "application/json",
    payload     : JSON.stringify(payload),
    muteHttpExceptions: true,
    timeout     : 300  // 5 minutes for complex reports
  };

  Logger.log("Calling server: " + CONFIG.SERVER_URL);
  const response = UrlFetchApp.fetch(CONFIG.SERVER_URL, options);
  const code     = response.getResponseCode();
  
  if (code !== 200) {
    throw new Error("Server error " + code + ": " + response.getContentText());
  }
  
  // Server returns the .docx file as binary
  return response.getBlob().setName(generateFileName(formData));
}

// ─── SAVE TO GOOGLE DRIVE ────────────────────────────────────
function saveToGoogleDrive(blob, formData) {
  const folder = DriveApp.getFolderById(CONFIG.DRIVE_FOLDER_ID);
  
  // Create a sub-folder by department if it doesn't exist
  const deptName = formData.department || "General";
  let deptFolder;
  const folders = folder.getFoldersByName(deptName);
  deptFolder = folders.hasNext() ? folders.next() : folder.createFolder(deptName);
  
  const file = deptFolder.createFile(blob);
  file.setDescription("Activity Report — " + formData.event_title + " — " + formData.event_date);
  
  // Make it accessible to anyone with the link
  file.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
  
  return file.getUrl();
}

// ─── SEND EMAIL ──────────────────────────────────────────────
function sendReportEmail(formData, fileUrl, blob) {
  const subject = "✅ Activity Report Ready: " + formData.event_title;
  
  const body = `Dear ${formData.submitter_name || "Faculty Member"},

Your Activity Report has been generated successfully.

📋 Event: ${formData.event_title}
📅 Date: ${formData.event_date}
🏛️ Department: ${formData.department}

📥 Download Report:
${fileUrl}

This report is NAAC/NBA formatted and includes:
• Newsletter Section (Part I)
• NAAC Documentation with POs, SDGs, Criteria Mapping (Part II)
• Signature Block

Please review and submit to IQAC for records.

With regards,
IQAC Automation System
Nagarjuna College of Engineering & Technology
Bengaluru – 562110
www.ncet.co.in`;

  // Email the submitter
  if (formData.submitter_email) {
    GmailApp.sendEmail(
      formData.submitter_email,
      subject,
      body,
      { attachments: [blob] }
    );
  }
  
  // CC the IQAC office
  GmailApp.sendEmail(
    CONFIG.NOTIFY_EMAIL,
    "[IQAC AUTO] " + subject,
    "Auto-generated report filed.\n\n" + body,
    { attachments: [blob] }
  );
}

// ─── LOG TO TRACKING SHEET ───────────────────────────────────
function logToSheet(formData, fileUrl) {
  // Gets the active spreadsheet linked to the form
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let logSheet = ss.getSheetByName("Activity Log");
  
  if (!logSheet) {
    logSheet = ss.insertSheet("Activity Log");
    logSheet.appendRow([
      "Timestamp", "Department", "Event Title", "Event Type",
      "Date", "Submitter", "Email", "Report URL", "Status"
    ]);
  }
  
  logSheet.appendRow([
    new Date().toLocaleString("en-IN"),
    formData.department || "",
    formData.event_title || "",
    formData.event_type || "",
    formData.event_date || "",
    formData.submitter_name || "",
    formData.submitter_email || "",
    fileUrl,
    "Generated ✅"
  ]);
}

// ─── HELPERS ─────────────────────────────────────────────────
function generateFileName(formData) {
  const dept  = (formData.department  || "NCET").replace(/\s+/g, "_");
  const title = (formData.event_title || "Event").replace(/\s+/g, "_").substring(0, 40);
  const date  = (formData.event_date  || new Date().toISOString().split("T")[0]);
  return `NCET_ActivityReport_${dept}_${date}_${title}.docx`;
}

function sendErrorNotification(err, e) {
  GmailApp.sendEmail(
    CONFIG.NOTIFY_EMAIL,
    "❌ Activity Report Generation Failed",
    "Error: " + err.toString() + "\n\nForm Response ID: " + 
    (e && e.response ? e.response.getId() : "Unknown")
  );
}

// ─── SETUP TRIGGER (run once manually) ───────────────────────
function createTrigger() {
  const form = FormApp.getActiveForm();
  ScriptApp.newTrigger("onFormSubmit")
    .forForm(form)
    .onFormSubmit()
    .create();
  Logger.log("✅ Trigger created successfully");
}

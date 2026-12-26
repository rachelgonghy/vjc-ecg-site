/**
 * VJC Alumni Database: serves the page and sends it the sheet's rows, to VJC accounts only.
 * This script lives inside the alumni Google Sheet (Extensions > Apps Script). See README.md for setup.
 * @OnlyCurrentDoc
 */

// The tab that holds the alumni records.
const SHEET_NAME = 'Alumni Database';

// Only accounts ending with this can load records.
const DOMAIN = 'vjc.edu.sg';

// Optional: list exact emails to limit access to those people, for example
// ['first.person@vjc.edu.sg', 'second.person@vjc.edu.sg']
// Leave it empty to allow every vjc.edu.sg account.
const ALLOWED_EMAILS = [];

function doGet() {
  return HtmlService.createHtmlOutputFromFile('Index')
    .setTitle('VJC Alumni Database')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1')
    .setXFrameOptionsMode(HtmlService.XFrameOptionsMode.ALLOWALL); // lets Google Sites embed the page
}

/** Called by the page. Returns {rows} to allowed accounts, and {error} with no records to anyone else. */
function getAlumni() {
  if (!isAllowed_(Session.getActiveUser().getEmail())) return {error: 'no-access'};
  const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SHEET_NAME);
  if (!sheet) return {error: 'no-tab'};
  return {rows: sheet.getDataRange().getDisplayValues()};
}

// The underscore at the end stops the page from calling this function directly.
function isAllowed_(email) {
  email = String(email || '').trim().toLowerCase();
  if (!email.endsWith('@' + DOMAIN)) return false;
  return ALLOWED_EMAILS.length === 0 || ALLOWED_EMAILS.some(e => e.trim().toLowerCase() === email);
}

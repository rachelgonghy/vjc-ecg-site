/**
 * VJC Alumni Database: serves the page and sends it the sheet's rows, to approved staff only.
 * This script lives inside the alumni Google Sheet (Extensions > Apps Script). See README.md for setup.
 * @OnlyCurrentDoc
 */

// The tab that holds the alumni records.
const SHEET_NAME = 'Alumni Database';

// The tab that lists who may open the database: one email per row in column A.
// Students also have vjc.edu.sg accounts, so an account must be on this list. If the list is missing or empty, nobody gets in.
const ACCESS_SHEET_NAME = 'Access';

// Listed emails must also end with this.
const DOMAIN = 'vjc.edu.sg';

function doGet() {
  return HtmlService.createHtmlOutputFromFile('Index')
    .setTitle('VJC Alumni Database')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1')
    .setXFrameOptionsMode(HtmlService.XFrameOptionsMode.ALLOWALL); // lets Google Sites embed the page
}

/** Called by the page. Returns {rows} to approved staff, and {error} with no records to anyone else. */
function getAlumni() {
  const file = SpreadsheetApp.getActiveSpreadsheet();
  const access = file.getSheetByName(ACCESS_SHEET_NAME);
  if (!access) return {error: 'no-list'};
  const approved = access.getDataRange().getDisplayValues().map(row => row[0]);
  if (!isAllowed_(Session.getActiveUser().getEmail(), approved)) return {error: 'no-access'};
  const sheet = file.getSheetByName(SHEET_NAME);
  if (!sheet) return {error: 'no-tab'};
  return {rows: sheet.getDataRange().getDisplayValues()};
}

// The underscore at the end stops the page from calling this function directly.
function isAllowed_(email, approved) {
  const tidy = e => String(e || '').trim().toLowerCase();
  email = tidy(email);
  return email.endsWith('@' + DOMAIN) && approved.some(e => tidy(e) === email);
}

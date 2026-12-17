/**
 * Google Sheets side of the scorecard.
 *
 * Setup: import out/scorecard.csv into a sheet named "Scorecard" and
 * out/findings.csv into a sheet named "Findings" (File > Import > Replace
 * current sheet). Then Extensions > Apps Script, paste this file, save and
 * reload the spreadsheet. An "Ops scorecard" menu appears.
 */

const SCORECARD_SHEET = 'Scorecard';
const FINDINGS_SHEET = 'Findings';
const COLOURS = { Green: '#ceead6', Amber: '#feefc3', Red: '#fad2cf', high: '#fad2cf', medium: '#feefc3' };

function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('Ops scorecard')
    .addItem('Colour RAG and severity', 'applyColours')
    .addItem('Email me the Red accounts', 'emailRedAccounts')
    .addToUi();
}

/** Colours the rag column of Scorecard and the severity column of Findings. */
function applyColours() {
  colourColumn_(SCORECARD_SHEET, 'rag', ['Green', 'Amber', 'Red']);
  colourColumn_(FINDINGS_SHEET, 'severity', ['high', 'medium']);
}

function colourColumn_(sheetName, header, values) {
  const sheet = SpreadsheetApp.getActive().getSheetByName(sheetName);
  if (!sheet) throw new Error(`No sheet called "${sheetName}". Import the CSV first.`);
  const col = sheet.getRange(1, 1, 1, sheet.getLastColumn()).getValues()[0].indexOf(header) + 1;
  if (col === 0) throw new Error(`No "${header}" column in ${sheetName}.`);

  // Whole row, so the colour stays with the account when someone sorts.
  const range = sheet.getRange(2, 1, Math.max(sheet.getLastRow() - 1, 1), sheet.getLastColumn());
  const letter = columnLetter_(col);
  const rules = values.map((v) =>
    SpreadsheetApp.newConditionalFormatRule()
      .whenFormulaSatisfied(`=$${letter}2="${v}"`)
      .setBackground(COLOURS[v])
      .setRanges([range])
      .build()
  );
  sheet.setConditionalFormatRules(rules);
}

/** Sends the person who clicks the menu a plain-text list of Red accounts. */
function emailRedAccounts() {
  const sheet = SpreadsheetApp.getActive().getSheetByName(SCORECARD_SHEET);
  const [header, ...rows] = sheet.getDataRange().getValues();
  const i = (name) => header.indexOf(name);
  const reds = rows.filter((r) => r[i('rag')] === 'Red');

  if (reds.length === 0) {
    SpreadsheetApp.getUi().alert('No Red accounts this week.');
    return;
  }
  const arr = reds.reduce((sum, r) => sum + Number(r[i('arr_eur')]), 0);
  const lines = reds.map(
    (r) => `- ${r[i('account_name')]} (${r[i('region')]}), score ${r[i('score')]}: ${r[i('reasons')]}. CS owner: ${r[i('cs_owner')]}`
  );
  const body = [`${reds.length} accounts in Red, EUR ${arr.toLocaleString('en-GB')} ARR.`, '', ...lines, '', SpreadsheetApp.getActive().getUrl()].join('\n');

  MailApp.sendEmail(Session.getActiveUser().getEmail(), `Red accounts: ${reds.length}`, body);
  SpreadsheetApp.getActive().toast(`Sent to ${Session.getActiveUser().getEmail()}`);
}

function columnLetter_(n) {
  let s = '';
  while (n > 0) {
    const m = (n - 1) % 26;
    s = String.fromCharCode(65 + m) + s;
    n = Math.floor((n - 1) / 26);
  }
  return s;
}

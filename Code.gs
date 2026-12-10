/**
 * iPAS / IPMVP 教育學習系統 v8.1 — Google Apps Script 後端 (Code.gs)
 * 唯一正式資料庫：15NRHrfJUflCJM36m1GY4daKZmuypwVDolrcN2mEIstE
 * 舊庫備援來源：1OiiacEUW8hzU1qor1Ce3K_O7edG51RIiq6HdYWYL5Tg
 *
 * 規格契約（v8.1）：
 * - 4 分頁：Questions / Results / WrongBook / ImportStaging
 * - Questions 15 欄：
 *   ID | 考科 | 章節 | 題型1 | 題型2 | 題型3 | 題目 | 選項A | 選項B | 選項C | 選項D | 正確答案 | 解析 | 計算式 | 來源頁碼
 * - doGet:
 *   - ?action=questions[&subject=...] -> { ok: true, status: "ok", count, data: [...] }
 *   - ?action=wrongbook[&name=...]    -> { ok: true, status: "ok", count, data: [...] }
 *   - ?action=health                  -> { ok: true, status: "ok", version, sheets, questionCount }
 * - doPost:
 *   - type: "submit" -> 單次交卷同時寫入 Results 與 WrongBook
 *   - type: "result" -> 寫入 Results
 *   - type: "wrong"  -> 寫入 WrongBook
 * - API Key 嚴禁明文寫入，僅透過 PropertiesService.getScriptProperties() 讀取，絕不回傳前端。
 */

const APP_VERSION = 'v8.1';
const CANONICAL_SHEET_ID = '15NRHrfJUflCJM36m1GY4daKZmuypwVDolrcN2mEIstE';
const BACKUP_SHEET_ID = '1OiiacEUW8hzU1qor1Ce3K_O7edG51RIiq6HdYWYL5Tg';
const PASS_SCORE = 80;
const TIMEZONE = 'Asia/Taipei';

const SHEET_NAMES = {
  QUESTIONS: 'Questions',
  RESULTS: 'Results',
  WRONGBOOK: 'WrongBook',
  IMPORT_STAGING: 'ImportStaging'
};

const HEADERS_15 = [
  'ID',
  '考科',
  '章節',
  '題型1',
  '題型2',
  '題型3',
  '題目',
  '選項A',
  '選項B',
  '選項C',
  '選項D',
  '正確答案',
  '解析',
  '計算式',
  '來源頁碼'
];

const RESULTS_HEADERS = [
  '時間',
  '答題者',
  '考科',
  '答對數',
  '總題數',
  '分數',
  '是否合格',
  '作答耗時(秒)',
  '裝置',
  '來源'
];

const WRONGBOOK_HEADERS = [
  '題目ID',
  '答題者',
  '你的答案',
  '時間'
];

const IMPORT_STAGING_HEADERS = HEADERS_15.concat(['匯入時間', '狀態']);

/**
 * 取得正式試算表物件（嚴格固定綁定 15NRH...，嚴禁寫入備份表 1Oii...）
 */
function getSpreadsheet_() {
  var ss = SpreadsheetApp.openById(CANONICAL_SHEET_ID);
  if (!ss || ss.getId() !== CANONICAL_SHEET_ID || ss.getId() === BACKUP_SHEET_ID) {
    throw new Error('試算表綁定異常：必須為正式庫 ' + CANONICAL_SHEET_ID);
  }
  return ss;
}

/**
 * 安全讀取 Script Properties 內的 API Key（前端不可接觸）
 */
function getApiKey_(propName) {
  return PropertiesService.getScriptProperties().getProperty(propName || 'GEMINI_API_KEY') || '';
}

/**
 * 取得台北時間格式化字串
 */
function nowTaipei_() {
  return Utilities.formatDate(new Date(), TIMEZONE, 'yyyy-MM-dd HH:mm:ss');
}

/**
 * 統一 JSON 回應格式
 */
function jsonResponse_(payload) {
  return ContentService
    .createTextOutput(JSON.stringify(payload))
    .setMimeType(ContentService.MimeType.JSON);
}

/**
 * 檢查兩組表頭是否完全一致
 */
function headersMatch_(actual, expected) {
  if (!actual || actual.length < expected.length) return false;
  for (var i = 0; i < expected.length; i++) {
    if (String(actual[i] || '').trim() !== expected[i]) return false;
  }
  return true;
}

/**
 * 將舊欄位名稱（18 欄 / 20 欄 / 21 欄）對應轉成標準 15 欄陣列
 */
function mapRowTo15_(headerRow, dataRow) {
  var obj = {};
  for (var i = 0; i < headerRow.length; i++) {
    var key = String(headerRow[i] || '').trim();
    if (key) obj[key] = dataRow[i];
  }

  var optA = obj['選項A'] !== undefined ? obj['選項A'] : (obj['選項 A'] || '');
  var optB = obj['選項B'] !== undefined ? obj['選項B'] : (obj['選項 B'] || '');
  var optC = obj['選項C'] !== undefined ? obj['選項C'] : (obj['選項 C'] || '');
  var optD = obj['選項D'] !== undefined ? obj['選項D'] : (obj['選項 D'] || '');

  return [
    String(obj['ID'] || '').trim(),
    String(obj['考科'] || obj['單元'] || '').trim(),
    String(obj['章節'] || obj['核心考點標籤'] || '').trim(),
    String(obj['題型1'] || obj['題型'] || '').trim(),
    String(obj['題型2'] || obj['難度'] || '').trim(),
    String(obj['題型3'] || '').trim(),
    String(obj['題目'] || '').trim(),
    String(optA).trim(),
    String(optB).trim(),
    String(optC).trim(),
    String(optD).trim(),
    String(obj['正確答案'] || '').trim().toUpperCase(),
    String(obj['解析'] || '').trim(),
    String(obj['計算式'] || '').trim(),
    String(obj['來源頁碼'] || obj['來源段落ID'] || obj['法規與標準依據'] || obj['法規依據'] || '').trim()
  ];
}

/**
 * 遷移檢查清單 #1~#3：
 * 確保 15NRH... 存在 Questions / Results / WrongBook / ImportStaging 4 分頁。
 * 若 Questions 為舊標題（如 21 欄 / 18 欄），先完整備份再安全轉換成 15 欄，絕不直接覆蓋。
 */
function ensureSheets() {
  var ss = getSpreadsheet_();
  var report = [];

  // 1. Questions（15 欄安全檢查與備份轉換）
  var qSheet = ss.getSheetByName(SHEET_NAMES.QUESTIONS);
  if (!qSheet) {
    qSheet = ss.insertSheet(SHEET_NAMES.QUESTIONS);
    qSheet.getRange(1, 1, 1, HEADERS_15.length).setValues([HEADERS_15]);
    qSheet.setFrozenRows(1);
    report.push('已建立 Questions (15 欄)');
  } else {
    var lastRow = qSheet.getLastRow();
    var lastCol = qSheet.getLastColumn();
    if (lastRow === 0 || lastCol === 0) {
      qSheet.getRange(1, 1, 1, HEADERS_15.length).setValues([HEADERS_15]);
      qSheet.setFrozenRows(1);
      report.push('已補齊 Questions 15 欄標題');
    } else {
      var currentHeader = qSheet.getRange(1, 1, 1, lastCol).getValues()[0];
      if (!headersMatch_(currentHeader, HEADERS_15) || lastCol !== HEADERS_15.length) {
        var stamp = Utilities.formatDate(new Date(), TIMEZONE, 'yyyyMMdd_HHmmss');
        var backupName = 'Questions_backup_' + stamp;
        var backupSheet = qSheet.copyTo(ss);
        backupSheet.setName(backupName);

        var allRows = qSheet.getRange(1, 1, lastRow, lastCol).getValues();
        var converted = [HEADERS_15];
        for (var r = 1; r < allRows.length; r++) {
          var mapped = mapRowTo15_(currentHeader, allRows[r]);
          if (mapped[0] || mapped[6]) {
            converted.push(mapped);
          }
        }

        qSheet.clearContents();
        qSheet.getRange(1, 1, converted.length, HEADERS_15.length).setValues(converted);
        if (qSheet.getMaxColumns() > HEADERS_15.length) {
          qSheet.deleteColumns(HEADERS_15.length + 1, qSheet.getMaxColumns() - HEADERS_15.length);
        }
        qSheet.setFrozenRows(1);
        report.push('Questions 已先備份至 ' + backupName + ' 並轉為標準 15 欄（共 ' + (converted.length - 1) + ' 題）');
      } else {
        report.push('Questions 已符合 15 欄規格');
      }
    }
  }

  // 2. Results
  ensureSimpleSheet_(ss, SHEET_NAMES.RESULTS, RESULTS_HEADERS, report);
  // 3. WrongBook
  ensureSimpleSheet_(ss, SHEET_NAMES.WRONGBOOK, WRONGBOOK_HEADERS, report);
  // 4. ImportStaging
  ensureSimpleSheet_(ss, SHEET_NAMES.IMPORT_STAGING, IMPORT_STAGING_HEADERS, report);

  Logger.log(report.join('\n'));
  return { ok: true, version: APP_VERSION, sheetId: CANONICAL_SHEET_ID, report: report };
}

function ensureSimpleSheet_(ss, name, headers, report) {
  var sheet = ss.getSheetByName(name);
  if (!sheet) {
    sheet = ss.insertSheet(name);
    sheet.getRange(1, 1, 1, headers.length).setValues([headers]);
    sheet.setFrozenRows(1);
    report.push('已建立 ' + name);
  } else if (sheet.getLastRow() === 0) {
    sheet.getRange(1, 1, 1, headers.length).setValues([headers]);
    sheet.setFrozenRows(1);
    report.push('已補齊 ' + name + ' 標題列');
  } else {
    report.push(name + ' 已存在');
  }
  return sheet;
}

/**
 * 遷移檢查清單 #4：
 * 將舊庫 1Oii... 的題目（含 IPAS-M-0001）遷入 15NRH... 的 Questions。
 * 遷入前以「題目 + 正確答案」去重，保留舊庫不刪除。
 */
function migrateFromBackup() {
  ensureSheets();
  var targetSS = getSpreadsheet_();
  var targetSheet = targetSS.getSheetByName(SHEET_NAMES.QUESTIONS);
  var sourceSS = SpreadsheetApp.openById(BACKUP_SHEET_ID);
  var sourceSheet = sourceSS.getSheetByName(SHEET_NAMES.QUESTIONS) || sourceSS.getSheets()[0];

  if (!sourceSheet || sourceSheet.getLastRow() < 2) {
    return { ok: false, error: '舊庫找不到可遷移的題目資料' };
  }

  var existingKeys = {};
  if (targetSheet.getLastRow() >= 2) {
    var existingRows = targetSheet.getRange(2, 1, targetSheet.getLastRow() - 1, HEADERS_15.length).getValues();
    for (var i = 0; i < existingRows.length; i++) {
      var k = dedupeKey_(existingRows[i][6], existingRows[i][11]);
      if (k) existingKeys[k] = true;
    }
  }

  var srcValues = sourceSheet.getDataRange().getValues();
  var srcHeader = srcValues[0];
  var toAppend = [];
  var skipped = 0;

  for (var r = 1; r < srcValues.length; r++) {
    var row15 = mapRowTo15_(srcHeader, srcValues[r]);
    if (!row15[0] || !row15[6]) continue;
    var key = dedupeKey_(row15[6], row15[11]);
    if (existingKeys[key]) {
      skipped++;
      continue;
    }
    existingKeys[key] = true;
    toAppend.push(row15);
  }

  if (toAppend.length > 0) {
    targetSheet
      .getRange(targetSheet.getLastRow() + 1, 1, toAppend.length, HEADERS_15.length)
      .setValues(toAppend);
  }

  var res = {
    ok: true,
    sourceSheetId: BACKUP_SHEET_ID,
    targetSheetId: CANONICAL_SHEET_ID,
    migrated: toAppend.length,
    skippedDuplicates: skipped
  };
  Logger.log(JSON.stringify(res));
  return res;
}

function dedupeKey_(question, answer) {
  var q = String(question || '').replace(/\s+/g, '').trim();
  var a = String(answer || '').trim().toUpperCase();
  return q ? (q + '||' + a) : '';
}

/**
 * 修正「15 欄表頭下塞入舊 18 欄資料列」的位移（I 欄為 A~D 正解、L 欄非正解）
 */
function repairShiftedRow15_(row15) {
  var r = row15.slice(0, HEADERS_15.length);
  while (r.length < HEADERS_15.length) r.push('');

  var ansL = String(r[11] || '').trim().toUpperCase();
  var ansI = String(r[8] || '').trim().toUpperCase();
  if (/^[A-D]$/.test(ansL)) {
    r[11] = ansL;
    return r;
  }

  if (/^[A-D]$/.test(ansI) && String(r[7] || '').trim() && (String(r[9] || '').trim() || String(r[10] || '').trim() || String(r[4] || '').trim() || String(r[5] || '').trim())) {
    var colC = String(r[2] || '').trim();
    var colD = String(r[3] || '').trim();
    var colE = String(r[4] || '').trim();
    var colF = String(r[5] || '').trim();
    var colG = String(r[6] || '').trim();
    var colH = String(r[7] || '').trim();
    var colJ = String(r[9] || '').trim();
    var colL = String(r[11] || '').trim();
    var colM = String(r[12] || '').trim();
    var colN = String(r[13] || '').trim();
    var colO = String(r[14] || '').trim();

    var stemRe = /[？?]$|下列何者|何者屬於|何者正確|何者錯誤|何者為|請問|依據|根據/;
    var gIsStem = stemRe.test(colG) && !stemRe.test(colD);

    return [
      String(r[0] || '').trim(),
      String(r[1] || '').trim(),
      colN || colC,
      colL,
      colC,
      '',
      gIsStem ? colG : (colD || colG),
      gIsStem ? colD : colE, // H = 選項A
      gIsStem ? colE : colF, // I = 選項B
      gIsStem ? colF : colG, // J = 選項C
      colH,                  // K = 選項D
      ansI,                  // L = 正確答案
      colJ,                  // M = 解析
      '',                    // N = 計算式
      [colM, colO].filter(Boolean).join(' / ') // O = 來源頁碼
    ];
  }
  return r;
}

/**
 * 讀取 Questions 15 欄資料
 */
function readQuestions_(subjectFilter) {
  var ss = getSpreadsheet_();
  var sheet = ss.getSheetByName(SHEET_NAMES.QUESTIONS);
  if (!sheet || sheet.getLastRow() < 2) {
    return [];
  }

  var values = sheet.getRange(1, 1, sheet.getLastRow(), Math.max(sheet.getLastColumn(), HEADERS_15.length)).getValues();
  var header = values[0];
  var useDirect15 = headersMatch_(header, HEADERS_15);
  var filterText = String(subjectFilter || '').trim();
  var items = [];

  for (var r = 1; r < values.length; r++) {
    var rawRow15 = useDirect15 ? values[r].slice(0, HEADERS_15.length) : mapRowTo15_(header, values[r]);
    var row15 = repairShiftedRow15_(rawRow15);
    var id = String(row15[0] || '').trim();
    var stem = String(row15[6] || '').trim();
    if (!id || !stem) continue;

    var obj = {};
    for (var c = 0; c < HEADERS_15.length; c++) {
      obj[HEADERS_15[c]] = String(row15[c] === undefined || row15[c] === null ? '' : row15[c]).trim();
    }
    obj['正確答案'] = obj['正確答案'].toUpperCase();

    if (filterText && filterText !== 'all') {
      if (obj['考科'].indexOf(filterText) === -1 && obj['章節'].indexOf(filterText) === -1) {
        continue;
      }
    }
    items.push(obj);
  }
  return items;
}

/**
 * 讀取 WrongBook 紀錄
 */
function readWrongBook_(nameFilter) {
  var ss = getSpreadsheet_();
  var sheet = ss.getSheetByName(SHEET_NAMES.WRONGBOOK);
  if (!sheet || sheet.getLastRow() < 2) {
    return [];
  }
  var values = sheet.getDataRange().getValues();
  var header = values[0];
  var filterName = String(nameFilter || '').trim();
  var rows = [];

  for (var r = 1; r < values.length; r++) {
    var item = {};
    for (var c = 0; c < header.length; c++) {
      item[String(header[c]).trim()] = values[r][c];
    }
    if (filterName && String(item['答題者'] || '').trim() !== filterName) continue;
    rows.push(item);
  }
  return rows;
}

/**
 * HTTP GET 入口
 * 支援：
 *   ?action=questions[&subject=考科一]
 *   ?action=wrongbook[&name=鄭安順]
 *   ?action=health
 */
function doGet(e) {
  try {
    var params = (e && e.parameter) ? e.parameter : {};
    var action = String(params.action || 'health').trim().toLowerCase();

    if (action === 'questions') {
      var data = readQuestions_(params.subject || '');
      return jsonResponse_({
        ok: true,
        status: 'ok',
        version: APP_VERSION,
        sheetId: CANONICAL_SHEET_ID,
        headers: HEADERS_15,
        count: data.length,
        data: data
      });
    }

    if (action === 'wrongbook') {
      var wrongs = readWrongBook_(params.name || '');
      return jsonResponse_({
        ok: true,
        status: 'ok',
        version: APP_VERSION,
        count: wrongs.length,
        data: wrongs
      });
    }

    if (action === 'health') {
      var ss = getSpreadsheet_();
      var sheets = ss.getSheets().map(function (s) { return s.getName(); });
      var qCount = readQuestions_('').length;
      return jsonResponse_({
        ok: true,
        status: 'ok',
        version: APP_VERSION,
        sheetId: CANONICAL_SHEET_ID,
        sheets: sheets,
        questionCount: qCount,
        timestamp: nowTaipei_()
      });
    }

    return jsonResponse_({
      ok: false,
      status: 'error',
      error: '不支援的 action：' + action + '（請使用 questions / wrongbook / health）'
    });
  } catch (err) {
    return jsonResponse_({
      ok: false,
      status: 'error',
      error: String(err && err.message ? err.message : err)
    });
  }
}

/**
 * HTTP POST 入口：寫入 Results 與 WrongBook
 * 支援 payload：
 *   1) { type: "submit", name, subject, correct, total, score, durationSec, device, source, wrongs: [...] }
 *   2) { type: "result", name, subject, correct, total, score, durationSec, device, source }
 *   3) { type: "wrong",  name, wrong: [...] 或 wrongs: [...], pick, device }
 */
function doPost(e) {
  var lock = LockService.getScriptLock();
  try {
    lock.waitLock(10000);
    if (!e || !e.postData || !e.postData.contents) {
      return jsonResponse_({ ok: false, status: 'error', verified: false, error: '缺少 POST body' });
    }

    var payload = JSON.parse(e.postData.contents);
    var ss = getSpreadsheet_();
    var actualSheetId = ss.getId();
    if (actualSheetId !== CANONICAL_SHEET_ID) {
      return jsonResponse_({
        ok: false,
        status: 'error',
        verified: false,
        sheetId: actualSheetId,
        error: '拒絕寫入非正式庫：' + actualSheetId
      });
    }

    var resSheet = ss.getSheetByName(SHEET_NAMES.RESULTS);
    var wrongSheet = ss.getSheetByName(SHEET_NAMES.WRONGBOOK);
    if (!resSheet || !wrongSheet) {
      ensureSheets();
      resSheet = ss.getSheetByName(SHEET_NAMES.RESULTS);
      wrongSheet = ss.getSheetByName(SHEET_NAMES.WRONGBOOK);
    }

    // 確保第 1 列標題完整，避免資料寫入第 1 列
    if (resSheet.getLastRow() === 0) {
      resSheet.getRange(1, 1, 1, RESULTS_HEADERS.length).setValues([RESULTS_HEADERS]);
      resSheet.setFrozenRows(1);
    }
    if (wrongSheet.getLastRow() === 0) {
      wrongSheet.getRange(1, 1, 1, WRONGBOOK_HEADERS.length).setValues([WRONGBOOK_HEADERS]);
      wrongSheet.setFrozenRows(1);
    }

    var ts = nowTaipei_();
    var type = String(payload.type || 'submit').trim().toLowerCase();
    var expectResults = (type === 'submit' || type === 'result');
    var expectWrongs = 0;

    if (type !== 'submit' && type !== 'result' && type !== 'wrong') {
      return jsonResponse_({
        ok: false,
        status: 'error',
        verified: false,
        sheetId: actualSheetId,
        error: '不支援的 POST type：' + type
      });
    }

    var resBefore = resSheet.getLastRow();
    var wrongBefore = wrongSheet.getLastRow();
    var targetResRow = 0;
    var targetWrongRow = 0;
    var wrongRows = [];

    if (expectResults) {
      var total = Number(payload.total) || 0;
      var correct = Number(payload.correct) || 0;
      var score = (payload.score !== undefined && payload.score !== null)
        ? Number(payload.score)
        : (total > 0 ? Math.round((correct / total) * 100) : 0);
      var passed = score >= PASS_SCORE ? '合格' : '未合格';

      var resRow = [
        ts,
        String(payload.name || '未署名').trim(),
        String(payload.subject || '全部考科').trim(),
        correct,
        total,
        score,
        passed,
        Number(payload.durationSec) || 0,
        String(payload.device || 'web').trim(),
        String(payload.source || ('hub_' + APP_VERSION)).trim()
      ];
      targetResRow = Math.max(2, resBefore + 1);
      resSheet.getRange(targetResRow, 1, 1, RESULTS_HEADERS.length).setValues([resRow]);
    }

    if (type === 'submit' || type === 'wrong') {
      var wrongLastCol = Math.max(wrongSheet.getLastColumn(), WRONGBOOK_HEADERS.length);
      var actualWrongHeaders = wrongSheet
        .getRange(1, 1, 1, wrongLastCol)
        .getDisplayValues()[0]
        .map(function (h) { return String(h || '').trim(); });
      while (actualWrongHeaders.length > WRONGBOOK_HEADERS.length && !actualWrongHeaders[actualWrongHeaders.length - 1]) {
        actualWrongHeaders.pop();
      }
      wrongRows = buildWrongRows_(ts, payload, actualWrongHeaders);
      expectWrongs = wrongRows.length;
      if (expectWrongs > 0) {
        var wrongColCount = wrongRows[0].length;
        targetWrongRow = Math.max(2, wrongBefore + 1);
        wrongSheet
          .getRange(targetWrongRow, 1, expectWrongs, wrongColCount)
          .setValues(wrongRows);
      }
    }

    // 強制落盤並立即回讀 15NRH 正式表驗證真實寫入筆數，絕不假回報
    SpreadsheetApp.flush();

    var resAfter = resSheet.getLastRow();
    var wrongAfter = wrongSheet.getLastRow();
    var resCellCheck = targetResRow >= 2
      ? String(resSheet.getRange(targetResRow, 1).getDisplayValue() || '').trim()
      : '';
    var wrongRowPreview = targetWrongRow >= 2
      ? wrongSheet.getRange(targetWrongRow, 1, 1, Math.min(4, wrongRows[0].length)).getDisplayValues()[0]
      : [];
    var wrongCellCheck = wrongRowPreview.length > 0 ? String(wrongRowPreview[0] || '').trim() : '';

    var resultsWritten = (expectResults && targetResRow >= 2 && resAfter >= targetResRow && resCellCheck !== '') ? 1 : 0;
    var wrongWritten = (expectWrongs > 0 && targetWrongRow >= 2 && wrongAfter >= (targetWrongRow + expectWrongs - 1) && wrongCellCheck !== '')
      ? expectWrongs
      : 0;

    if ((expectResults && resultsWritten < 1) || (expectWrongs > 0 && wrongWritten < expectWrongs)) {
      return jsonResponse_({
        ok: false,
        status: 'error',
        verified: false,
        version: APP_VERSION,
        sheetId: actualSheetId,
        resultsWritten: resultsWritten,
        wrongWritten: wrongWritten,
        resultsRow: targetResRow,
        wrongRow: targetWrongRow,
        resultsLastRow: resAfter,
        wrongLastRow: wrongAfter,
        error: '15NRH 試算表回讀驗證失敗：寫入列未落盤'
      });
    }

    return jsonResponse_({
      ok: true,
      status: 'synced',
      verified: true,
      version: APP_VERSION,
      sheetId: actualSheetId,
      resultsWritten: resultsWritten,
      wrongWritten: wrongWritten,
      resultsRow: targetResRow,
      wrongRow: targetWrongRow,
      wrongFirstId: wrongRowPreview[0] || '',
      wrongFirstPick: wrongRowPreview[2] || '',
      resultsLastRow: resAfter,
      wrongLastRow: wrongAfter,
      timestamp: ts
    });
  } catch (err) {
    return jsonResponse_({
      ok: false,
      status: 'error',
      verified: false,
      error: String(err && err.message ? err.message : err)
    });
  } finally {
    try { lock.releaseLock(); } catch (ignore) {}
  }
}

/**
 * 依 WrongBook 標題列對位組出單筆寫入列
 * 標準預設順序（A~D）：題目ID / 答題者 / 你的答案 / 時間
 */
function mapWrongRecordToRow_(rec, headers) {
  var cols = (Array.isArray(headers) && headers.length >= 4 && headers.some(Boolean))
    ? headers
    : WRONGBOOK_HEADERS;

  var out = [];
  for (var c = 0; c < cols.length; c++) {
    var h = String(cols[c] || '').trim();
    if (h === '題目ID' || h === '題號ID' || h === 'ID' || h === '題號') {
      out.push(rec.id);
    } else if (h === '答題者' || h === '姓名' || h === '考生') {
      out.push(rec.name);
    } else if (h === '你的答案' || h === '作答選項' || h === '作答' || h === '選答') {
      out.push(rec.pick);
    } else if (h === '時間' || h === '作答時間' || h === '建立時間') {
      out.push(rec.ts);
    } else if (h === '正確答案' || h === '正解') {
      out.push(rec.answer);
    } else if (h === '考科' || h === '單元') {
      out.push(rec.subject);
    } else if (h === '章節') {
      out.push(rec.chapter);
    } else if (h === '題目') {
      out.push(rec.question);
    } else if (h === '解析') {
      out.push(rec.explanation);
    } else if (h === '計算式') {
      out.push(rec.calc);
    } else if (h === '來源頁碼') {
      out.push(rec.sourcePage);
    } else if (h === '裝置') {
      out.push(rec.device);
    } else {
      // 未知或空標題依標準 4 欄位置保底：A=題目ID, B=答題者, C=你的答案, D=時間
      var fallback = [rec.id, rec.name, rec.pick, rec.ts];
      out.push(c < fallback.length ? fallback[c] : '');
    }
  }
  return out;
}

/**
 * 將錯題陣列轉為 WrongBook 寫入列（A=題目ID、B=答題者、C=你的答案、D=時間）
 */
function buildWrongRows_(ts, payload, sheetHeaders) {
  var name = String(payload.name || '未署名').trim();
  var device = String(payload.device || 'web').trim();
  var rows = [];

  if (Array.isArray(payload.wrongs) && payload.wrongs.length > 0) {
    for (var i = 0; i < payload.wrongs.length; i++) {
      var w = payload.wrongs[i] || {};
      rows.push(mapWrongRecordToRow_({
        id: String(w.id || w['ID'] || '').trim(),
        name: name,
        pick: String(w.pick || w.userAnswer || '未作答').trim(),
        ts: ts,
        answer: String(w.answer || w['正確答案'] || '').trim().toUpperCase(),
        subject: String(w.subject || w['考科'] || payload.subject || '').trim(),
        chapter: String(w.chapter || w['章節'] || '').trim(),
        question: String(w.question || w['題目'] || '').trim(),
        explanation: String(w.explanation || w['解析'] || '').trim(),
        calc: String(w.calc || w['計算式'] || '').trim(),
        sourcePage: String(w.sourcePage || w['來源頁碼'] || '').trim(),
        device: device
      }, sheetHeaders));
    }
    return rows;
  }

  // 相容舊格式：{ type: "wrong", name, wrong: ["IPAS-M-0001"], pick: "A,C" }
  if (Array.isArray(payload.wrong) && payload.wrong.length > 0) {
    var picks = String(payload.pick || '').split(',');
    for (var j = 0; j < payload.wrong.length; j++) {
      rows.push(mapWrongRecordToRow_({
        id: String(payload.wrong[j] || '').trim(),
        name: name,
        pick: String(picks[j] || '未作答').trim(),
        ts: ts,
        answer: '',
        subject: String(payload.subject || '').trim(),
        chapter: '',
        question: '',
        explanation: '',
        calc: '',
        sourcePage: '',
        device: device
      }, sheetHeaders));
    }
  }
  return rows;
}

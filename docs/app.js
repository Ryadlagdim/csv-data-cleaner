(function (root) {
  'use strict';
  var MISSING = ['', 'na', 'n/a', 'null', 'none', 'nan', '-', '?'], TRUE = ['true', 'yes', 'y', '1'], FALSE = ['false', 'no', 'n', '0'];
  function normalizeHeader(n) { return n.trim().toLowerCase().replace(/[^0-9a-z]+/g, '_').replace(/^_+|_+$/g, ''); }
  function cleanHeaders(hs) {
    var seen = {};
    return hs.map(function (h, i) { var b = normalizeHeader(h) || 'column_' + (i + 1); seen[b] = (seen[b] || 0) + 1; return seen[b] === 1 ? b : b + '_' + seen[b]; });
  }
  function isMissing(v) { return v === null || v === undefined || MISSING.indexOf(String(v).trim().toLowerCase()) !== -1; }
  function inferType(values) {
    var vals = values.filter(function (v) { return !isMissing(v); }).map(function (v) { return v.trim(); });
    if (!vals.length) return 'empty';
    function all(fn) { return vals.every(fn); }
    var isInt = function (v) { return /^[+-]?\d+$/.test(v); };
    var isFloat = function (v) { v = v.replace(/,/g, ''); return v !== '' && isFinite(Number(v)); };
    if (all(function (v) { return TRUE.concat(FALSE).indexOf(v.toLowerCase()) !== -1; }) && !all(isInt)) return 'boolean';
    if (all(isInt)) return 'integer';
    if (all(isFloat)) return 'float';
    if (all(function (v) { return /^\d{4}-\d{2}-\d{2}$/.test(v); })) return 'date';
    return 'text';
  }
  function parseCSV(text) {
    text = text.replace(/^\uFEFF/, '');
    var first = text.slice(0, 4096).split('\n')[0] || '', delim = ',', best = -1;
    [',', ';', '\t', '|'].forEach(function (d) { var c = first.split(d).length; if (c > best) { best = c; delim = d; } });
    var rows = [], row = [], cur = '', q = false, i, ch;
    for (i = 0; i < text.length; i++) {
      ch = text[i];
      if (q) { if (ch === '"') { if (text[i + 1] === '"') { cur += '"'; i++; } else q = false; } else cur += ch; }
      else if (ch === '"') q = true;
      else if (ch === delim) { row.push(cur); cur = ''; }
      else if (ch === '\n' || ch === '\r') { if (ch === '\r' && text[i + 1] === '\n') i++; row.push(cur); rows.push(row); row = []; cur = ''; }
      else cur += ch;
    }
    if (cur !== '' || row.length) { row.push(cur); rows.push(row); }
    if (!rows.length) throw new Error('file is empty');
    return { headers: rows[0], rows: rows.slice(1) };
  }
  function clean(headers, rows, opts) {
    opts = opts || { dropDuplicates: true, dropEmpty: true };
    headers = cleanHeaders(headers); var n = headers.length, report = {}, out = [], seen = {};
    function bump(k) { report[k] = (report[k] || 0) + 1; }
    rows.forEach(function (r) {
      r = r.concat(new Array(n).fill('')).slice(0, n).map(function (c) { return c.replace(/\s+/g, ' ').trim(); });
      if (opts.dropEmpty && r.every(isMissing)) { bump('empty_rows_dropped'); return; }
      r = r.map(function (c) { return isMissing(c) ? '' : c; });
      var key = JSON.stringify(r.map(function (c) { return c.toLowerCase(); }));
      if (opts.dropDuplicates && seen[key]) { bump('duplicates_dropped'); return; }
      seen[key] = true; out.push(r);
    });
    return { headers: headers, rows: out, report: report };
  }
  function profile(headers, rows) {
    return headers.map(function (h, i) {
      var vals = rows.map(function (r) { return r[i]; }), filled = vals.filter(function (v) { return !isMissing(v); });
      return { column: h, type: inferType(vals), missing: vals.length - filled.length, unique: new Set(filled).size };
    });
  }
  function toCSV(headers, rows) {
    function cell(v) { v = String(v); if (/^[=+\-@\t\r]/.test(v) && isNaN(Number(v))) v = "'" + v; return /[",\n\r]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; }
    return [headers].concat(rows).map(function (r) { return r.map(cell).join(','); }).join('\r\n') + '\r\n';
  }
  root.CsvClean = { parseCSV: parseCSV, clean: clean, profile: profile, toCSV: toCSV, inferType: inferType, cleanHeaders: cleanHeaders };
  if (typeof document === 'undefined') return;
  var $ = function (id) { return document.getElementById(id); }, raw = null, result = null;
  var SAMPLE = ' Customer Name ,Order Date,Amount,Country,Paid\nAlice Martin,2026-01-05,120.50,France,yes\n  bob   stone ,2026-01-06,80,UK,no\nAlice Martin,2026-01-05,120.50,France,yes\n,,,,\nChloe Dubois,2026-01-09,N/A,France,yes\nDev Patel,2026-01-10,45.25,,no\nEve Adams,2026-01-12,99,USA,yes\n';
  function fill(tbl, head, rows) {
    tbl.textContent = '';
    var tr = document.createElement('tr'); head.forEach(function (h) { var th = document.createElement('th'); th.textContent = h; tr.appendChild(th); }); tbl.appendChild(tr);
    rows.slice(0, 200).forEach(function (r) { var t = document.createElement('tr'); r.forEach(function (c) { var td = document.createElement('td'); td.textContent = c; t.appendChild(td); }); tbl.appendChild(t); });
  }
  function msg(t, err) { var m = $('msg'); m.textContent = t; m.className = 'status' + (err ? ' err' : ''); }
  function run() {
    if (!raw) return;
    try {
      result = clean(raw.headers, raw.rows, { dropDuplicates: $('dups').checked, dropEmpty: $('empty').checked });
    } catch (e) { msg('Could not clean this file: ' + e.message, true); return; }
    fill($('out'), result.headers, result.rows);
    var p = profile(result.headers, result.rows); fill($('prof'), ['column', 'type', 'missing', 'unique'], p.map(function (x) { return [x.column, x.type, x.missing, x.unique]; }));
    var rep = $('report'); rep.textContent = ''; $('rep').hidden = false;
    var keys = Object.keys(result.report); (keys.length ? keys : ['nothing_to_fix']).forEach(function (k) { var d = document.createElement('div'); d.textContent = k.replace(/_/g, ' ') + (result.report[k] ? ': ' + result.report[k] : ''); rep.appendChild(d); });
    msg(result.rows.length + ' rows, ' + result.headers.length + ' columns after cleaning.'); $('dl').disabled = false;
  }
  function load(text) { try { raw = parseCSV(text); run(); } catch (e) { raw = null; msg('Could not read this file: ' + e.message, true); } }
  $('sample').addEventListener('click', function () { load(SAMPLE); });
  $('dups').addEventListener('change', run); $('empty').addEventListener('change', run);
  $('file').addEventListener('change', function (e) {
    var f = e.target.files[0]; if (!f) return;
    if (f.size > 2 * 1024 * 1024) { msg('File is larger than 2 MB. This demo is for small files.', true); return; }
    var r = new FileReader(); r.onload = function () { load(String(r.result)); }; r.onerror = function () { msg('Could not read the file.', true); }; r.readAsText(f);
  });
  $('dl').addEventListener('click', function () {
    if (!result) return; var b = new Blob([toCSV(result.headers, result.rows)], { type: 'text/csv' }), a = document.createElement('a');
    a.href = URL.createObjectURL(b); a.download = 'cleaned.csv'; a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
  });
})(typeof window !== 'undefined' ? window : globalThis);

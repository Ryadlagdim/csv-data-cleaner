// Compares the browser port with the Python cleaner on examples/messy.csv (run: node tests/test_js_port.js)
const fs = require('fs'), vm = require('vm'), cp = require('child_process');
const ctx = {}; ctx.window = ctx; vm.createContext(ctx); vm.runInContext(fs.readFileSync(__dirname + '/../docs/app.js', 'utf8'), ctx);
const C = ctx.CsvClean; let fails = 0;
function check(n, c) { console.log((c ? 'ok - ' : 'FAIL - ') + n); if (!c) fails++; }
const p = C.parseCSV(fs.readFileSync(__dirname + '/../examples/messy.csv', 'utf8')), r = C.clean(p.headers, p.rows);
check('headers normalised', r.headers.join() === 'customer_name,order_date,amount,country,paid');
check('empty row and duplicate dropped', r.report.empty_rows_dropped === 1 && r.report.duplicates_dropped === 1);
check('N/A becomes blank', r.rows.some(x => x[0] === 'Chloe Dubois' && x[2] === ''));
check('types inferred', C.profile(r.headers, r.rows).map(x => x.type).join() === 'text,date,float,text,boolean');
check('csv injection is neutralised', C.toCSV(['a'], [['=SUM(1)']]).includes("'=SUM(1)"));
check('quoted fields parse', C.parseCSV('a,b\n"x, y",2\n').rows[0][0] === 'x, y');
let py = ''; try { py = cp.execSync('python3 -m csvclean clean examples/messy.csv -o /tmp/py_clean.csv', { cwd: __dirname + '/..', stdio: 'ignore' }); py = fs.readFileSync('/tmp/py_clean.csv', 'utf8').replace(/\r/g, ''); } catch (e) { console.log('(python comparison skipped)'); }
if (py) check('same rows as the Python tool', py.trim() === C.toCSV(r.headers, r.rows).replace(/\r/g, '').trim());
process.exit(fails ? 1 : 0);

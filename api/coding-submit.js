const fs = require('fs');
const path = require('path');
const vm = require('vm');

// Read the pre-generated snapshot of coding test cases. This is committed at
// build time so the Node function does not need database access.
const testsPath = path.join(__dirname, 'coding-tests.json');
const PROBLEMS = JSON.parse(fs.readFileSync(testsPath, 'utf8'));

function deepEqual(a, b) {
  if (a === b) return true;
  if (typeof a !== typeof b) return false;
  if (a === null || b === null) return a === b;
  if (Array.isArray(a) && Array.isArray(b)) {
    if (a.length !== b.length) return false;
    for (let i = 0; i < a.length; i++) if (!deepEqual(a[i], b[i])) return false;
    return true;
  }
  if (typeof a === 'object') {
    const ka = Object.keys(a).sort();
    const kb = Object.keys(b).sort();
    if (!deepEqual(ka, kb)) return false;
    for (const k of ka) if (!deepEqual(a[k], b[k])) return false;
    return true;
  }
  return false;
}

const sandboxGlobals = {
  console: { log() {}, error() {}, warn() {} },
  Math, JSON, Object, Array, String, Number, Boolean, Date, RegExp, Error,
  Map, Set, WeakMap, WeakSet, Promise, Symbol, BigInt, Intl,
  parseInt, parseFloat, isNaN, isFinite, encodeURIComponent, decodeURIComponent,
};

function runProblem(problem, userCode) {
  const context = vm.createContext({ ...sandboxGlobals });
  context.globalThis = context;
  context.self = context;

  const report = [];
  try {
    vm.runInContext(`${userCode}\n;`, context, { timeout: 2000 });
  } catch (e) {
    return [{
      status: 'ERROR',
      label: 'Syntax error',
      passed: false,
      input: null,
      expected: null,
      actual: null,
      error: String((e && e.message) || e),
    }];
  }

  const fn = context[problem.function_name];
  if (typeof fn !== 'function') {
    return [{
      status: 'ERROR',
      label: 'Function not found',
      passed: false,
      input: null,
      expected: null,
      actual: null,
      error: `Function "${problem.function_name}" was not defined in your code.`,
    }];
  }

  for (const tc of problem.test_cases) {
    try {
      const actual = fn.apply(null, tc.args);
      const ok = deepEqual(actual, tc.expected);
      report.push({
        status: ok ? 'PASS' : 'FAIL',
        label: tc.description || '',
        passed: ok,
        input: tc.args,
        expected: tc.expected,
        actual,
        error: null,
      });
    } catch (e) {
      report.push({
        status: 'ERROR',
        label: tc.description || '',
        passed: false,
        input: tc.args,
        expected: tc.expected,
        actual: null,
        error: String((e && e.message) || e),
      });
    }
  }
  return report;
}

module.exports = (req, res) => {
  if (req.method !== 'POST') {
    res.statusCode = 405;
    res.setHeader('Content-Type', 'application/json');
    res.end(JSON.stringify({ detail: 'Method not allowed' }));
    return;
  }

  let body = '';
  req.on('data', (c) => { body += c; });
  req.on('end', () => {
    let payload;
    try {
      payload = JSON.parse(body);
    } catch {
      res.statusCode = 400;
      res.setHeader('Content-Type', 'application/json');
      res.end(JSON.stringify({ detail: 'Invalid JSON body' }));
      return;
    }

    const { slug, code } = payload;
    if (!slug || !code) {
      res.statusCode = 400;
      res.setHeader('Content-Type', 'application/json');
      res.end(JSON.stringify({ detail: 'slug and code are required' }));
      return;
    }

    const problem = PROBLEMS[slug];
    if (!problem) {
      res.statusCode = 404;
      res.setHeader('Content-Type', 'application/json');
      res.end(JSON.stringify({ detail: 'Coding question not found' }));
      return;
    }

    const results = runProblem(problem, code);
    const passed = results.filter((r) => r.passed).length;
    const status = passed === results.length
      ? 'PASSED'
      : results.some((r) => r.status === 'ERROR') ? 'ERROR' : 'FAILED';

    // Mask hidden test cases before returning to the client.
    const masked = results.map((r, i) => {
      const hidden = problem.test_cases[i]?.is_hidden || false;
      return {
        status: r.status,
        label: hidden ? `Hidden test ${i + 1}` : (r.label || `Test ${i + 1}`),
        passed: r.passed,
        input: hidden ? null : r.input,
        expected: hidden ? null : r.expected,
        actual: hidden ? null : r.actual,
        error: r.error,
      };
    });

    res.statusCode = 200;
    res.setHeader('Content-Type', 'application/json');
    res.end(JSON.stringify({
      submission_id: `node-${Date.now()}`,
      question_id: slug,
      status,
      tests_passed: passed,
      tests_total: results.length,
      results: masked,
    }));
  });
};

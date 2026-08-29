import asyncio
import json
import logging
import os

from app.config import get_settings

logger = logging.getLogger(__name__)

# The user code is wrapped and executed inside a Node vm sandbox with no access
# to require, process, fetch, timers (partially), or the filesystem. We compare
# outputs using a deep-equality helper and return a JSON report.
HARNESS_TEMPLATE = r"""
const vm = require('vm');
const userCode = process.env.USER_CODE;
const functionName = process.env.FUNCTION_NAME;
const testCases = JSON.parse(process.env.TEST_CASES);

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

function safeStringify(v) {
  try { return JSON.stringify(v); }
  catch (e) { return String(v); }
}

const sandbox = {
  console: { log: function(){}, error: function(){}, warn: function(){} },
  Math, JSON, Object, Array, String, Number, Boolean, Date, RegExp, Error,
  Map, Set, WeakMap, WeakSet, Promise, Symbol, BigInt, Intl,
  parseInt, parseFloat, isNaN, isFinite, encodeURIComponent, decodeURIComponent,
};
sandbox.globalThis = sandbox;
sandbox.self = sandbox;

const context = vm.createContext(sandbox);

let report = [];
try {
  vm.runInContext(userCode + '\n;', context, { timeout: 2000 });
  const fn = context[functionName];
  if (typeof fn !== 'function') {
    report.push({ status: 'ERROR', label: 'Function not found', passed: false, error: 'Function "' + functionName + '" was not defined in your code.' });
    console.log(JSON.stringify(report));
    process.exit(0);
  }

  for (const tc of testCases) {
    try {
      const actual = fn.apply(null, tc.args);
      const ok = deepEqual(actual, tc.expected);
      report.push({
        status: ok ? 'PASS' : 'FAIL',
        label: tc.description || '',
        passed: ok,
        input: tc.args,
        expected: tc.expected,
        actual: actual,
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
        error: String(e && e.message ? e.message : e),
      });
    }
  }
} catch (e) {
  report = [{ status: 'ERROR', label: 'Syntax error', passed: false, error: String(e && e.message ? e.message : e) }];
}

console.log(JSON.stringify(report));
"""


class ExecutionError(Exception):
    pass


async def run_tests(code: str, function_name: str, test_cases: list[dict]) -> dict:
    settings = get_settings()
    env = os.environ.copy()
    env.update({
        "USER_CODE": code,
        "FUNCTION_NAME": function_name,
        "TEST_CASES": json.dumps(test_cases),
    })

    proc = await asyncio.create_subprocess_exec(
        settings.NODE_PATH,
        "--max-old-space-size=" + str(settings.EXECUTION_MEMORY_MB),
        "-e",
        HARNESS_TEMPLATE,
        env=env,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )

    try:
        stdout, stderr = await asyncio.wait_for(
            proc.communicate(), timeout=settings.EXECUTION_TIMEOUT_MS / 1000
        )
    except asyncio.TimeoutError:
        proc.kill()
        await proc.communicate()
        return {
            "status": "ERROR",
            "tests_passed": 0,
            "tests_total": len(test_cases),
            "results": [{
                "status": "ERROR",
                "label": "Execution timeout",
                "passed": False,
                "error": f"Execution exceeded the {settings.EXECUTION_TIMEOUT_MS}ms limit.",
            }],
        }

    out = stdout.decode("utf-8", errors="replace").strip()
    err = stderr.decode("utf-8", errors="replace").strip()

    if not out:
        return {
            "status": "ERROR",
            "tests_passed": 0,
            "tests_total": len(test_cases),
            "results": [{
                "status": "ERROR",
                "label": "No output",
                "passed": False,
                "error": sanitize_error(err or "The execution produced no output."),
            }],
        }

    try:
        results = json.loads(out)
    except json.JSONDecodeError:
        return {
            "status": "ERROR",
            "tests_passed": 0,
            "tests_total": len(test_cases),
            "results": [{
                "status": "ERROR",
                "label": "Invalid output",
                "passed": False,
                "error": sanitize_error((out or err)[:settings.EXECUTION_MAX_OUTPUT_CHARS]),
            }],
        }

    passed = sum(1 for r in results if r.get("passed"))
    status = "PASSED" if passed == len(results) else ("ERROR" if any(r.get("status") == "ERROR" for r in results) else "FAILED")

    return {
        "status": status,
        "tests_passed": passed,
        "tests_total": len(results),
        "results": results,
    }


def sanitize_error(message: str) -> str:
    """Strip file paths and Node internals that might leak infrastructure info."""
    if not message:
        return ""
    lines = []
    for line in message.splitlines():
        if "node:" in line and ("internal" in line or "at " in line):
            continue
        lines.append(line)
    return "\n".join(lines)[:2000]

export interface RunResult {
  label: string;
  passed: boolean;
  input: unknown;
  expected: unknown;
  actual: unknown;
  error: string | null;
  logs: string[];
}

function deepEqual(a: unknown, b: unknown): boolean {
  if (a === b) return true;
  if (typeof a !== typeof b) return false;
  if (a === null || b === null) return a === b;
  if (Array.isArray(a) && Array.isArray(b)) {
    if (a.length !== b.length) return false;
    for (let i = 0; i < a.length; i++) if (!deepEqual(a[i], b[i])) return false;
    return true;
  }
  if (typeof a === 'object' && typeof b === 'object') {
    const ka = Object.keys(a as object).sort();
    const kb = Object.keys(b as object).sort();
    if (!deepEqual(ka, kb)) return false;
    for (const k of ka) {
      if (!deepEqual((a as Record<string, unknown>)[k], (b as Record<string, unknown>)[k])) return false;
    }
    return true;
  }
  return false;
}

function serialize(v: unknown): string {
  try {
    return JSON.stringify(v);
  } catch {
    return String(v);
  }
}

export function runInBrowser(
  code: string,
  functionName: string,
  tests: { args: unknown[]; expected: unknown; description: string }[],
): RunResult[] {
  const logs: string[] = [];
  const capturedConsole = {
    log: (...args: unknown[]) => logs.push(args.map(serialize).join(' ')),
    error: (...args: unknown[]) => logs.push(args.map(serialize).join(' ')),
    warn: (...args: unknown[]) => logs.push(args.map(serialize).join(' ')),
  };

  // Isolated function scope so user code cannot reach the test harness directly.
  const factory = new Function(
    'console',
    `"use strict";\n${code}\n; return typeof ${functionName} === 'function' ? ${functionName} : null;`,
  );

  let fn: ((...args: unknown[]) => unknown) | null;
  try {
    fn = factory(capturedConsole);
  } catch (e) {
    return [{
      label: 'Compile error',
      passed: false,
      input: null,
      expected: null,
      actual: null,
      error: e instanceof Error ? e.message : String(e),
      logs,
    }];
  }

  if (fn === null) {
    return [{
      label: 'Function not found',
      passed: false,
      input: null,
      expected: null,
      actual: null,
      error: `Function "${functionName}" was not defined in your code.`,
      logs,
    }];
  }

  return tests.map((t) => {
    try {
      const actual = fn!.apply(null, t.args);
      const passed = deepEqual(actual, t.expected);
      return {
        label: t.description || 'Test',
        passed,
        input: t.args,
        expected: t.expected,
        actual,
        error: null,
        logs: [...logs],
      };
    } catch (e) {
      return {
        label: t.description || 'Test',
        passed: false,
        input: t.args,
        expected: t.expected,
        actual: null,
        error: e instanceof Error ? e.message : String(e),
        logs: [...logs],
      };
    }
  });
}

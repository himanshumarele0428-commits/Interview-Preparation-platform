import { describe, it, expect } from 'vitest';
import { runInBrowser } from './jsRunner';

describe('jsRunner', () => {
  it('passes correct solutions', () => {
    const results = runInBrowser(
      'function add(a, b) { return a + b; }',
      'add',
      [{ args: [1, 2], expected: 3, description: 'one plus two' }],
    );
    expect(results[0].passed).toBe(true);
  });

  it('fails incorrect solutions', () => {
    const results = runInBrowser(
      'function add(a, b) { return a - b; }',
      'add',
      [{ args: [1, 2], expected: 3, description: 'wrong' }],
    );
    expect(results[0].passed).toBe(false);
  });

  it('deep-compares objects and arrays', () => {
    const results = runInBrowser(
      'function make() { return { a: 1, b: [1, 2] }; }',
      'make',
      [{ args: [], expected: { a: 1, b: [1, 2] }, description: 'object' }],
    );
    expect(results[0].passed).toBe(true);
  });

  it('reports missing function', () => {
    const results = runInBrowser('function other() {}', 'missing', [{ args: [], expected: null, description: 'x' }]);
    expect(results[0].passed).toBe(false);
    expect(results[0].error).toContain('missing');
  });
});

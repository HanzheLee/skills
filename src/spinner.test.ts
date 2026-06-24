import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';

// isCI() reads a pile of env vars; mock it so tests are deterministic and do
// not depend on the host actually being a CI box.
vi.mock('./telemetry.ts', () => ({ isCI: vi.fn(() => false) }));

import { createSpinner, shouldAnimateSpinner } from './spinner.ts';
import { isCI } from './telemetry.ts';

const mockIsCI = vi.mocked(isCI);

// Escape sequences that cause the non-TTY rendering breakage. None of these may
// appear in degraded (plain-text) mode.
const FORBIDDEN = ['\x1b[?25l', '\x1b[?25h', '\x1b[999D', '\x1b[J'];

function setTTY(value: boolean | undefined): void {
  Object.defineProperty(process.stdout, 'isTTY', { value, configurable: true });
}

function captureStdout(): { out: () => string; stop: () => void } {
  const writes: string[] = [];
  const spy = vi.spyOn(process.stdout, 'write').mockImplementation(((chunk: unknown) => {
    writes.push(typeof chunk === 'string' ? chunk : String(chunk));
    return true;
  }) as never);
  return {
    out: () => writes.join(''),
    stop: () => spy.mockRestore(),
  };
}

beforeEach(() => {
  mockIsCI.mockReturnValue(false);
  setTTY(false);
});

describe('shouldAnimateSpinner', () => {
  it('animates only on a real TTY without CI/agent/--no-spinner', () => {
    setTTY(true);
    expect(shouldAnimateSpinner()).toBe(true);
    expect(shouldAnimateSpinner({ noSpinner: true })).toBe(false);
    expect(shouldAnimateSpinner({ isAgent: true })).toBe(false);
  });

  it('never animates when stdout is not a TTY', () => {
    setTTY(false);
    expect(shouldAnimateSpinner()).toBe(false);
    setTTY(undefined);
    expect(shouldAnimateSpinner()).toBe(false);
  });

  it('never animates in CI, even on a TTY', () => {
    setTTY(true);
    mockIsCI.mockReturnValue(true);
    expect(shouldAnimateSpinner()).toBe(false);
  });
});

describe('createSpinner — degraded (plain-text) mode', () => {
  it('non-TTY: no cursor-control sequences, only the final line', () => {
    setTTY(false);
    const cap = captureStdout();
    const s = createSpinner();
    s.start('Cloning repository...');
    s.stop('Repository cloned');
    const out = cap.out();
    cap.stop();
    for (const seq of FORBIDDEN) expect(out).not.toContain(seq);
    expect(out).toContain('Repository cloned');
    // start() is a no-op in degraded mode: the in-progress message is not echoed
    expect(out).not.toContain('Cloning repository');
  });

  it('--no-spinner degrades even on a TTY', () => {
    setTTY(true);
    const cap = captureStdout();
    const s = createSpinner({ noSpinner: true });
    s.start('Working');
    s.stop('Done');
    const out = cap.out();
    cap.stop();
    for (const seq of FORBIDDEN) expect(out).not.toContain(seq);
  });

  it('agent mode degrades even on a TTY', () => {
    setTTY(true);
    const cap = captureStdout();
    const s = createSpinner({ isAgent: true });
    s.start('Working');
    s.stop('Done');
    const out = cap.out();
    cap.stop();
    for (const seq of FORBIDDEN) expect(out).not.toContain(seq);
  });

  it('CI degrades even on a TTY', () => {
    setTTY(true);
    mockIsCI.mockReturnValue(true);
    const cap = captureStdout();
    const s = createSpinner();
    s.start('Working');
    s.stop('Done');
    const out = cap.out();
    cap.stop();
    for (const seq of FORBIDDEN) expect(out).not.toContain(seq);
  });
});

describe('createSpinner — animated (real TTY) mode', () => {
  beforeEach(() => setTTY(true));
  afterEach(() => vi.useRealTimers());

  it('redraws with CR + Erase-Line and never uses 999D / erase-display', () => {
    vi.useFakeTimers();
    const cap = captureStdout();
    const s = createSpinner();
    s.start('Cloning');
    vi.advanceTimersByTime(240); // advance a few animation frames
    s.stop('Done');
    const out = cap.out();
    cap.stop();
    expect(out).toContain('\r');
    expect(out).toContain('\x1b[K');
    expect(out).not.toContain('\x1b[999D');
    expect(out).not.toContain('\x1b[J');
    expect(out).not.toContain('\x1b[?25l');
  });
});

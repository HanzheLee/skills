import pc from 'picocolors';
import { isCI } from './telemetry.ts';

/**
 * Options controlling spinner behavior.
 */
export interface SpinnerOptions {
  /** Explicitly disable the spinner (e.g. --no-spinner). */
  noSpinner?: boolean;
  /** Running inside a detected AI agent — force plain-text mode. */
  isAgent?: boolean;
}

/**
 * Minimal spinner interface, compatible with @clack/prompts' p.spinner()
 * call sites (start / stop / message).
 */
export interface Spinner {
  start(message?: string): void;
  stop(message?: string): void;
  message(message?: string): void;
}

// Braille frames (same set @clack/prompts uses) so the TTY animation looks
// identical to the original spinner.
const FRAMES = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏'] as const;
const SPINNER_INTERVAL_MS = 80;

// Redraw primitives. We deliberately use CR + Erase-Line instead of clack's
// ESC[999D (cursor-back-999) + ESC[J (erase-to-end-of-screen): the latter
// clobbers everything below the cursor and stacks every frame when stdout is
// not a real terminal — the root cause of the non-TTY rendering breakage.
const CR = '\r';
const ERASE_LINE = '\x1b[K';

/**
 * Decide whether an animated spinner is appropriate.
 *
 * The animation is used only when stdout is an interactive TTY AND we are not
 * in CI AND not inside an agent AND not explicitly disabled. In every other
 * case (pipes, redirects, CI logs, captured agent output, --no-spinner) we
 * emit plain single-line text with zero cursor-control sequences.
 *
 * Note we inspect process.stdout.isTTY (where the animation is written), not
 * process.stdin.isTTY — the original code checked stdin, so a piped/redirected
 * stdout still received the full animation and broke.
 */
export function shouldAnimateSpinner(opts: SpinnerOptions = {}): boolean {
  return !opts.noSpinner && process.stdout.isTTY === true && !isCI() && !opts.isAgent;
}

/** Silent spinner: no animation, no cursor sequences — just final lines. */
function createSilentSpinner(): Spinner {
  return {
    start() {
      // Intentionally empty: no animation, no escape sequences.
    },
    stop(message?: string) {
      if (message !== undefined && message !== '') {
        process.stdout.write(`${pc.cyan('◆')} ${message}\n`);
      }
    },
    message(message?: string) {
      if (message !== undefined && message !== '') {
        process.stdout.write(`${pc.cyan('◆')} ${message}\n`);
      }
    },
  };
}

/** Animated spinner that redraws a single line using CR + Erase-Line. */
function createAnimatedSpinner(): Spinner {
  let frameIndex = 0;
  let currentMessage = '';
  let timer: ReturnType<typeof setInterval> | null = null;

  const redraw = (msg: string): void => {
    process.stdout.write(`${CR}${ERASE_LINE}${pc.cyan(FRAMES[frameIndex])} ${msg}`);
  };

  return {
    start(message?: string) {
      if (timer) clearInterval(timer);
      currentMessage = message ?? '';
      redraw(currentMessage);
      timer = setInterval(() => {
        frameIndex = (frameIndex + 1) % FRAMES.length;
        redraw(currentMessage);
      }, SPINNER_INTERVAL_MS);
    },
    stop(message?: string) {
      if (timer) {
        clearInterval(timer);
        timer = null;
      }
      process.stdout.write(`${CR}${ERASE_LINE}`);
      if (message !== undefined && message !== '') {
        process.stdout.write(`${pc.cyan('◆')} ${message}\n`);
      }
    },
    message(message?: string) {
      currentMessage = message ?? currentMessage;
      redraw(currentMessage);
    },
  };
}

/**
 * Create a spinner. Returns an animated spinner on a real TTY (unless
 * disabled / CI / agent), otherwise a silent plain-text spinner.
 */
export function createSpinner(opts: SpinnerOptions = {}): Spinner {
  return shouldAnimateSpinner(opts) ? createAnimatedSpinner() : createSilentSpinner();
}

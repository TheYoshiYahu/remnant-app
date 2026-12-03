/**
 * Tests for offlineEntitlement.ts: the PURE re-lock rule and the
 * reached-vs-unreachable split. Same runner-agnostic convention as
 * offlineKeep.test.ts.
 */

import { isUnreachableError, offlineGraceStands } from "./offlineEntitlement";

declare const describe: undefined | ((name: string, fn: () => void) => void);
declare const test: undefined | ((name: string, fn: () => void) => void);
declare const expect:
  | undefined
  | ((received: unknown) => {
      toBe: (expected: unknown) => void;
    });
declare const process: { exit: (code: number) => never } | undefined;

type Check = { label: string; run: () => string | null };

function eq<T>(label: string, actual: T, expected: T): string | null {
  return actual === expected
    ? null
    : `FAIL [${label}]\n  expected: ${JSON.stringify(expected)}\n  actual:   ${JSON.stringify(actual)}`;
}

const DAY = 24 * 60 * 60 * 1000;
const T0 = 1_800_000_000_000;

const checks: Check[] = [
  { label: "same moment stands", run: () => eq("0d", offlineGraceStands(T0, T0, 30), true) },
  { label: "29 days stands", run: () => eq("29d", offlineGraceStands(T0, T0 + 29 * DAY, 30), true) },
  { label: "exactly 30 days stands", run: () => eq("30d", offlineGraceStands(T0, T0 + 30 * DAY, 30), true) },
  { label: "30 days and a minute re-locks", run: () => eq("30d+1m", offlineGraceStands(T0, T0 + 30 * DAY + 60_000, 30), false) },
  { label: "a year re-locks", run: () => eq("365d", offlineGraceStands(T0, T0 + 365 * DAY, 30), false) },
  { label: "clock a few hours behind the last check still stands", run: () => eq("-3h", offlineGraceStands(T0, T0 - 3 * 60 * 60 * 1000, 30), true) },
  { label: "clock set back a week re-locks", run: () => eq("-7d", offlineGraceStands(T0, T0 - 7 * DAY, 30), false) },
  { label: "no check on record re-locks", run: () => eq("0", offlineGraceStands(0, T0, 30), false) },
  { label: "garbage check time re-locks", run: () => eq("NaN", offlineGraceStands(Number.NaN, T0, 30), false) },
  { label: "default is 30 days", run: () => eq("default", offlineGraceStands(T0, T0 + 30 * DAY), true) && eq("default+", offlineGraceStands(T0, T0 + 31 * DAY), false) },
  { label: "network failure is unreachable", run: () => eq("TypeError", isUnreachableError(new TypeError("Failed to fetch")), true) },
  { label: "timeout abort is unreachable", run: () => eq("abort", isUnreachableError(new Error("The operation was aborted.")), true) },
  { label: "server error is unreachable", run: () => eq("503", isUnreachableError(new Error("API /subscriptions/me → 503 Service Unavailable")), true) },
  { label: "401 is an answer, not offline", run: () => eq("401", isUnreachableError(new Error("API /subscriptions/me → 401 Unauthorized")), false) },
  { label: "403 is an answer, not offline", run: () => eq("403", isUnreachableError(new Error("API /subscriptions/me → 403 Forbidden")), false) },
];

if (typeof describe === "function" && typeof test === "function" && typeof expect === "function") {
  describe("offlineEntitlement", () => {
    for (const c of checks) {
      test(c.label, () => {
        expect!(c.run()).toBe(null);
      });
    }
  });
} else {
  const failures = checks.map((c) => c.run()).filter((r): r is string => r !== null);
  if (failures.length > 0) {
    console.error(failures.join("\n\n"));
    console.error(`\n${failures.length}/${checks.length} checks FAILED`);
    if (typeof process !== "undefined") process.exit(1);
  } else {
    console.log(`offlineEntitlement: all ${checks.length} checks passed`);
  }
}

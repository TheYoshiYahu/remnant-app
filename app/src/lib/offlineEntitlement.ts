/**
 * S572 — what the app may open when it cannot reach the server.
 *
 * Yoshi's Nov 18 design: the app works fully offline, checks the membership
 * with the server whenever it can, and re-locks the paid layers once it has
 * gone too long without a successful check.
 *
 * Every successful /v1/subscriptions/me answer is stored here with the time
 * it was received. When a later launch cannot reach the server:
 *   - within OFFLINE_GRACE_DAYS of the last successful check, the stored
 *     membership stands (a paying member reads what they downloaded and the
 *     reader treats them as a member);
 *   - after that, the stored membership is ignored and the app opens as the
 *     free reader until the server is reached again. Nothing is deleted: the
 *     paid downloads stay on the device under their own tier key and open
 *     again the moment a check succeeds.
 *
 * When the server ANSWERS that there is no session (401/403), that is not
 * "offline": the stored membership is dropped at once.
 *
 * The same stored tier is used at the very first frame of every launch as the
 * content cache's provisional (read-only) scope, so the first chapter can be
 * read from the device before /me has answered or failed. Without it the
 * first chapter of every launch skipped the cache, and a launch with no
 * signal showed no text even with the whole library downloaded.
 */

import type { SubscriptionMe } from "./api";

/** Days the app may stay offline before the paid layers re-lock. */
export const OFFLINE_GRACE_DAYS = 30;

const DAY_MS = 24 * 60 * 60 * 1000;
const SNAPSHOT_KEY = "rop_last_me_v1";
/** S470 key, still written so an older build reading it keeps working. */
const LEGACY_TIER_KEY = "rop_last_tier";

interface MeSnapshot {
  me: SubscriptionMe;
  checkedAt: number;
}

/**
 * PURE (tested): does a membership last confirmed at `checkedAt` still stand
 * at `now` with no server in reach? A clock set back more than a day before
 * the last check does not extend the grace.
 */
export function offlineGraceStands(
  checkedAt: number,
  now: number,
  graceDays: number = OFFLINE_GRACE_DAYS,
): boolean {
  if (!Number.isFinite(checkedAt) || checkedAt <= 0) return false;
  const age = now - checkedAt;
  if (age < -DAY_MS) return false;
  return age <= graceDays * DAY_MS;
}

/**
 * PURE (tested): did the request fail because the server could not be reached
 * (no signal, timeout, server down), as opposed to the server answering that
 * there is no session? api.ts throws `API <path> → <status> <text>` for an
 * HTTP answer; anything else is a network failure.
 */
export function isUnreachableError(err: unknown): boolean {
  const msg = err instanceof Error ? err.message : String(err);
  return !/→ (401|403)\b/.test(msg);
}

/** Store a successful /me answer with the time it was received. */
export function saveMeSnapshot(me: SubscriptionMe, now: number = Date.now()): void {
  try {
    const snap: MeSnapshot = { me, checkedAt: now };
    localStorage.setItem(SNAPSHOT_KEY, JSON.stringify(snap));
    localStorage.setItem(LEGACY_TIER_KEY, me?.tier ?? "free");
  } catch {
    /* storage full / disabled: offline launches open as the free reader */
  }
}

/** The server said there is no session: forget the stored membership. */
export function clearMeSnapshot(): void {
  try {
    localStorage.removeItem(SNAPSHOT_KEY);
    localStorage.removeItem(LEGACY_TIER_KEY);
  } catch {
    /* ignore */
  }
}

/**
 * The stored membership, if it still stands with no server in reach; null
 * when there is none or the grace has run out.
 */
export function readOfflineMe(now: number = Date.now()): SubscriptionMe | null {
  try {
    const raw = localStorage.getItem(SNAPSHOT_KEY);
    if (!raw) return null;
    const snap = JSON.parse(raw) as MeSnapshot;
    if (!snap || typeof snap !== "object" || !snap.me) return null;
    return offlineGraceStands(snap.checkedAt, now) ? snap.me : null;
  } catch {
    return null;
  }
}

/** Tier to read the device's stored content under before /me has answered. */
export function provisionalTier(now: number = Date.now()): string {
  return readOfflineMe(now)?.tier ?? "free";
}

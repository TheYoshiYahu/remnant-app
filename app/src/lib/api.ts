import * as outbox from "./userOutbox";
/**
 * Typed client for the Remnant of Promise Bible API.
 *
 * Production API: https://api.bible.remnantofpromise.org/v1/...
 *   (Session 40 lock — moved off bible.remnantofpromise.org so the PWA
 *   can claim the bare subdomain. The api. subdomain serves the FastAPI
 *   service; the bare subdomain serves the static PWA.)
 *
 * Override at build time with VITE_API_BASE — Render Static Site sets
 * this in the build env per hosting/render.yaml; localhost dev can set
 * it in app/.env.local to point at a local FastAPI uvicorn instance.
 *
 * SSO (Session 36 + Session 40): the cross-subdomain cookie at
 * Domain=.remnantofpromise.org is visible to both
 * bible.remnantofpromise.org (the PWA) and api.bible.remnantofpromise.org
 * (the API), so the existing rop_jwt cookie flow keeps working across
 * the subdomain split. When present, the JWT is also attached as
 * Authorization: Bearer on every API call. The API still allows
 * credentials via CORS, and includes the PWA origin in CORS_ORIGINS.
 * Anonymous callers — no cookie, no header — see the 66-book free canon.
 *
 * S176 — native auth path. The Capacitor native shell loads from
 * https://localhost, which can't see the .remnantofpromise.org cookie.
 * The native shell stores its JWT in Capacitor Preferences via
 * lib/native-auth.ts after the system-browser sign-in flow lands the
 * token through the /auth-callback deep link. readAccessToken() below
 * checks the in-memory native-token cache FIRST, then falls back to
 * the document.cookie path used by the PWA. Both code paths end at the
 * same Authorization: Bearer attach — the API treats them identically
 * (api/auth.py reads either the cookie or the header). credentials:
 * "include" stays in every call because the cookie path on the PWA
 * still relies on it (the native shell's fetch ignores the credentials
 * flag — no cookie to send anyway).
 */

import { getCachedNativeToken } from "./native-auth";
import type { StudyBlock } from "./study-blocks";

const API_BASE: string =
  import.meta.env.VITE_API_BASE ?? "https://api.bible.remnantofpromise.org/v1";

const SSO_COOKIE_NAME = "rop_jwt";

/**
 * Read the JWT from the `rop_jwt` cookie if present.
 *
 * Returns null when the cookie is not set, when document is undefined
 * (SSR safety), or when the cookie value is empty. The fetch helper
 * still sends the cookie via credentials: 'include' regardless — this
 * function is the JS-side path that attaches a Bearer header for
 * direct-API debug + future mobile-client parity.
 */
function readJwtCookie(): string | null {
  if (typeof document === "undefined") return null;
  const prefix = `${SSO_COOKIE_NAME}=`;
  const parts = document.cookie ? document.cookie.split("; ") : [];
  for (const part of parts) {
    if (part.startsWith(prefix)) {
      const value = part.slice(prefix.length);
      return value ? decodeURIComponent(value) : null;
    }
  }
  return null;
}

/**
 * Resolve the access token from whichever source has one — the
 * native-shell Preferences cache OR the PWA cookie. Native cache wins
 * when both are present (which won't happen in practice — native
 * shells don't see the cookie, PWA shells don't run the
 * Preferences-loader effect — but the precedence keeps the contract
 * explicit). Returns null when neither path has a token; callers send
 * the request anonymously and the API returns the 66-book free canon.
 */
function readAccessToken(): string | null {
  const native = getCachedNativeToken();
  if (native) return native;
  return readJwtCookie();
}
outbox.setTokenReader(readAccessToken);

// ----- Response shapes (mirror api/models.py) ----------------------------

export type WitnessCategory =
  | "canon"
  | "apocrypha"
  | "pseudepigrapha"
  | "apostolic_fathers"
  | "apocryphal_gospels"
  | "historical_witness"
  | "disputed_witness";

export type ContentTier =
  | "free"
  | "study_notes"
  | "extras"
  | "complete_study"
  | "everything";

export interface BookSummary {
  id: number;
  slug: string;
  title: string;
  short_title: string | null;
  canonical_order: number;
  witness_category: WitnessCategory;
  tier_required: ContentTier;
  // show-all-gate-access: present only when listBooks({ includeLocked: true }).
  // true = the book is in the library but the caller's tier can't open it
  // (render visible-but-locked). undefined in the default tier-filtered mode.
  locked?: boolean;
  abstract: string | null;
  // S232 — the owning edition's slug. The API has always returned this
  // (api/models.py BookSummary.edition_slug); the field was simply absent
  // from this interface. It is now load-bearing: the reader keys
  // paragraph_starts.json by `edition::slug` (so two same-slug books in
  // different editions can't collide), and the book-picker suppresses the
  // duplicate apocrypha edition by edition_slug.
  edition_slug: string;
}

export interface BookDetail extends BookSummary {
  chapter_count: number;
}

export interface ChapterSummary {
  id: number;
  chapter_number: number;
  chapter_title: string | null;
  verse_count: number;
}

export interface BookChaptersResponse {
  book: BookSummary;
  chapters: ChapterSummary[];
}

export interface Verse {
  id: number;
  verse_number: number;
  text: string;
}

export interface ChapterDetail {
  book: BookSummary;
  chapter: ChapterSummary;
  chapter_intro: string | null;
  verses: Verse[];
  /** S452 — true when the caller's tier can't open the book and the server
   *  sent only the chapter's first paragraph (the free taste of a partner-
   *  library book). `chapter.verse_count` is still the full count. */
  teaser?: boolean;
}

export interface HealthResponse {
  status: "ok" | "degraded";
  schema_version: string | null;
  db_reachable: boolean;
  checked_at: string;
}

// ----- Chapter-end cross-reference card (Session 74) ---------------------
//
// Mirrors api/models.py ChapterEndCardResponse. The endpoint returns
// the per-verse cross-reference list (one block per chapter verse that
// has at least one curated target) plus the framework-diagnostic
// threads (each thread that has at least one member whose source verse
// falls in the rendered chapter). Every cross_references row is a
// curated framework-bearing call — the Session 75 rollback closed the
// TSK comprehensive-baseline direction, so the apparatus grows by
// curated threads on Yoshi's design call, not by corpus ingestion. The
// PWA hides the card entirely when both lists come back empty (the
// expected state for any chapter the apparatus hasn't reached yet).

export interface CrossRefTarget {
  verse_id: number;
  book_slug: string;
  chapter_number: number;
  verse_number: number;
  preview: string;
  source: string;
  tier_required: ContentTier;
}

export interface BaselineSourceVerse {
  verse_number: number;
  preview: string;
}

export interface BaselineEntry {
  source_verse: BaselineSourceVerse;
  targets: CrossRefTarget[];
}

export interface ThreadAnchor {
  book_slug: string;
  chapter_number: number;
  verse_start: number;
  verse_end: number;
}

export interface ThreadMemberTarget {
  book_slug: string;
  chapter_number: number;
  verse_number: number;
  preview: string;
}

export interface ThreadMember {
  sort_order: number;
  source_verse_number: number;
  target: ThreadMemberTarget;
  member_note: string | null;
}

export interface ChapterEndThread {
  slug: string;
  title: string;
  summary_md: string;
  anchor: ThreadAnchor | null;
  tier_required: ContentTier;
  members_in_chapter: ThreadMember[];
}

export interface ChapterEndCardBookRef {
  slug: string;
  title: string;
  edition_slug: string;
}

export interface ChapterEndCardChapterRef {
  number: number;
  title: string | null;
}

export interface ChapterEndCardResponse {
  book: ChapterEndCardBookRef;
  chapter: ChapterEndCardChapterRef;
  baseline: BaselineEntry[];
  threads: ChapterEndThread[];
}

// ----- The Witness (working title: Red Pill) — Session 204 -----------------
//
// Mirrors api/models.py WitnessEntry / ChapterWitnessResponse. The
// inverted red-letter overlay: one entry per marked verse in the
// chapter, each carrying the full come-and-see tap-card (both sides
// quoted in full, stand-alone italics, sacred names intact). Free
// tier — the proclamation surface. Pill-generic by design: the
// Kingdom (blue pill) rides the same shape next.

export type WitnessClaimClass = "direct" | "title" | "act" | "structural";

export interface WitnessEntry {
  verse_id: number;
  verse_number: number;
  claim_class: WitnessClaimClass;
  class_label: string;
  card_title: string;
  card_md: string;
  anchor_refs: string[];
}

export interface ChapterWitnessResponse {
  book: ChapterEndCardBookRef;
  chapter: ChapterEndCardChapterRef;
  entries: WitnessEntry[];
}

// ----- The Kingdom (working title: Blue Pill) — Session 205 ---------------
//
// Mirrors api/models.py KingdomEntry / ChapterKingdomResponse. The
// nothing-new overlay: every new-testament mention of what the
// Messiah did, what the good news is, what the kingdom is, what grace
// is — paired with the scripture it was taught from, both quoted in
// full. Free tier — the proclamation surface. Register: the two
// sticks of Ezekiel 37:15-22 — metallic emerald + metallic gold
// joined in one pill.

export type KingdomStrand =
  | "gathering"
  | "good_news"
  | "kingdom"
  | "grace"
  | "teaching";

export interface KingdomEntry {
  verse_id: number;
  verse_number: number;
  strand: KingdomStrand;
  strand_label: string;
  card_title: string;
  card_md: string;
  anchor_refs: string[];
}

export interface ChapterKingdomResponse {
  book: ChapterEndCardBookRef;
  chapter: ChapterEndCardChapterRef;
  entries: KingdomEntry[];
}

// ----- Tiered commentary surface (Session 112) ---------------------------
//
// Mirrors api/models.py ChapterCommentaryResponse. Returns every
// commentary_entries row scoped to the chapter (chapter_id matches,
// verse_id is null) with tier-gating applied per row. Locked rows come
// back with body=null + locked=true so the PWA can render an upgrade
// affordance in place of the content. The free chapter_intro is NOT
// included here — it rides on ChapterDetail.chapter_intro and renders
// above this surface in the PWA stack.

export type SurfaceKind = "inline" | "featured" | "deep_dive";

export interface ChapterCommentaryEntry {
  id: number;
  title: string | null;
  body: string | null;
  surface_kind: SurfaceKind;
  tier_required: ContentTier;
  locked: boolean;
}

export interface ChapterCommentaryResponse {
  book: ChapterEndCardBookRef;
  chapter: ChapterEndCardChapterRef;
  entries: ChapterCommentaryEntry[];
}

// ----- Highlights (Session 113) ------------------------------------------
//
// Locked per DESIGN_LANGUAGE.md §6, §7, §8 (S77/S78):
//   - 12 tribe-palette colors + 1 neon-yellow free baseline
//   - 3 mark styles: fill (translucent tinted background), underline
//     (3px body solid colored line), outline (4-direction text-shadow,
//     same technique as the sacred-name treatment in §2)
//   - Free tier: 1 color (neon_yellow) × 1 style (fill) = 1 mark config
//   - $1.99+: 13 colors × 3 styles = 39 mark configs (12 × 3 paid +
//     neon_yellow × 3 — the neon-yellow free baseline still works at
//     paid tiers + the underline/outline styles unlock for it too)
//   - One mark per (user, verse) — re-marking replaces
//   - Free-form color-meaning dictionary at $1.99 (empty by default,
//     no preloaded framework labels in V1)

export type HighlightColor =
  | "neon_yellow"
  | "crimson"
  | "tangerine"
  | "honey"
  | "sage"
  | "emerald"
  | "teal"
  | "sky_blue"
  | "periwinkle"
  | "lilac"
  | "magenta"
  | "rose"
  | "parchment";

export type MarkStyle = "fill" | "underline" | "outline";

/** The canonical picker render order. Mirrors PALETTE_ORDER in api/main.py. */
export const HIGHLIGHT_PALETTE_ORDER: readonly HighlightColor[] = [
  "neon_yellow",
  "crimson",
  "tangerine",
  "honey",
  "sage",
  "emerald",
  "teal",
  "sky_blue",
  "periwinkle",
  "lilac",
  "magenta",
  "rose",
  "parchment",
] as const;

/** The 12 tribe-palette colors (without neon_yellow). */
export const HIGHLIGHT_TRIBE_COLORS: readonly HighlightColor[] =
  HIGHLIGHT_PALETTE_ORDER.slice(1);

/** Exact hex per DESIGN_LANGUAGE.md §6 + §7. */
export const HIGHLIGHT_HEX: Record<HighlightColor, string> = {
  neon_yellow: "#FFE600",
  crimson: "#D14555",
  tangerine: "#F0A050",
  honey: "#E8C04A",
  sage: "#97C459",
  emerald: "#4DAE7F",
  teal: "#5FB8B0",
  sky_blue: "#87C5E8",
  periwinkle: "#9F9FE0",
  lilac: "#D4B0E0",
  magenta: "#E060A5",
  rose: "#D17BA4",
  parchment: "#C5B795",
};

export const MARK_STYLES: readonly MarkStyle[] = [
  "fill",
  "underline",
  "outline",
] as const;

export interface Highlight {
  id: string;
  verse_id: number;
  color: HighlightColor;
  style: MarkStyle;
  /** S424 — sub-verse anchor over verse_words.position. null/null = a
   *  whole-verse mark (every pre-S424 highlight); word_start === word_end
   *  = one word; word_start < word_end = a phrase. The reader paints only
   *  the covered word spans when these are set. */
  word_start: number | null;
  word_end: number | null;
  created_at: string;
}

export interface ChapterHighlightsResponse {
  highlights: Highlight[];
}

export interface CreateHighlightRequest {
  verse_id: number;
  color: HighlightColor;
  /** S424 — optional sub-verse anchor. Omit for a whole-verse mark. When
   *  set, both are required, 1 <= word_start <= word_end, and both must be
   *  real verse_words.position values on the verse. */
  word_start?: number | null;
  word_end?: number | null;
  style: MarkStyle;
}

export interface HighlightLabel {
  color: HighlightColor;
  /** S422 — labels are keyed by (color, style); each style of a color
   *  carries its own independent meaning. */
  style: MarkStyle;
  label: string;
  /** Tier needed to APPLY this (color, style) mark — the higher of the
   *  color's and the style's unlock tier (free only for neon_yellow ·
   *  fill). */
  tier_required: ContentTier;
}

export interface HighlightLabelsResponse {
  labels: HighlightLabel[];
}

export interface UpdateHighlightLabelEntry {
  color: HighlightColor;
  /** S422 — the mark style this label applies to. */
  style: MarkStyle;
  label: string;
}

export interface UpdateHighlightLabelsRequest {
  labels: UpdateHighlightLabelEntry[];
}

// ----- Subscription types (Session 38) -----------------------------------
//
// Mirror api/subscriptions.py's request/response shapes. The me-endpoint
// returns status='none' when the partner has no subscription row yet —
// the reader chrome uses that to decide between "Upgrade" and "Manage".

export type SubscriptionStatus =
  | "none"
  | "trialing"
  | "active"
  | "past_due"
  | "canceled"
  | "unpaid"
  | "incomplete"
  | "incomplete_expired";

export type BillingCadence = "monthly" | "annual";

export type PartnerTier =
  | "free"
  | "study_notes"
  | "extras"
  | "complete_study"
  | "everything";

export interface SubscriptionMe {
  status: SubscriptionStatus;
  tier: PartnerTier | null;
  cadence: BillingCadence | null;
  is_founder_pricing: boolean;
  is_promo_subscriber: boolean;
  locked_price_cents: number | null;
  current_period_end: string | null;
  cancel_at_period_end: boolean;
}

export interface CheckoutCreateRequest {
  tier: Exclude<PartnerTier, "free">;
  cadence: BillingCadence;
  is_founder: boolean;
  /** S467: set when the reader arrived from the win-back email. */
  offer?: "winback";
  success_url: string;
  cancel_url: string;
}

export interface CheckoutCreateResponse {
  checkout_url: string;
  stripe_session_id: string;
}

/**
 * Session 39 — partner-initiated cancellation response.
 *
 * Mirrors SubscriptionMe so the Manage surface can swap rendered state
 * in place from the response without a follow-up /me fetch. tier /
 * cadence / locked_price_cents are preserved through the wind-down —
 * the partner keeps access through current_period_end and the forever-
 * locked price stays with them if they resubscribe later.
 */
export interface CancelResponse {
  status: SubscriptionStatus;
  tier: PartnerTier | null;
  cadence: BillingCadence | null;
  is_founder_pricing: boolean;
  is_promo_subscriber: boolean;
  locked_price_cents: number | null;
  current_period_end: string | null;
  cancel_at_period_end: boolean;
}

// ----- Fetch helpers -----------------------------------------------------

/**
 * Combine multiple AbortSignals into one that aborts as soon as any input
 * does. Lets us layer a request timeout on top of a caller-supplied cancel
 * signal without relying on AbortSignal.any (absent in older WebViews).
 */
function anySignal(signals: AbortSignal[]): AbortSignal {
  const ctl = new AbortController();
  const onAbort = () => {
    ctl.abort();
    for (const s of signals) s.removeEventListener("abort", onAbort);
  };
  for (const s of signals) {
    if (s.aborted) {
      onAbort();
      break;
    }
    s.addEventListener("abort", onAbort);
  }
  return ctl.signal;
}

async function get<T>(
  path: string,
  options?: { signal?: AbortSignal; timeoutMs?: number },
): Promise<T> {
  const headers: Record<string, string> = { Accept: "application/json" };
  const token = readAccessToken();
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }
  // Optional client-side timeout. A slow or hung server (e.g. one holding the
  // connection open while its DB pool is starved) would otherwise leave the
  // fetch promise PENDING forever, spinning a loader with no way out. When
  // timeoutMs is set we abort after it elapses so the promise REJECTS and the
  // caller's .catch surfaces the existing error state. Composed with any
  // caller signal so SearchModal's debounce-cancel still works.
  const timeoutMs = options?.timeoutMs;
  const timeoutCtl =
    timeoutMs != null && typeof AbortController !== "undefined"
      ? new AbortController()
      : null;
  const timer =
    timeoutCtl != null
      ? setTimeout(() => timeoutCtl?.abort(), timeoutMs)
      : null;
  const signal = timeoutCtl
    ? options?.signal
      ? anySignal([options.signal, timeoutCtl.signal])
      : timeoutCtl.signal
    : options?.signal;
  try {
    const res = await fetch(`${API_BASE}${path}`, {
      headers,
      // Include the rop_jwt cookie on cross-subdomain requests. The API
      // accepts the cookie directly when no Authorization header is
      // present; sending both is the belt-and-suspenders default so
      // SSR/incognito/cookie-block edge cases still resolve cleanly.
      credentials: "include",
      // Session 125 (W6 Search V1 UI) — optional AbortSignal so the
      // SearchModal can cancel in-flight requests when the partner types
      // faster than the debounce window resolves. AbortError must be
      // swallowed by the caller (not surfaced as a real error).
      signal,
    });
    if (!res.ok) {
      throw new Error(`API ${path} → ${res.status} ${res.statusText}`);
    }
    return (await res.json()) as T;
  } finally {
    if (timer != null) clearTimeout(timer);
  }
}

async function post<TReq, TRes>(path: string, body: TReq): Promise<TRes> {
  const headers: Record<string, string> = {
    Accept: "application/json",
    "Content-Type": "application/json",
  };
  const token = readAccessToken();
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }
  const res = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers,
    credentials: "include",
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    // Try to surface the FastAPI {detail: "..."} message; fall back to status text.
    let detail = res.statusText;
    try {
      const json = (await res.json()) as { detail?: string };
      if (json.detail) detail = json.detail;
    } catch {
      // Body wasn't JSON; keep statusText.
    }
    throw new Error(`API ${path} → ${res.status} ${detail}`);
  }
  return (await res.json()) as TRes;
}

async function put<TReq, TRes>(path: string, body: TReq): Promise<TRes> {
  const headers: Record<string, string> = {
    Accept: "application/json",
    "Content-Type": "application/json",
  };
  const token = readAccessToken();
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }
  const res = await fetch(`${API_BASE}${path}`, {
    method: "PUT",
    headers,
    credentials: "include",
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const json = (await res.json()) as { detail?: string };
      if (json.detail) detail = json.detail;
    } catch {
      // not JSON
    }
    throw new Error(`API ${path} → ${res.status} ${detail}`);
  }
  return (await res.json()) as TRes;
}

async function patch<TReq, TRes>(path: string, body: TReq): Promise<TRes> {
  const headers: Record<string, string> = {
    Accept: "application/json",
    "Content-Type": "application/json",
  };
  const token = readAccessToken();
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }
  const res = await fetch(`${API_BASE}${path}`, {
    method: "PATCH",
    headers,
    credentials: "include",
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const json = (await res.json()) as { detail?: string };
      if (json.detail) detail = json.detail;
    } catch {
      // not JSON
    }
    throw new Error(`API ${path} → ${res.status} ${detail}`);
  }
  return (await res.json()) as TRes;
}

async function del(path: string): Promise<void> {
  const headers: Record<string, string> = { Accept: "application/json" };
  const token = readAccessToken();
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }
  const res = await fetch(`${API_BASE}${path}`, {
    method: "DELETE",
    headers,
    credentials: "include",
  });
  if (!res.ok && res.status !== 204) {
    let detail = res.statusText;
    try {
      const json = (await res.json()) as { detail?: string };
      if (json.detail) detail = json.detail;
    } catch {
      // not JSON
    }
    throw new Error(`API ${path} → ${res.status} ${detail}`);
  }
}

// ----- Endpoints ---------------------------------------------------------

export function getHealth(): Promise<HealthResponse> {
  return get<HealthResponse>("/health");
}

export interface ContentVersionResponse {
  version: string;
}

/**
 * Fetch the server's opaque content-version token (see lib/contentVersion.ts).
 *
 * Bypasses BOTH the HTTP cache (`cache: "no-store"`) and the shared get()
 * helper, because the whole point of the token is to be always-fresh: a
 * cached token would defeat the stale-content self-heal it gates. No auth
 * header is needed — the token is the same for every caller. A network
 * failure (offline) rejects, and the caller treats that as "can't check,
 * leave the local caches alone" so offline reading is never disturbed.
 */
export async function getContentVersion(): Promise<ContentVersionResponse> {
  const res = await fetch(`${API_BASE}/content-version`, {
    headers: { Accept: "application/json" },
    cache: "no-store",
  });
  if (!res.ok) {
    throw new Error(`API /content-version → ${res.status} ${res.statusText}`);
  }
  return (await res.json()) as ContentVersionResponse;
}

/**
 * Fetch the requester's most-recent subscription row.
 *
 * Returns `{status: "none"}` for partners with no row (anonymous +
 * SSO-authenticated-but-not-yet-subscribed). 401 is thrown when no JWT
 * cookie is present at all — the reader treats that as anonymous +
 * routes to the WordPress sign-in flow before showing /pricing.
 */
export function getSubscriptionMe(): Promise<SubscriptionMe> {
  return get<SubscriptionMe>("/subscriptions/me");
}

/**
 * Create a Stripe Checkout Session for the requested tier × cadence ×
 * founder tuple. Returns the URL the browser navigates to (the Stripe-
 * hosted checkout page). The page surfaces an "Add promotion code"
 * field automatically because the API sets `allow_promotion_codes=True`
 * on the session.
 */
export function createCheckoutSession(
  body: CheckoutCreateRequest
): Promise<CheckoutCreateResponse> {
  return post<CheckoutCreateRequest, CheckoutCreateResponse>(
    "/subscriptions/checkout",
    body
  );
}

/**
 * Cancel the partner's active subscription.
 *
 * Sets cancel_at_period_end=True on Stripe; access continues through
 * the end of the current billing period and the locked price is
 * preserved on the row. Idempotent — clicking Cancel twice no-ops the
 * second call and returns the current row state. Throws on 4xx/5xx
 * (handled by the caller — surface the API's `detail` string as the
 * partner-facing error).
 */
export function cancelSubscription(): Promise<CancelResponse> {
  return post<Record<string, never>, CancelResponse>(
    "/subscriptions/cancel",
    {}
  );
}

/**
 * S443 — move an existing paid subscription to a higher tier (or monthly →
 * annual, or keep a winding-down one). Modifies the ONE Stripe subscription
 * in place; Stripe charges the prorated difference now. Returns the updated
 * subscription. Throws with the API's plain-language detail on refusal.
 */
export function changeTier(body: {
  tier: string;
  cadence: "monthly" | "annual";
  is_founder: boolean;
}): Promise<SubscriptionMe> {
  return post<typeof body, SubscriptionMe>("/subscriptions/change-tier", body);
}

export function listBooks(opts?: {
  witnessCategory?: WitnessCategory;
  /** show-all-gate-access: return EVERY built book with a `locked` flag. */
  includeLocked?: boolean;
}): Promise<BookSummary[]> {
  const params = new URLSearchParams();
  if (opts?.witnessCategory) params.set("witness_category", opts.witnessCategory);
  if (opts?.includeLocked) params.set("include_locked", "true");
  const qs = params.toString() ? `?${params.toString()}` : "";
  return get<BookSummary[]>(`/books${qs}`);
}

export function getBook(slug: string): Promise<BookDetail> {
  return get<BookDetail>(`/books/${encodeURIComponent(slug)}`);
}

export function listChapters(slug: string): Promise<BookChaptersResponse> {
  return get<BookChaptersResponse>(
    `/books/${encodeURIComponent(slug)}/chapters`
  );
}

export function getChapter(
  slug: string,
  chapterNumber: number
): Promise<ChapterDetail> {
  return get<ChapterDetail>(
    `/books/${encodeURIComponent(slug)}/chapters/${chapterNumber}`
  ).then((d) => {
    for (const v of d.verses ?? [])
      verseMeta.set(v.id, { book_slug: d.book.slug, book_title: d.book.title,
        chapter_number: d.chapter.chapter_number, verse_number: v.verse_number, verse_text: v.text });
    return d;
  });
}

// S578 — book/chapter/verse of every verse the reader has opened, so a
// bookmark or highlight made with no signal can show in the Bookmarks
// list and My Study before the server has joined it.
interface VerseMeta { book_slug: string; book_title: string; chapter_number: number; verse_number: number; verse_text: string }
const verseMeta = new Map<number, VerseMeta>();
function verseRef(d?: VerseMeta): string | null {
  return d ? `${d.book_title} ${d.chapter_number}:${d.verse_number}` : null;
}

/**
 * Chapter-end cross-reference card.
 *
 * Returns the per-verse cross-reference list (one entry per chapter
 * verse with at least one curated target) plus the framework-
 * diagnostic threads (the five-thread overlay seeded in Sessions 73
 * and 74). Every cross_references row is curated and framework-
 * bearing — the TSK comprehensive-baseline direction rolled back at
 * Session 75. The reader UI calls this after a chapter renders and
 * hides the card entirely when both `baseline` and `threads` come
 * back empty.
 *
 * Canon-only at v1; `?edition=` lands when apocrypha-anchored curated
 * threads land.
 */
export function getChapterCrossReferences(
  slug: string,
  chapterNumber: number
): Promise<ChapterEndCardResponse> {
  return get<ChapterEndCardResponse>(
    `/books/${encodeURIComponent(slug)}/chapters/${chapterNumber}/cross-references`
  );
}

/**
 * The Witness marks for one chapter (Session 204 — working title:
 * Red Pill). Empty `entries` when the chapter carries no marks; the
 * reader renders nothing on that state. Free tier — no per-row tier
 * strip, ever.
 */
export function getChapterWitness(
  slug: string,
  chapterNumber: number
): Promise<ChapterWitnessResponse> {
  return get<ChapterWitnessResponse>(
    `/books/${encodeURIComponent(slug)}/chapters/${chapterNumber}/witness`
  );
}

/**
 * The Kingdom marks for one chapter (Session 205 — working title:
 * Blue Pill). Empty `entries` when the chapter carries no marks; the
 * reader renders nothing on that state. Free tier — no per-row tier
 * strip, ever.
 */
export function getChapterKingdom(
  slug: string,
  chapterNumber: number
): Promise<ChapterKingdomResponse> {
  return get<ChapterKingdomResponse>(
    `/books/${encodeURIComponent(slug)}/chapters/${chapterNumber}/kingdom`
  );
}

/**
 * Tiered chapter commentary (Session 112).
 *
 * Returns every commentary_entries row scoped to the chapter, with
 * tier-gating applied. Rows the caller's tier satisfies come back with
 * body populated; locked rows come back with body=null + locked=true
 * so the PWA can render an upgrade affordance (Yoshi's "catch the eye"
 * locked-state requirement). The free chapter_intro is NOT included
 * here — it stays on ChapterDetail.chapter_intro and renders above
 * the tiered stack in the reader.
 *
 * Canon-only at v1, same as the cross-references endpoint. Returns an
 * empty entries[] when the chapter has no commentary_entries rows yet
 * (most non-Matthew chapters as of S112); the renderer hides the
 * whole stack in that case.
 */
export function getChapterCommentary(
  slug: string,
  chapterNumber: number
): Promise<ChapterCommentaryResponse> {
  return get<ChapterCommentaryResponse>(
    `/books/${encodeURIComponent(slug)}/chapters/${chapterNumber}/commentary`
  );
}

/**
 * Highlights (Session 113).
 *
 * Per-partner verse marks. The picker UI calls these on long-press of a
 * verse + on swatch selection. All five endpoints require auth — free
 * callers can list / create / delete their own marks (with the tier-
 * restricted color + style); $1.99+ unlocks the full palette and the
 * free-form color-meaning dictionary.
 */
export function listChapterHighlights(
  bookSlug: string,
  chapterNumber: number,
  editionSlug = "canon"
): Promise<ChapterHighlightsResponse> {
  const qs = new URLSearchParams({
    book_slug: bookSlug,
    chapter_number: String(chapterNumber),
    edition_slug: editionSlug,
  });
  const path = `/highlights?${qs.toString()}`;
  lastHighlightChapterKey = path;
  return outbox.cachedRead(
    path,
    () => get<ChapterHighlightsResponse>(path),
    (data, ops) => ({ ...data, highlights: overlayHighlights(data.highlights, ops, path) })
  );
}

// S577 — the chapter the reader is marking in (set by the chapter load).
let lastHighlightChapterKey: string | undefined;
let lastBookmarkChapterKey: string | undefined;

function sameMark(a: { verse_id: number; color: string; style: string; word_start?: number | null; word_end?: number | null }, b: typeof a): boolean {
  return a.verse_id === b.verse_id && a.color === b.color && a.style === b.style &&
    (a.word_start ?? null) === (b.word_start ?? null) && (a.word_end ?? null) === (b.word_end ?? null);
}

function overlayHighlights(list: Highlight[], ops: outbox.OutboxOp[], key?: string): Highlight[] {
  let out = list.slice();
  for (const op of ops) {
    if (op.kind === "highlight.del") out = out.filter((h) => h.id !== op.id);
    else if (op.kind === "highlight.put" && (key === undefined || op.chapterKey === key)) {
      const b = op.body as CreateHighlightRequest;
      out = out.filter((h) => !sameMark(h, b as Highlight));
      out.push({ id: op.id, verse_id: b.verse_id, color: b.color, style: b.style,
        word_start: b.word_start ?? null, word_end: b.word_end ?? null,
        created_at: new Date(op.queuedAt).toISOString() });
    }
  }
  return out;
}

export function createOrReplaceHighlight(
  body: CreateHighlightRequest
): Promise<Highlight> {
  const id = outbox.tempId();
  return outbox.save<Highlight>({
    kind: "highlight.put",
    id,
    body,
    chapterKey: lastHighlightChapterKey,
    display: verseMeta.get(body.verse_id),
    send: () => post<CreateHighlightRequest, Highlight>("/highlights", body),
    local: () => ({ id, verse_id: body.verse_id, color: body.color, style: body.style,
      word_start: body.word_start ?? null, word_end: body.word_end ?? null,
      created_at: new Date().toISOString() }),
  });
}

export async function deleteHighlight(highlightId: string): Promise<void> {
  if (await outbox.foldIntoQueuedCreate(highlightId, "delete")) return;
  const id = await outbox.resolveId(highlightId);
  return outbox.save<void>({
    kind: "highlight.del", id,
    send: () => del(`/highlights/${encodeURIComponent(id)}`),
    local: () => undefined,
  });
}

export function getHighlightLabels(): Promise<HighlightLabelsResponse> {
  return outbox.cachedRead(
    "/highlights/labels",
    () => get<HighlightLabelsResponse>("/highlights/labels"),
    (data, ops) => overlayLabels(data, ops)
  );
}

function overlayLabels(data: HighlightLabelsResponse, ops: outbox.OutboxOp[]): HighlightLabelsResponse {
  const labels = data.labels.map((l) => ({ ...l }));
  for (const op of ops) {
    if (op.kind !== "labels.put") continue;
    for (const e of (op.body as UpdateHighlightLabelsRequest).labels) {
      const hit = labels.find((l) => l.color === e.color && l.style === e.style);
      if (hit) hit.label = e.label;
    }
  }
  return { ...data, labels };
}

export async function updateHighlightLabels(
  body: UpdateHighlightLabelsRequest
): Promise<HighlightLabelsResponse> {
  return outbox.save<HighlightLabelsResponse>({
    kind: "labels.put", id: "labels", body,
    send: () => put<UpdateHighlightLabelsRequest, HighlightLabelsResponse>("/highlights/labels", body),
    local: () => ({ labels: [] }),
  }).then(async (r) => {
    if (r.labels.length) return r;
    // Queued — hand back the kept list with this save laid over it.
    const kept = await outbox.keptRead<HighlightLabelsResponse>("/highlights/labels");
    return overlayLabels(kept ?? { labels: [] }, await outbox.pendingOps(outbox.currentUserKey()));
  });
}

// ----- Reading position (Session 116) ------------------------------------
//
// Single-row-per-user "where I left off" pointer. Schema-side and
// API-side documented in api/models.py + api/main.py. The PWA stores
// the same shape in localStorage as a parallel fallback for anonymous
// readers and for when the API is unreachable.
//
// Free-tier feature per DESIGN_LANGUAGE.md §9. No tier gate on either
// endpoint — every authenticated partner can resume.

export interface ReadingPositionResponse {
  book_slug: string;
  chapter_number: number;
  verse_number: number;
  updated_at: string;
}

export interface UpsertReadingPositionRequest {
  book_slug: string;
  chapter_number: number;
  verse_number: number;
}

/**
 * Fetch the authenticated partner's saved reading position.
 *
 * Returns the row when present; the caller catches and handles 404
 * ("no row yet — fall through to localStorage / Genesis 1") and 401
 * ("anonymous — fall through to localStorage / Genesis 1") the same
 * way. Both are normal first-visit / anonymous states, not errors.
 */
export function getReadingPosition(): Promise<ReadingPositionResponse> {
  return get<ReadingPositionResponse>("/reading-position");
}

/**
 * Save the partner's current reading position.
 *
 * The PWA calls this debounced (~1500ms) on chapter-change and on the
 * topmost-visible verse changing (IntersectionObserver). Anonymous
 * callers get a 401 from the API; the helper module
 * (lib/reading-position.ts) catches and writes localStorage instead.
 */
export function putReadingPosition(
  body: UpsertReadingPositionRequest
): Promise<ReadingPositionResponse> {
  return put<UpsertReadingPositionRequest, ReadingPositionResponse>(
    "/reading-position",
    body
  );
}

// ----- Display preferences cross-device sync (Session 173) ---------------
//
// Mirrors api/models.py DisplayPrefs. The wire shape is sparse — every
// field optional + null when absent on the row. The client treats null
// as "server has no preference for this key" and falls back to
// localStorage (then to the in-code default). On PUT the client sends
// the full intended state; the server replaces the JSONB column with
// the body (whole-object semantics, not partial merge — keeps the
// server canonical without merge-stale-state bugs across multi-device
// usage).

export type SacredNameMaskValue = "yahuah" | "yhwh";
export type ReaderThemeValue = "light" | "dark";
// S356 — `xlarge` added as a fourth step (S / M / L / XL). Backward-
// compatible: existing stored "small"/"medium"/"large" values stay valid,
// and the server `ReaderFontSize` Literal in api/models.py mirrors this.
export type ReaderFontSizeValue = "small" | "medium" | "large" | "xlarge";

export interface DisplayPrefs {
  sacred_name_mask: SacredNameMaskValue | null;
  hide_parentheticals: boolean | null;
  theme: ReaderThemeValue | null;
  font_size: ReaderFontSizeValue | null;
  interlinear_default: boolean | null;
  tts_voice: string | null;
}

/**
 * Fetch the authenticated partner's stored display preferences.
 *
 * The server returns an all-null DisplayPrefs when the row has never
 * been written; the helper module (lib/display-prefs-sync.ts) treats
 * that as "nothing to reconcile, localStorage is authoritative." 401
 * for anonymous callers — sync layer no-ops in that case (no signed-in
 * server canonical state to reconcile against).
 */
export function getDisplayPrefs(): Promise<DisplayPrefs> {
  return get<DisplayPrefs>("/me/display-prefs");
}

/**
 * Push the partner's current local display preferences to the server.
 *
 * Whole-object replacement on the row's JSONB column. Send only the
 * keys the partner has explicitly set (null/absent keys are omitted
 * server-side so the JSONB stays sparse).
 */
export function putDisplayPrefs(body: DisplayPrefs): Promise<DisplayPrefs> {
  return put<DisplayPrefs, DisplayPrefs>("/me/display-prefs", body);
}

// ----- Strong's tap-on-word (Session 121, Wheel 3) -----------------------
//
// Two client surfaces:
//   - getChapterWords(slug, chapter) — batched per-chapter fetch of every
//     verse's Strong's-tagged tokens, in one round trip. PWA fires this
//     alongside getChapter so tap-on-word becomes available without
//     firing N parallel /v1/verses/{id}/words requests (browsers cap
//     ~6 concurrent connections per host; long chapters like Psalm 119
//     would serialize badly).
//   - getStrongEntry(strongNumber) — one lexicon entry by primary key.
//     PWA fires this when a tagged word is tapped, modal renders the
//     response.
//
// Both endpoints public per §9 (free-tier feature). Anonymous callers
// get the same data; no auth/tier gate.

export type StrongLanguage = "hebrew" | "greek" | "aramaic";

export interface StrongEntry {
  strong_number: string;
  language: StrongLanguage;
  lemma: string;
  transliteration: string;
  pronunciation: string | null;
  short_definition: string | null;
  definition: string;
  derivation: string | null;
}

export interface VerseWord {
  position: number;
  surface: string;
  strong_number: string | null;
  /**
   * S168 — §28 interlinear extension fields. Populated for Companion+
   * callers (server-side tier-gate at the chapter-words endpoint);
   * null for anonymous + below-Companion callers. The PWA renders the
   * §28 InterlinearLayer column-stack from these fields.
   *
   * `morphology` is the raw STEPBible morph code (e.g., 'V-AAI-3S',
   * 'HR/Ncfsa'); the PWA decodes via lib/interlinear-helpers.ts's
   * formatMorphology. `lemma`/`transliteration`/`short_definition`
   * come from the joined strong_entries row. `language` drives font-
   * stack selection (SBL Hebrew / SBL BibLit / body fallback).
   */
  morphology?: string | null;
  lemma?: string | null;
  transliteration?: string | null;
  short_definition?: string | null;
  language?: "hebrew" | "greek" | "aramaic" | null;
}

export interface ChapterVerseWords {
  verse_id: number;
  verse_number: number;
  words: VerseWord[];
}

export interface ChapterWordsResponse {
  chapter_id: number;
  verses: ChapterVerseWords[];
}

/** Batched chapter-level Strong's-tagged-token alignment. */
export function getChapterWords(
  slug: string,
  chapterNumber: number
): Promise<ChapterWordsResponse> {
  return get<ChapterWordsResponse>(
    `/books/${encodeURIComponent(slug)}/chapters/${chapterNumber}/words`
  );
}

/** One Strong's lexicon entry. 'H0001' / 'G3056' canonical form. */
export function getStrongEntry(strongNumber: string): Promise<StrongEntry> {
  return get<StrongEntry>(`/strongs/${encodeURIComponent(strongNumber)}`);
}

export interface StrongOccurrence {
  verse_id: number;
  book_slug: string;
  book_title: string;
  chapter_number: number;
  verse_number: number;
  verse_text: string;
  position: number;
}

export interface StrongOccurrencesResponse {
  strong_number: string;
  total_count: number;
  occurrences: StrongOccurrence[];
}

/**
 * Concordance — every verse where the Strong's number appears, in
 * canonical book / chapter / verse order. Paginated (limit + offset)
 * because common words have thousands of occurrences. PWA renders the
 * first page inside the StrongsLookup modal under "Other verses using
 * this word" with a "Show more" affordance.
 */
export function getStrongOccurrences(
  strongNumber: string,
  opts?: { limit?: number; offset?: number }
): Promise<StrongOccurrencesResponse> {
  const params = new URLSearchParams();
  if (opts?.limit !== undefined) params.set("limit", String(opts.limit));
  if (opts?.offset !== undefined) params.set("offset", String(opts.offset));
  const qs = params.toString();
  return get<StrongOccurrencesResponse>(
    `/strongs/${encodeURIComponent(strongNumber)}/occurrences${
      qs ? `?${qs}` : ""
    }`
  );
}

// ----- Consonantal-skeleton lens ("Without the vowels") -------------------
//
// GET /v1/skeleton/{skeleton}      — entries sharing the bare consonant skeleton
// GET /v1/skeleton/{skeleton}/near — single-consonant-swap near matches
// The path param accepts a pointed lemma OR a bare skeleton (the server strips
// points), so the tapped word's lemma can be passed straight in. Hebrew/Aramaic.

// Strip Hebrew points + accents (U+0591–U+05C7) → bare consonant skeleton.
// Mirrors the server/build-script logic so the client can show the skeleton
// immediately and key the request.
export function toConsonantalSkeleton(lemma: string): string {
  return (lemma || "").replace(/[֑-ׇ]/g, "").trim();
}

export interface SkeletonEntry {
  strong_number: string;
  lemma: string;
  transliteration: string;
  short_definition: string | null;
  definition: string;
  usage_count: number;
}

export interface SkeletonGroupResponse {
  skeleton: string;
  entries: SkeletonEntry[];
}

export interface SkeletonNearGroup {
  near_skeleton: string;
  edit_kind: string;
  entries: SkeletonEntry[];
}

export interface SkeletonNearResponse {
  skeleton: string;
  near: SkeletonNearGroup[];
}

export function getSkeletonGroup(skeleton: string): Promise<SkeletonGroupResponse> {
  return get<SkeletonGroupResponse>(`/skeleton/${encodeURIComponent(skeleton)}`);
}

export function getSkeletonNear(skeleton: string): Promise<SkeletonNearResponse> {
  return get<SkeletonNearResponse>(
    `/skeleton/${encodeURIComponent(skeleton)}/near`
  );
}

// ----- Voice Journal -------------------------------------------------------
//
// Private per-user journal. Crisis-safety is on-device only (see
// lib/crisis-safety.ts) — nothing about emotional state is ever sent here.

export interface JournalEntry {
  id: string;
  title: string | null;
  body: string;
  section_label: string | null;
  created_at: string;
  updated_at: string;
}

export interface DevotionalReflection {
  id: string;
  topic: string;
  title: string;
  passage_ref: string | null;
  passage_text: string | null;
  reflection: string;
}

export function listJournal(): Promise<{ entries: JournalEntry[] }> {
  return outbox.cachedRead(
    "/journal",
    () => get<{ entries: JournalEntry[] }>("/journal"),
    (data, ops) => {
      let entries = data.entries.slice();
      for (const op of ops) {
        if (op.kind === "journal.del") entries = entries.filter((e) => e.id !== op.id);
        if (op.kind === "journal.add") {
          const b = op.body as { body: string; title?: string | null; section_label?: string | null };
          const at = new Date(op.queuedAt).toISOString();
          entries.unshift({ id: op.id, title: b.title ?? null, body: b.body,
            section_label: b.section_label ?? null, created_at: at, updated_at: at });
        }
      }
      return { ...data, entries };
    }
  );
}

export function createJournal(input: {
  body: string;
  title?: string | null;
  section_label?: string | null;
}): Promise<JournalEntry> {
  const id = outbox.tempId();
  return outbox.save<JournalEntry>({
    kind: "journal.add", id, body: input,
    send: () => post<typeof input, JournalEntry>("/journal", input),
    local: () => {
      const at = new Date().toISOString();
      return { id, title: input.title ?? null, body: input.body,
        section_label: input.section_label ?? null, created_at: at, updated_at: at };
    },
  });
}

export async function deleteJournal(entryId: string): Promise<void> {
  if (await outbox.foldIntoQueuedCreate(entryId, "delete")) return;
  const id = await outbox.resolveId(entryId);
  return outbox.save<void>({
    kind: "journal.del", id,
    send: () => del(`/journal/${encodeURIComponent(id)}`),
    local: () => undefined,
  });
}

export function getDevotional(
  topic?: string
): Promise<{ reflections: DevotionalReflection[] }> {
  const qs = topic ? `?topic=${encodeURIComponent(topic)}` : "";
  return get<{ reflections: DevotionalReflection[] }>(`/devotional${qs}`);
}

// ----- Reading Plans -------------------------------------------------------

export interface PlanPassage {
  label: string;
  book_slug: string | null;
  chapter: number | null;
}
export interface PlanDay {
  day_number: number;
  passages: PlanPassage[];
}
export interface ReadingPlanSummary {
  id: string;
  slug: string;
  title: string;
  description: string | null;
  day_count: number;
}
export interface ReadingPlanDetail extends ReadingPlanSummary {
  days: PlanDay[];
}
export interface PlanProgress {
  plan_id: string;
  plan_slug: string;
  current_day: number;
  completed_days: number[];
}

export function listPlans(): Promise<{ plans: ReadingPlanSummary[] }> {
  return get<{ plans: ReadingPlanSummary[] }>("/plans");
}
export function getPlan(slug: string): Promise<ReadingPlanDetail> {
  return get<ReadingPlanDetail>(`/plans/${encodeURIComponent(slug)}`);
}
export function getPlanProgress(): Promise<{ progress: PlanProgress[] }> {
  return get<{ progress: PlanProgress[] }>("/plans/progress");
}
export function updatePlanProgress(
  slug: string,
  body: { completed_day?: number; current_day?: number; start?: boolean }
): Promise<PlanProgress> {
  return put<typeof body, PlanProgress>(
    `/plans/${encodeURIComponent(slug)}/progress`,
    body
  );
}

// ----- Bookmarks (Session 124 — Wheel 5) ----------------------------------
//
// Per DESIGN_LANGUAGE.md §22 (locked S124): single-verse flag with richer
// metadata. All endpoints auth-required, all Free-tier (no tier gate per
// §9). All 13 color_tint values valid for every tier (bookmark color is
// personal organization, NOT marking vocabulary that creates the upgrade
// gate per §7).
//
// Distinct surface from highlights and notes — a verse can carry a
// bookmark AND notes AND up to 3 highlights simultaneously.

/** color_tint reuses the §6 13-color palette exactly. Alias for clarity. */
export type BookmarkColorTint = HighlightColor;

export interface Bookmark {
  id: string;
  verse_id: number;
  short_description: string | null;
  tags: string[] | null;
  color_tint: BookmarkColorTint | null;
  created_at: string;
  updated_at: string;
}

export interface ChapterBookmarksResponse {
  bookmarks: Bookmark[];
}

export interface CreateOrReplaceBookmarkRequest {
  verse_id: number;
  short_description?: string | null;
  tags?: string[] | null;
  color_tint?: BookmarkColorTint | null;
}

/** List the partner's bookmarks for one chapter. */
export function listChapterBookmarks(
  bookSlug: string,
  chapterNumber: number
): Promise<ChapterBookmarksResponse> {
  const qs = new URLSearchParams({
    book_slug: bookSlug,
    chapter_number: String(chapterNumber),
  });
  const path = `/bookmarks?${qs.toString()}`;
  lastBookmarkChapterKey = path;
  return outbox.cachedRead(
    path,
    () => get<ChapterBookmarksResponse>(path),
    (data, ops) => {
      let bookmarks = data.bookmarks.slice();
      for (const op of ops) {
        if (op.kind === "bookmark.del") bookmarks = bookmarks.filter((b) => b.id !== op.id);
        if (op.kind === "bookmark.put" && op.chapterKey === path) {
          const b = op.body as CreateOrReplaceBookmarkRequest;
          const prev = bookmarks.find((x) => x.verse_id === b.verse_id);
          bookmarks = bookmarks.filter((x) => x.verse_id !== b.verse_id);
          bookmarks.push(localBookmark(prev?.id ?? op.id, b, op.queuedAt, prev?.created_at));
        }
      }
      return { ...data, bookmarks };
    }
  );
}

function localBookmark(id: string, b: CreateOrReplaceBookmarkRequest, at: number, created?: string): Bookmark {
  const iso = new Date(at).toISOString();
  return { id, verse_id: b.verse_id, short_description: b.short_description ?? null,
    tags: b.tags ?? null, color_tint: b.color_tint ?? null,
    created_at: created ?? iso, updated_at: iso };
}

/** Create-or-edit a bookmark on one verse. */
export function createOrReplaceBookmark(
  body: CreateOrReplaceBookmarkRequest
): Promise<Bookmark> {
  const id = outbox.tempId();
  return outbox.save<Bookmark>({
    kind: "bookmark.put", id, body, chapterKey: lastBookmarkChapterKey,
    display: verseMeta.get(body.verse_id),
    send: () => post<CreateOrReplaceBookmarkRequest, Bookmark>("/bookmarks", body),
    local: () => localBookmark(id, body, Date.now()),
  });
}

/** Remove one bookmark. Idempotent — 204 even if already deleted. */
export async function deleteBookmark(bookmarkId: string): Promise<void> {
  if (await outbox.foldIntoQueuedCreate(bookmarkId, "delete")) return;
  const id = await outbox.resolveId(bookmarkId);
  return outbox.save<void>({
    kind: "bookmark.del", id,
    send: () => del(`/bookmarks/${encodeURIComponent(id)}`),
    local: () => undefined,
  });
}

// ----- Bookmarks Index (Session 166 — DESIGN_LANGUAGE.md §29) -------------
//
// Per DESIGN_LANGUAGE.md §29 (locked S166): partner's global bookmarks list.
// One read endpoint, auth-required, Free-tier (no paywall). Returns every
// bookmark across the canon joined with book + chapter + verse metadata,
// sorted by created_at DESC. The BookmarksIndex sheet renders the response
// in a flat scrollable list with navigate-on-tap rows.

export interface BookmarkIndexEntry {
  id: string;
  verse_id: number;
  book_slug: string;
  book_title: string;
  chapter_number: number;
  verse_number: number;
  verse_text: string;
  short_description: string | null;
  tags: string[] | null;
  color_tint: BookmarkColorTint | null;
  created_at: string;
  updated_at: string;
}

export interface BookmarksIndexResponse {
  bookmarks: BookmarkIndexEntry[];
}

/** List every bookmark the requesting partner has across the canon,
 *  joined with book + chapter + verse metadata, sorted newest-first. */
export function listBookmarksIndex(): Promise<BookmarksIndexResponse> {
  return outbox.cachedRead(
    "/bookmarks/index",
    () => get<BookmarksIndexResponse>("/bookmarks/index"),
    (data, ops) => ({ ...data, bookmarks: overlayBookmarkIndex(data.bookmarks, ops) })
  );
}

function overlayBookmarkIndex(list: BookmarkIndexEntry[], ops: outbox.OutboxOp[]): BookmarkIndexEntry[] {
  let out = list.slice();
  for (const op of ops) {
    if (op.kind === "bookmark.del") out = out.filter((b) => b.id !== op.id);
    if (op.kind === "bookmark.put") {
      const b = op.body as CreateOrReplaceBookmarkRequest;
      const at = new Date(op.queuedAt).toISOString();
      if (out.some((x) => x.verse_id === b.verse_id)) {
        out = out.map((x) => x.verse_id === b.verse_id
          ? { ...x, short_description: b.short_description ?? null, tags: b.tags ?? null,
              color_tint: b.color_tint ?? null, updated_at: at }
          : x);
      } else if (op.display) {
        // S578 — a bookmark on a new verse, made with no signal: newest first.
        out.unshift({ id: op.id, verse_id: b.verse_id, ...(op.display as VerseMeta),
          short_description: b.short_description ?? null, tags: b.tags ?? null,
          color_tint: b.color_tint ?? null, created_at: at, updated_at: at });
      }
    }
  }
  return out;
}

// ----- Notes V1 (Session 124 — Wheel 5) -----------------------------------
//
// Per DESIGN_LANGUAGE.md §22 (locked S124): single global notepad for the
// Free tier with verse-anchor injection. The PWA panel renders the
// chronological journal (oldest entry top → newest entry bottom). All
// endpoints auth-required, all Free-tier (no tier gate per §9).
//
// V1 ships GET/POST only. Edit/delete per-entry is a W8 ($1.99) affordance.

export interface NoteEntry {
  id: string;
  verse_id: number | null;
  chapter_id: number | null;
  title: string | null;
  body: string;
  /** Server-resolved verse reference (e.g. "Hosea 1:10") for verse-
   *  anchored entries. Null when the entry is free-form (verse_id null)
   *  or when the verse can't resolve in the canon edition. */
  verse_ref: string | null;
  created_at: string;
  updated_at: string;
}

export interface NotesResponse {
  notes: NoteEntry[];
}

export interface CreateNoteRequest {
  verse_id?: number | null;
  body: string;
  /** S203 — collections (Study Notes tier; free callers sending tags
   *  receive 403 with the upgrade trigger). */
  tags?: string[] | null;
}

/** List the partner's notes, ordered chronologically (oldest first). */
export function listNotes(): Promise<NotesResponse> {
  return outbox.cachedRead(
    "/notes",
    () => get<NotesResponse>("/notes"),
    (data, ops) => ({ ...data, notes: overlayNotes(data.notes, ops, (id, b, at, d) => ({
      id, verse_id: b.verse_id ?? null, chapter_id: null, title: null, body: b.body,
      verse_ref: verseRef(d), created_at: at, updated_at: at })) })
  );
}

function overlayNotes<N extends { id: string; body: string; updated_at: string }>(
  list: N[], ops: outbox.OutboxOp[], make: (id: string, b: CreateNoteRequest, at: string, d?: VerseMeta) => N
): N[] {
  let out = list.slice();
  for (const op of ops) {
    const at = new Date(op.queuedAt).toISOString();
    if (op.kind === "note.del") out = out.filter((n) => n.id !== op.id);
    if (op.kind === "note.add") out.push(make(op.id, op.body as CreateNoteRequest, at, op.display as VerseMeta | undefined));
    if (op.kind === "note.patch")
      out = out.map((n) => (n.id === op.id ? { ...n, ...(op.body as object), updated_at: at } : n));
  }
  return out;
}

/** Append a new entry to the partner's notepad. */
export async function appendNote(body: CreateNoteRequest): Promise<NoteEntry> {
  const id = outbox.tempId();
  const display = body.verse_id != null ? verseMeta.get(body.verse_id) : undefined;
  return outbox.save<NoteEntry>({
    kind: "note.add", id, body, display,
    // With no signal the free notepad's cap is checked on the phone: the
    // last count the server gave, plus every note made or removed since.
    guard: async () => {
      const kept = await outbox.keptOverlaid<StudyIndexResponse>("/study/index", overlayStudy);
      if (kept && kept.note_cap != null && kept.note_count >= kept.note_cap)
        throw new Error(`API /notes → 403 The free notepad holds ${kept.note_cap} notes. ` +
          "Upgrade to Study Notes ($1.99/mo) for unlimited notes, collections, search, and export.");
    },
    send: () => post<CreateNoteRequest, NoteEntry>("/notes", body),
    local: () => {
      const at = new Date().toISOString();
      return { id, verse_id: body.verse_id ?? null, chapter_id: null, title: null,
        body: body.body, verse_ref: verseRef(display), created_at: at, updated_at: at };
    },
  });
}

// ----- My Study (Session 203 — Session C) ----------------------------------
//
// The unified personal-apparatus home per the S203 signed-off proof:
// one payload carrying everything the partner has marked — notes,
// bookmarks, highlights — joined with verse + book metadata, plus the
// color-label dictionary and the free-tier note-cap meter. Search,
// the color filter, grouping, and export all run client-side over
// this payload (a partner's apparatus is hundreds of rows at most).

export interface StudyNoteEntry {
  id: string;
  verse_id: number | null;
  title: string | null;
  body: string;
  /** Collections — flat tags presented folder-style. */
  tags: string[] | null;
  verse_ref: string | null;
  verse_text: string | null;
  book_slug: string | null;
  chapter_number: number | null;
  verse_number: number | null;
  created_at: string;
  updated_at: string;
}

export interface StudyHighlightEntry {
  id: string;
  verse_id: number;
  color: HighlightColor;
  style: MarkStyle;
  book_slug: string;
  book_title: string;
  chapter_number: number;
  verse_number: number;
  verse_text: string;
  created_at: string;
}

export interface StudyIndexResponse {
  notes: StudyNoteEntry[];
  bookmarks: BookmarkIndexEntry[];
  highlights: StudyHighlightEntry[];
  labels: HighlightLabel[];
  note_count: number;
  /** Free-tier note ceiling (10), or null for paid tiers. */
  note_cap: number | null;
}

export interface UpdateNoteRequest {
  body?: string;
  /** Replaces the whole array when present; empty list clears. */
  tags?: string[] | null;
}

/** The partner's whole study apparatus in one payload. */
export function getStudyIndex(): Promise<StudyIndexResponse> {
  return outbox.cachedRead(
    "/study/index",
    () => get<StudyIndexResponse>("/study/index"),
    overlayStudy
  );
}

function overlayStudy(data: StudyIndexResponse, ops: outbox.OutboxOp[]): StudyIndexResponse {
  const notes = overlayNotes(data.notes, ops, (id, b, at, d) => ({
    id, verse_id: b.verse_id ?? null, title: null, body: b.body, tags: b.tags ?? null,
    verse_ref: verseRef(d), verse_text: d?.verse_text ?? null, book_slug: d?.book_slug ?? null,
    chapter_number: d?.chapter_number ?? null, verse_number: d?.verse_number ?? null,
    created_at: at, updated_at: at }));
  let highlights = data.highlights.slice();
  for (const op of ops) {
    if (op.kind === "highlight.del") highlights = highlights.filter((h) => h.id !== op.id);
    // S578 — a highlight made with no signal shows in My Study too.
    if (op.kind === "highlight.put" && op.display) {
      const b = op.body as CreateHighlightRequest;
      highlights = highlights.filter((h) => !sameMark(h, b as unknown as Highlight));
      highlights.push({ id: op.id, verse_id: b.verse_id, color: b.color, style: b.style,
        ...(op.display as VerseMeta), created_at: new Date(op.queuedAt).toISOString() });
    }
  }
  return { ...data, notes, highlights, bookmarks: overlayBookmarkIndex(data.bookmarks, ops),
    note_count: notes.length };
}

/** Edit a note's body and/or tags — Study Notes tier ($1.99+). */
export async function updateNote(
  noteId: string,
  body: UpdateNoteRequest,
): Promise<NoteEntry> {
  const localNote = (id: string): NoteEntry => {
    const at = new Date().toISOString();
    return { id, verse_id: null, chapter_id: null, title: null, body: body.body ?? "",
      verse_ref: null, created_at: at, updated_at: at };
  };
  if (await outbox.foldIntoQueuedCreate(noteId, { merge: body as Record<string, unknown> }))
    return localNote(noteId);
  const id = await outbox.resolveId(noteId);
  return outbox.save<NoteEntry>({
    kind: "note.patch", id, body,
    send: () => patch<UpdateNoteRequest, NoteEntry>(`/notes/${id}`, body),
    local: () => localNote(id),
  });
}

/** Delete (archive) a note — Study Notes tier ($1.99+). */
export async function deleteNote(noteId: string): Promise<void> {
  if (await outbox.foldIntoQueuedCreate(noteId, "delete")) return;
  const id = await outbox.resolveId(noteId);
  return outbox.save<void>({
    kind: "note.del", id,
    send: () => del(`/notes/${id}`),
    local: () => undefined,
  });
}

// ----- Search V1 (Session 125 — Wheel 6) ----------------------------------
//
// Per DESIGN_LANGUAGE.md §23 (locked S125): pg_trgm trigram search across
// the verses.text body of every book in every edition. Public endpoint
// (no auth), no tier filter — the PWA renders the gate-(c) tier-aware
// snippet card client-side via the new tier_required field on each hit,
// using the existing partnerAtOrAboveTier() helper in App.tsx for the
// tier-ladder resolution. See §23 *API surface* for the inline
// justification on client-side rendering vs server-side filtering.

export interface VerseSearchHit {
  verse_id: number;
  book_slug: string;
  book_title: string;
  chapter_number: number;
  verse_number: number;
  text: string;
  /** pg_trgm similarity score (0.0–1.0); higher = closer match. */
  similarity: number;
  /** books.tier_required for the source book; values match the
   *  content_tier enum: 'free' | 'study_notes' | 'extras' |
   *  'complete_study' | 'everything'. */
  tier_required: string;
  /** S352 — relevance tier: 1 exact phrase, 2 exact token(s),
   *  3 synonym, 4 trigram/fuzzy, 5 concept. Lower = stronger. Hits
   *  arrive in tier order; optional for back-compat. */
  match_tier?: number;
}

export interface VerseSearchResponse {
  query: string;
  /** S352 — TRUE total across the whole match set (count(*) OVER()),
   *  NOT the length of `hits`. Drives the "N of M" pager. */
  total: number;
  hits: VerseSearchHit[];
  /** S352 — page size / offset / mode echoed back by the server. */
  limit?: number;
  offset?: number;
  mode?: SearchMode;
}

/** S352 — search-mode toggle. 'exact' = phrase / exact-token FTS only;
 *  'related' = full expansion (synonyms + concept + fuzzy). */
export type SearchMode = "exact" | "related";

export interface SearchVersesOptions {
  /** Page size. Defaults to 50 (S352 killed the old 25-cap). */
  limit?: number;
  /** Pagination offset. Defaults to 0. */
  offset?: number;
  /** 'exact' | 'related'. Defaults to 'related'. */
  mode?: SearchMode;
  /** Restrict to these book slugs (search-within-a-book). Empty/omitted
   *  = whole canon + extras. */
  books?: string[];
  /** AbortController signal — cancels stale in-flight queries. */
  signal?: AbortSignal;
}

/**
 * Run a verse-text search (S352 v3 — relevance-ranked, paginated,
 * book-scoped, mode-toggled). Pass `signal` from an AbortController so a
 * fast-typing partner's old queries are cancelled before their late-
 * arriving responses can overwrite the current results render.
 *
 * Throws if the fetch fails. AbortError is the caller's signal that the
 * request was cancelled on purpose; the SearchModal swallows it.
 */
export function searchVerses(
  q: string,
  opts: SearchVersesOptions = {},
): Promise<VerseSearchResponse> {
  const { limit = 50, offset = 0, mode = "related", books, signal } = opts;
  const qs = new URLSearchParams({
    q,
    limit: String(limit),
    offset: String(offset),
    mode,
  });
  if (books) {
    for (const slug of books) {
      if (slug) qs.append("books", slug);
    }
  }
  return get<VerseSearchResponse>(`/verses/search?${qs.toString()}`, { signal });
}

// ----- Teachings — server-gated bodies (Session 421) ---------------------
//
// The Teachings tab lists every teaching's title + synopsis client-side (see
// lib/teachings/content.ts). A FREE teaching (Seed of Promise) also ships its
// body inline — no paywall to leak. A PAID teaching's body is NEVER in the
// bundle: it lives in the server-gated `teaching_bodies` table and is served
// ONLY to an entitled, authenticated caller by this endpoint. The detail view
// fetches it after the reader taps "Dive deeper", and only when the /me tier
// check has already shown the reveal control. The server re-checks entitlement
// (JWT + the same tier ladder every paid route uses): 401 anonymous, 403
// authed-but-not-entitled (body withheld), 404 unknown slug, 200 with the body.

/** Optional emphatic closing flourish — mirrors TeachingClosing (content.ts). */
export interface TeachingBodyClosing {
  lead: string;
  finish: string;
}

/** Optional book-cover promo — mirrors TeachingPromo (content.ts). */
export interface TeachingBodyPromo {
  image: string;
  alt: string;
  href: string;
  caption?: string | null;
}

export interface TeachingBodyResponse {
  slug: string;
  tier_required: ContentTier;
  /** The full teaching markdown — server-gated, never in the client bundle. */
  body: string;
  closing: TeachingBodyClosing | null;
  promos: TeachingBodyPromo[] | null;
}

/**
 * Fetch a server-gated teaching body. JWT-required; the server enforces the
 * teaching's tier_required against the caller's effective tier. Throws on
 * 401/403/404 (the get() helper surfaces the status). The detail view only
 * calls this once the reader is known-entitled, so a 403 here means the tier
 * drifted and the caller shows a gentle error rather than the body.
 */
export function getTeachingBody(slug: string): Promise<TeachingBodyResponse> {
  return get<TeachingBodyResponse>(
    `/teachings/${encodeURIComponent(slug)}/body`,
    // 15s guard so a stalled server degrades to the "couldn't be loaded…"
    // retry state instead of spinning "Opening the full teaching…" forever.
    { timeoutMs: 15000 },
  );
}

// ----- Phase 9.3 — Lexicon (Session 163) -------------------------------
//
// Combined endpoint per S163 Q3 decision (single round-trip per word-tap).
// The 403/404 surface is distinct: 403 = below Companion tier (render the
// tier-locked card with the §20 pattern); 404 = no entry (LexiconSheet's
// coverage-fallback empty state per §26); 200 = render the body + callout.

export type LexiconSource = "bdb" | "lsj" | "gesenius";

export interface LexiconEntry {
  source: LexiconSource;
  strong_number: string;
  lemma: string;
  transliteration: string | null;
  pronunciation: string | null;
  part_of_speech: string | null;
  short_definition: string | null;
  body_html: string;
  derivation: string | null;
  citations_count: number;
  disclaimer: string;
}

export interface LexiconCallout {
  strong_number: string;
  term_display: string;
  gloss_error_summary: string;
  body_md: string;
  red_lines_cited: string[];
  last_reviewed_at: string | null;
}

export interface LexiconResponse {
  strong_number: string;
  entries: LexiconEntry[];
  callout: LexiconCallout | null;
  available_sources: LexiconSource[];
}

export type LexiconFetchResult =
  | { status: "ok"; data: LexiconResponse }
  | { status: "tier-locked"; tierRequired: string }
  | { status: "not-found" }
  | { status: "error"; message: string };

/**
 * Fetch the combined lexicon payload for a Strong's number.
 *
 * Returns a tagged-union result so the LexiconSheet can render the
 * tier-locked card (403), the empty-state (404), or the body+callout
 * (200) without throwing on any of those status codes — only network
 * failures + unexpected statuses surface as `status: "error"`.
 */
export async function fetchLexiconEntry(
  strongNumber: string,
): Promise<LexiconFetchResult> {
  const path = `/lexicon/${encodeURIComponent(strongNumber)}`;
  const headers: Record<string, string> = { Accept: "application/json" };
  const token = readAccessToken();
  if (token) headers.Authorization = `Bearer ${token}`;
  try {
    const res = await fetch(`${API_BASE}${path}`, {
      headers,
      credentials: "include",
    });
    if (res.status === 403) {
      let tierRequired = "complete_study";
      try {
        const payload = (await res.json()) as {
          detail?: { tier_required?: string };
        };
        if (payload?.detail?.tier_required) {
          tierRequired = payload.detail.tier_required;
        }
      } catch {
        // body wasn't JSON; keep default
      }
      return { status: "tier-locked", tierRequired };
    }
    if (res.status === 404) {
      return { status: "not-found" };
    }
    if (!res.ok) {
      return { status: "error", message: `${res.status} ${res.statusText}` };
    }
    const data = (await res.json()) as LexiconResponse;
    return { status: "ok", data };
  } catch (e) {
    return {
      status: "error",
      message: e instanceof Error ? e.message : String(e),
    };
  }
}

// ----- Session 196 — Tool annotations (framework annotation-layer overlay) ----
//
// The generalized overlay (APP_BUILDOUT_ROADMAP "annotation layer", locked S194):
// every public-domain tool (Vincent's, Nave's, Maps, TSK, Nikkudot, interlinear
// gloss cells) ships as an untouched base, and this fetches the framework
// correction rendered beside it at point of use. BDB/LSJ word-callouts come from
// fetchLexiconEntry (they live in lexicon_callouts); this is every other tool.
//
// A missing overlay on a known tool is a normal 200 with annotation=null — the
// caller simply renders the PD base with no band — so only kill-switch (404),
// tier-lock (403), and network failures are exceptional.

export type AnnotationTool =
  | "bdb"
  | "lsj"
  | "strongs"
  | "vincents"
  | "interlinear"
  | "nikkudot"
  | "naves"
  | "maps"
  | "tsk";

export interface ToolAnnotation {
  tool: AnnotationTool;
  entry_key: string;
  term_display: string | null;
  conflict_summary: string;
  annotation_md: string;
  tier_required: string;
  red_lines_cited: string[];
  is_punch_list_only: boolean;
  last_reviewed_at: string | null;
}

export interface ToolAnnotationsResponse {
  tool: AnnotationTool;
  entry_key: string;
  annotation: ToolAnnotation | null;
  tool_live_count: number;
}

export type ToolAnnotationFetchResult =
  | { status: "ok"; data: ToolAnnotationsResponse }
  | { status: "tier-locked"; tierRequired: string }
  | { status: "not-found" }
  | { status: "error"; message: string };

/**
 * Fetch the framework annotation-layer overlay for a public-domain tool entry.
 *
 * Returns a tagged-union result mirroring fetchLexiconEntry so the overlay band
 * can render the tier-locked card (403), the disabled/unknown-tool empty (404),
 * or the correction band (200, annotation possibly null) without throwing.
 */
export async function fetchToolAnnotation(
  tool: AnnotationTool,
  entryKey: string,
): Promise<ToolAnnotationFetchResult> {
  // entry_key is a {path} param server-side; encode each path segment so ':'
  // and '.' in verse+lemma / verse-pair keys survive without being mangled.
  const safeKey = entryKey
    .split("/")
    .map((seg) => encodeURIComponent(seg))
    .join("/");
  const path = `/tool-annotations/${encodeURIComponent(tool)}/${safeKey}`;
  const headers: Record<string, string> = { Accept: "application/json" };
  const token = readAccessToken();
  if (token) headers.Authorization = `Bearer ${token}`;
  try {
    const res = await fetch(`${API_BASE}${path}`, {
      headers,
      credentials: "include",
    });
    if (res.status === 403) {
      let tierRequired = "complete_study";
      try {
        const payload = (await res.json()) as {
          detail?: { tier_required?: string };
        };
        if (payload?.detail?.tier_required) {
          tierRequired = payload.detail.tier_required;
        }
      } catch {
        // body wasn't JSON; keep default
      }
      return { status: "tier-locked", tierRequired };
    }
    if (res.status === 404) {
      return { status: "not-found" };
    }
    if (!res.ok) {
      return { status: "error", message: `${res.status} ${res.statusText}` };
    }
    const data = (await res.json()) as ToolAnnotationsResponse;
    return { status: "ok", data };
  } catch (e) {
    return {
      status: "error",
      message: e instanceof Error ? e.message : String(e),
    };
  }
}

// ----- Session 197 — public-domain tool surfaces ------------------------------
//
// Five PD reference tools come off "coming soon" this session, each shipping as
// an untouched annotated-foil base with the framework correction rendered beside
// it via fetchToolAnnotation (S196). All five are Companion-gated and share the
// lexicon_enabled kill-switch server-side. Every fetcher returns the same
// tagged-union shape as fetchLexiconEntry so the sheets render tier-locked (403),
// empty (404), or data (200) without throwing.

export type ToolFetchResult<T> =
  | { status: "ok"; data: T }
  | { status: "tier-locked"; tierRequired: string }
  | { status: "not-found" }
  | { status: "error"; message: string };

/** Shared GET → tagged-union resolver for the S197 tool surfaces. */
async function fetchTagged<T>(path: string): Promise<ToolFetchResult<T>> {
  const headers: Record<string, string> = { Accept: "application/json" };
  const token = readAccessToken();
  if (token) headers.Authorization = `Bearer ${token}`;
  try {
    const res = await fetch(`${API_BASE}${path}`, {
      headers,
      credentials: "include",
    });
    if (res.status === 403) {
      let tierRequired = "complete_study";
      try {
        const payload = (await res.json()) as {
          detail?: { tier_required?: string };
        };
        if (payload?.detail?.tier_required) tierRequired = payload.detail.tier_required;
      } catch {
        // keep default
      }
      return { status: "tier-locked", tierRequired };
    }
    if (res.status === 404) return { status: "not-found" };
    if (!res.ok) return { status: "error", message: `${res.status} ${res.statusText}` };
    const data = (await res.json()) as T;
    return { status: "ok", data };
  } catch (e) {
    return { status: "error", message: e instanceof Error ? e.message : String(e) };
  }
}

// ── Vincent's Word Studies ───────────────────────────────────────────────────
export interface VincentEntry {
  entry_key: string;
  book_slug: string;
  chapter: number;
  verse: number;
  verse_key: string;
  headword: string | null;
  body: string;
  source_vol: string | null;
}

export interface VincentVerseResponse {
  book_slug: string;
  chapter: number;
  verse: number;
  verse_key: string;
  entries: VincentEntry[];
}

export function fetchVincentsVerse(
  bookSlug: string,
  chapter: number,
  verse: number,
): Promise<ToolFetchResult<VincentVerseResponse>> {
  return fetchTagged<VincentVerseResponse>(
    `/vincents/${encodeURIComponent(bookSlug)}/${chapter}/${verse}`,
  );
}

// ── Compare-only versions (S221 data, S224 UI) ───────────────────────────────
// A comparison LENS, never a reader. fetchCompareChapter pulls at most ONE
// chapter (or a single verse via the `verse` arg) of one public-domain
// version beside the reader's primary text; there is no paging client-side
// because the endpoint exposes none. Companion-gated, so both fetchers return
// the same tagged union as the other study tools (tier-locked / not-found / ok).
export interface CompareVersion {
  id: number;
  slug: string;
  title: string;
  abbreviation: string;
  year: string | null;
  has_old_testament: boolean;
  has_new_testament: boolean;
  /** True only for Brenton's LXX — the picker badges it as the Septuagint. */
  is_septuagint: boolean;
  notes: string | null;
}

export interface CompareVersionsResponse {
  versions: CompareVersion[];
}

export interface CompareVerseRow {
  chapter: number;
  verse: number;
  /** LXX lettered sub-verse ('' for the base row, 'a'/'b' for continuations). */
  verse_suffix: string;
  text: string;
}

export interface CompareChapterResponse {
  version: CompareVersion;
  book_code: string;
  book_name: string;
  book_slug: string;
  chapter: number;
  /** The book's verified chapter total — bounds only; never a paging cursor. */
  chapter_count: number;
  scope: "verse" | "chapter";
  verses: CompareVerseRow[];
}

/** Every comparison-only version, for the picker. Companion-gated. */
export function fetchCompareVersions(): Promise<
  ToolFetchResult<CompareVersionsResponse>
> {
  return fetchTagged<CompareVersionsResponse>("/compare/versions");
}

/**
 * One verse (pass `verse`) or one whole chapter (omit it) of a comparison
 * version. The HARD CAP — at most one chapter, no paging — lives server-side;
 * this client only ever requests a single (version, book, chapter).
 */
export function fetchCompareChapter(
  versionId: number,
  bookSlug: string,
  chapter: number,
  verse?: number,
): Promise<ToolFetchResult<CompareChapterResponse>> {
  const q = verse != null ? `?verse=${verse}` : "";
  return fetchTagged<CompareChapterResponse>(
    `/compare/${versionId}/${encodeURIComponent(bookSlug)}/${chapter}${q}`,
  );
}

// ── Nave's Topical ───────────────────────────────────────────────────────────
export interface NavesTopicSummary {
  topic_slug: string;
  section: string | null;
  subject: string;
}

export interface NavesSearchResponse {
  query: string;
  topics: NavesTopicSummary[];
}

export interface NavesTopic {
  topic_slug: string;
  section: string | null;
  subject: string;
  entry: string;
}

export function searchNaves(
  q: string,
): Promise<ToolFetchResult<NavesSearchResponse>> {
  return fetchTagged<NavesSearchResponse>(`/naves?q=${encodeURIComponent(q)}`);
}

export function fetchNavesTopic(
  slug: string,
): Promise<ToolFetchResult<NavesTopic>> {
  return fetchTagged<NavesTopic>(`/naves/${encodeURIComponent(slug)}`);
}

// ── Treasury of Scripture Knowledge (TSK) ────────────────────────────────────
export interface TskPair {
  to_ref: string;
  votes: number;
}

export interface TskVerseResponse {
  book_slug: string;
  chapter: number;
  verse: number;
  from_ref: string;
  pairs: TskPair[];
}

export function fetchTskVerse(
  bookSlug: string,
  chapter: number,
  verse: number,
): Promise<ToolFetchResult<TskVerseResponse>> {
  return fetchTagged<TskVerseResponse>(
    `/tsk/${encodeURIComponent(bookSlug)}/${chapter}/${verse}`,
  );
}

// ── Maps (own-tile render) ───────────────────────────────────────────────────
export interface MapPlace {
  place_id: string;
  name: string | null;
  lon: number;
  lat: number;
  kind: string | null;
  osis_refs: string[];
}

export interface MapPlacesResponse {
  places: MapPlace[];
  count: number;
}

export function fetchMapsPlaces(
  kind?: string,
): Promise<ToolFetchResult<MapPlacesResponse>> {
  const qs = kind ? `?kind=${encodeURIComponent(kind)}` : "";
  return fetchTagged<MapPlacesResponse>(`/maps/places${qs}`);
}

// ── Nikkudot (pointed Hebrew sibling view) ───────────────────────────────────
export interface NikkudotVerseResponse {
  book_slug: string;
  chapter: number;
  verse: number;
  verse_key: string;
  pointed_text: string;
  has_tetragrammaton: boolean;
}

export function fetchNikkudotVerse(
  bookSlug: string,
  chapter: number,
  verse: number,
): Promise<ToolFetchResult<NikkudotVerseResponse>> {
  return fetchTagged<NikkudotVerseResponse>(
    `/nikkudot/${encodeURIComponent(bookSlug)}/${chapter}/${verse}`,
  );
}

// ----- S442 Year Plan study (YEAR_PLAN_STUDY_SPEC.md) ----------------------
//
// Partner endpoints (any paid tier or the trial): plan sync, plan notes, My
// Teachings. Top tier ("everything"): For Teachers assignments. The server
// re-checks the tier on every call; the client lock is only presentation.
// Block shapes live in lib/study-blocks.ts.


export interface YearPlanSyncResponse {
  state: Record<string, unknown> | null;
  updated_at_ms: number | null;
}

export function getYearPlanSync(): Promise<YearPlanSyncResponse> {
  return get<YearPlanSyncResponse>("/me/year-plan", { timeoutMs: 15000 });
}

export function putYearPlanSync(
  state: Record<string, unknown>,
  updated_at_ms: number,
): Promise<YearPlanSyncResponse> {
  return put<{ state: Record<string, unknown>; updated_at_ms: number }, YearPlanSyncResponse>(
    "/me/year-plan",
    { state, updated_at_ms },
  );
}

export interface PlanNote {
  id: string;
  plan_day: number | null;
  day_date: string | null;
  book_slug: string | null;
  book_title: string | null;
  chapter: number | null;
  verse_start: number | null;
  verse_end: number | null;
  body: string;
  created_at: string;
  updated_at: string;
}

export interface CreatePlanNoteInput {
  body: string;
  plan_day?: number | null;
  day_date?: string | null;
  book_slug?: string | null;
  book_title?: string | null;
  chapter?: number | null;
  verse_start?: number | null;
  verse_end?: number | null;
}

function localPlanNote(id: string, b: CreatePlanNoteInput, at: string): PlanNote {
  return { id, plan_day: b.plan_day ?? null, day_date: b.day_date ?? null,
    book_slug: b.book_slug ?? null, book_title: b.book_title ?? null, chapter: b.chapter ?? null,
    verse_start: b.verse_start ?? null, verse_end: b.verse_end ?? null, body: b.body,
    created_at: at, updated_at: at };
}

export function listPlanNotes(): Promise<{ notes: PlanNote[] }> {
  return outbox.cachedRead(
    "/plan-notes",
    () => get<{ notes: PlanNote[] }>("/plan-notes", { timeoutMs: 15000 }),
    (data, ops) => {
      let notes = data.notes.slice();
      for (const op of ops) {
        const at = new Date(op.queuedAt).toISOString();
        if (op.kind === "plannote.del") notes = notes.filter((n) => n.id !== op.id);
        if (op.kind === "plannote.add") notes.push(localPlanNote(op.id, op.body as CreatePlanNoteInput, at));
        if (op.kind === "plannote.patch")
          notes = notes.map((n) => (n.id === op.id ? { ...n, ...(op.body as object), updated_at: at } : n));
      }
      return { ...data, notes };
    }
  );
}

export function createPlanNote(input: CreatePlanNoteInput): Promise<PlanNote> {
  const id = outbox.tempId();
  return outbox.save<PlanNote>({
    kind: "plannote.add", id, body: input,
    send: () => post<CreatePlanNoteInput, PlanNote>("/plan-notes", input),
    local: () => localPlanNote(id, input, new Date().toISOString()),
  });
}

export async function updatePlanNote(
  id: string,
  input: { body?: string; verse_start?: number | null; verse_end?: number | null; clear_verses?: boolean },
): Promise<PlanNote> {
  const at = new Date().toISOString();
  // The screen swaps its whole row for what comes back, so the queued
  // answer is the kept row with this edit laid over it.
  const kept = (await outbox.keptRead<{ notes: PlanNote[] }>("/plan-notes"))?.notes ?? [];
  const local = (x: string): PlanNote => {
    const prev = kept.find((n) => n.id === x || n.id === id);
    const { clear_verses, ...rest } = input;
    const merged = { ...(prev ?? localPlanNote(x, { body: "" }, at)), ...rest, id: x, updated_at: at };
    if (clear_verses) { merged.verse_start = null; merged.verse_end = null; }
    return merged;
  };
  if (await outbox.foldIntoQueuedCreate(id, { merge: input as Record<string, unknown> })) {
    const queued = (await outbox.pendingOps()).find((o) => o.id === id);
    return queued ? localPlanNote(id, queued.body as CreatePlanNoteInput, at) : local(id);
  }
  const real = await outbox.resolveId(id);
  return outbox.save<PlanNote>({
    kind: "plannote.patch", id: real, body: input,
    send: () => patch<typeof input, PlanNote>(`/plan-notes/${encodeURIComponent(real)}`, input),
    local: () => local(real),
  });
}

export async function deletePlanNote(id: string): Promise<void> {
  if (await outbox.foldIntoQueuedCreate(id, "delete")) return;
  const real = await outbox.resolveId(id);
  return outbox.save<void>({
    kind: "plannote.del", id: real,
    send: () => del(`/plan-notes/${encodeURIComponent(real)}`),
    local: () => undefined,
  });
}

// ----- S577 outbox replay -------------------------------------------------

outbox.setSender(
  async (op) => {
    const enc = encodeURIComponent(op.id);
    switch (op.kind) {
      case "highlight.put": return { realId: (await post<unknown, Highlight>("/highlights", op.body)).id };
      case "highlight.del": return del(`/highlights/${enc}`);
      case "labels.put": await put<unknown, HighlightLabelsResponse>("/highlights/labels", op.body); return;
      case "bookmark.put": return { realId: (await post<unknown, Bookmark>("/bookmarks", op.body)).id };
      case "bookmark.del": return del(`/bookmarks/${enc}`);
      case "note.add": return { realId: (await post<unknown, NoteEntry>("/notes", op.body)).id };
      case "note.patch": await patch<unknown, NoteEntry>(`/notes/${op.id}`, op.body); return;
      case "note.del": return del(`/notes/${op.id}`);
      case "journal.add": return { realId: (await post<unknown, JournalEntry>("/journal", op.body)).id };
      case "journal.del": return del(`/journal/${enc}`);
      case "plannote.add": return { realId: (await post<unknown, PlanNote>("/plan-notes", op.body)).id };
      case "plannote.patch": await patch<unknown, PlanNote>(`/plan-notes/${enc}`, op.body); return;
      case "plannote.del": return del(`/plan-notes/${enc}`);
    }
  },
  // A create that may already have reached the server before the line dropped.
  async (op) => {
    const since = op.queuedAt - 5 * 60 * 1000;
    const b = op.body as { body: string; verse_id?: number | null };
    const fresh = (x: { body: string; created_at: string }) => x.body === b.body && Date.parse(x.created_at) >= since;
    if (op.kind === "note.add")
      return (await get<NotesResponse>("/notes")).notes.find((n) => fresh(n) && (n.verse_id ?? null) === (b.verse_id ?? null))?.id ?? null;
    if (op.kind === "journal.add")
      return (await get<{ entries: JournalEntry[] }>("/journal")).entries.find(fresh)?.id ?? null;
    if (op.kind === "plannote.add")
      return (await get<{ notes: PlanNote[] }>("/plan-notes")).notes.find(fresh)?.id ?? null;
    return null;
  }
);
outbox.wireOutboxTriggers();

export interface StudyDocSummary {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface MyTeachingDoc extends StudyDocSummary {
  blocks: StudyBlock[];
}

export function listMyTeachings(): Promise<{ teachings: StudyDocSummary[] }> {
  return get<{ teachings: StudyDocSummary[] }>("/my-teachings", { timeoutMs: 15000 });
}

export function getMyTeaching(id: string): Promise<MyTeachingDoc> {
  return get<MyTeachingDoc>(`/my-teachings/${encodeURIComponent(id)}`, { timeoutMs: 15000 });
}

export function createMyTeaching(input: { title: string; blocks: StudyBlock[] }): Promise<MyTeachingDoc> {
  return post<typeof input, MyTeachingDoc>("/my-teachings", input);
}

export function saveMyTeaching(
  id: string,
  input: { title: string; blocks: StudyBlock[] },
): Promise<MyTeachingDoc> {
  return put<typeof input, MyTeachingDoc>(`/my-teachings/${encodeURIComponent(id)}`, input);
}

export function deleteMyTeaching(id: string): Promise<void> {
  return del(`/my-teachings/${encodeURIComponent(id)}`);
}

export interface AssignmentSummary extends StudyDocSummary {
  due_date: string | null;
}

export interface AssignmentDoc extends AssignmentSummary {
  instructions: string;
  include_text: boolean;
  blocks: StudyBlock[];
}

export interface SaveAssignmentInput {
  title: string;
  instructions: string;
  due_date: string | null;
  include_text: boolean;
  blocks: StudyBlock[];
}

export function listAssignments(): Promise<{ assignments: AssignmentSummary[] }> {
  return get<{ assignments: AssignmentSummary[] }>("/teacher/assignments", { timeoutMs: 15000 });
}

export function getAssignment(id: string): Promise<AssignmentDoc> {
  return get<AssignmentDoc>(`/teacher/assignments/${encodeURIComponent(id)}`, { timeoutMs: 15000 });
}

export function createAssignment(input: SaveAssignmentInput): Promise<AssignmentDoc> {
  return post<SaveAssignmentInput, AssignmentDoc>("/teacher/assignments", input);
}

export function saveAssignment(id: string, input: SaveAssignmentInput): Promise<AssignmentDoc> {
  return put<SaveAssignmentInput, AssignmentDoc>(
    `/teacher/assignments/${encodeURIComponent(id)}`,
    input,
  );
}

export function deleteAssignment(id: string): Promise<void> {
  return del(`/teacher/assignments/${encodeURIComponent(id)}`);
}

// ----- S464 — partner suggestion box ------------------------------------
export type SuggestionKind = "feature" | "improvement" | "problem";
export interface SuggestionEligibility { signed_in: boolean; allowed: boolean }
export function getSuggestionEligibility(): Promise<SuggestionEligibility> {
  return get<SuggestionEligibility>("/suggestions/eligibility");
}
export function sendSuggestion(
  kind: SuggestionKind,
  body: string,
  showOnBoard = true,
): Promise<{ id: number; ok: boolean; approval: string }> {
  return post<
    { kind: SuggestionKind; body: string; show_on_board: boolean },
    { id: number; ok: boolean; approval: string }
  >("/suggestions", { kind, body, show_on_board: showOnBoard });
}

// ----- S465 — public Suggestion Board -------------------------------------
export type BoardStatus = "planned" | "built" | "considering";
export interface BoardComment {
  id: number;
  body: string;
  created_at: string;
  author: string;
  is_creator_post: boolean;
  mine: boolean;
  show_on_board: boolean | null;
  approval: "pending" | "approved" | "hidden" | null;
}
export interface BoardPost {
  id: number;
  kind: SuggestionKind;
  body: string;
  created_at: string;
  author: string;
  is_creator_post: boolean;
  mine: boolean;
  show_on_board: boolean | null;
  approval: "pending" | "approved" | "hidden" | null;
  ups: number;
  downs: number | null;
  my_vote: -1 | 0 | 1;
  creator_liked: boolean;
  creator_note: string | null;
  status: BoardStatus | null;
  feature_id: string | null;
  comments: BoardComment[];
}
export interface BoardResponse {
  signed_in: boolean;
  can_vote: boolean;
  can_post: boolean;
  is_creator: boolean;
  posts: BoardPost[];
  you?: string | null;
}
export function getBoard(): Promise<BoardResponse> {
  return get<BoardResponse>("/board/suggestions");
}
export function voteOnPost(id: number, value: -1 | 0 | 1): Promise<{ ok: boolean; ups: number; my_vote: number }> {
  return post<{ value: number }, { ok: boolean; ups: number; my_vote: number }>(`/board/suggestions/${id}/vote`, { value });
}
export function addBoardComment(id: number, body: string): Promise<{ ok: boolean; id: number; approval: string }> {
  return post<{ body: string }, { ok: boolean; id: number; approval: string }>(`/board/suggestions/${id}/comments`, { body });
}
export function setPostVisibility(id: number, show: boolean): Promise<{ ok: boolean }> {
  return patch<{ show: boolean }, { ok: boolean }>(`/board/suggestions/${id}/visibility`, { show });
}
export function reportPost(id: number, reason: string): Promise<{ ok: boolean }> {
  return post<{ reason: string }, { ok: boolean }>(`/board/suggestions/${id}/report`, { reason });
}
export interface ModerateInput {
  approval?: "approved" | "hidden" | "pending";
  status?: BoardStatus | "none";
  creator_note?: string;
  feature_id?: string;
}
export function moderatePost(id: number, input: ModerateInput): Promise<{ ok: boolean }> {
  return post<ModerateInput, { ok: boolean }>(`/board/suggestions/${id}/moderate`, input);
}

// ── S472 People & places (Study Notes) ───────────────────────────────────────
// Confirmed against the app's own text before loading (S472_VERIFY_REPORT.md).
// Server-gated at Study Notes; 403 → tier-locked card.
export interface PPEntry {
  slug: string;
  kind: "person" | "group" | "place" | "tribe";
  type: string | null;
  name: string;
  uncertain: boolean;
}
export interface PPLink {
  // S473 adds: founder (named after) / tribe / whole (Yashar'el) / also / land / nation
  rel: "parent" | "child" | "spouse" | "sibling" | "founder" | "tribe" | "whole" | "also" | "land" | "nation";
  flags: string;
  proof: string | null;
  other: PPEntry;
}
export interface PPRef {
  book_slug: string;
  chapter: number;
  verse: number;
  section?: number | null; // S473: index into PPPage.sections
}
export interface PPNearby {
  slug: string;
  name: string;
  lat: number;
  lon: number;
}
export interface PPPage {
  entry: PPEntry;
  names: string[];
  original: string | null;
  blurb: string | null;
  refs: PPRef[];
  links: PPLink[];
  line: PPEntry[];
  pin: { maps_place_id: string | null; lat: number; lon: number } | null;
  nearby: PPNearby[];
  sections?: string[]; // S473: tribe & nation pages group verses by the words the verse uses
}
export interface PPBrowse {
  people: PPEntry[];
  tribes: PPEntry[];
  nations: PPEntry[];
}

export function fetchPeopleInVerse(
  bookSlug: string,
  chapter: number,
  verse: number,
): Promise<ToolFetchResult<{ entries: PPEntry[] }>> {
  return fetchTagged(
    `/v1/people/verse/${encodeURIComponent(bookSlug)}/${chapter}/${verse}`,
  );
}

export function searchPeople(q: string): Promise<ToolFetchResult<{ entries: PPEntry[] }>> {
  return fetchTagged(`/v1/people/search?q=${encodeURIComponent(q)}`);
}

export function fetchPeopleBrowse(): Promise<ToolFetchResult<PPBrowse>> {
  return fetchTagged(`/v1/people/browse`);
}

export function fetchPeoplePage(slug: string): Promise<ToolFetchResult<PPPage>> {
  return fetchTagged(`/v1/people/${encodeURIComponent(slug)}`);
}

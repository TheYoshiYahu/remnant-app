/**
 * S577 — the reader's own marks kept on the phone with no signal.
 *
 * Highlights, highlight color meanings, bookmarks, notes, the journal and
 * reading-plan notes used to call the API straight, so with no signal a
 * save failed and a load showed nothing. This module sits under those
 * api.ts calls (the screens are unchanged):
 *
 *   READS  — every successful load is kept in IndexedDB per signed-in
 *            reader. With no signal the last copy is served. Either way,
 *            saves still waiting in the outbox are laid over it, so the
 *            reader sees his own marks at once.
 *   SAVES  — tried straight away when there is signal. With no signal (or
 *            when the request never reaches the server) the save goes into
 *            the outbox and a local copy is handed back with a temporary
 *            id ("local-…"), so the screen behaves as if it saved.
 *   REPLAY — on the browser's "online" event, on app open, and when the
 *            app comes back to the front, the outbox is sent in order.
 *            The server's real id replaces the temporary one (kept in a
 *            map, so a screen still holding the temporary id can delete
 *            or edit it later). A save the server refuses (4xx — a free
 *            color, the note cap, a row deleted on another device) is
 *            dropped and a "rop-outbox-dropped" event tells the app.
 *
 * Highlights and bookmarks are upserts by verse on the server, so two
 * devices simply end with the last save; deletes are idempotent. Notes,
 * journal entries and plan notes are plain inserts: a create that may
 * have reached the server before the connection broke is checked
 * against the server's list before it is sent again, so it is not
 * doubled.
 */

const DB_NAME = "rop-user-data";
const DB_VERSION = 1;
const READS = "reads";
const OUTBOX = "outbox";
const IDMAP = "idmap";

export type OpKind =
  | "highlight.put"
  | "highlight.del"
  | "labels.put"
  | "bookmark.put"
  | "bookmark.del"
  | "note.add"
  | "note.patch"
  | "note.del"
  | "journal.add"
  | "journal.del"
  | "plannote.add"
  | "plannote.patch"
  | "plannote.del";

export interface OutboxOp {
  seq?: number;
  user: string;
  kind: OpKind;
  /** Temp id of a create, or the target id of a patch/delete. */
  id: string;
  body?: unknown;
  /** Chapter read key (`/highlights?...` or `/bookmarks?...`) the mark was made in. */
  chapterKey?: string;
  queuedAt: number;
  /** True when the request was sent and lost — the server may already hold it. */
  maybeSent?: boolean;
  /** S578 — what a list needs to show a mark made with no signal (book,
   *  chapter, verse number, verse text). Kept on the phone, never sent. */
  display?: unknown;
}

// ----- who is signed in --------------------------------------------------

let tokenReader: () => string | null = () => null;
export function setTokenReader(fn: () => string | null): void {
  tokenReader = fn;
}

export function currentUserKey(): string | null {
  const t = tokenReader();
  if (!t) return null;
  try {
    const part = t.split(".")[1];
    const json = JSON.parse(
      atob(part.replace(/-/g, "+").replace(/_/g, "/").padEnd(Math.ceil(part.length / 4) * 4, "="))
    ) as { sub?: string; user_id?: string; email?: string };
    return json.sub ?? json.user_id ?? json.email ?? null;
  } catch {
    return null;
  }
}

// ----- IndexedDB ---------------------------------------------------------

let dbP: Promise<IDBDatabase | null> | null = null;
function db(): Promise<IDBDatabase | null> {
  if (dbP) return dbP;
  dbP = new Promise((resolve) => {
    if (typeof indexedDB === "undefined") return resolve(null);
    try {
      const req = indexedDB.open(DB_NAME, DB_VERSION);
      req.onupgradeneeded = () => {
        const d = req.result;
        if (!d.objectStoreNames.contains(READS)) d.createObjectStore(READS);
        if (!d.objectStoreNames.contains(OUTBOX))
          d.createObjectStore(OUTBOX, { keyPath: "seq", autoIncrement: true });
        if (!d.objectStoreNames.contains(IDMAP)) d.createObjectStore(IDMAP);
      };
      req.onsuccess = () => resolve(req.result);
      req.onerror = () => resolve(null);
    } catch {
      resolve(null);
    }
  });
  return dbP;
}

function tx<T>(
  store: string,
  mode: IDBTransactionMode,
  fn: (s: IDBObjectStore) => IDBRequest<T> | void
): Promise<T | undefined> {
  return db().then(
    (d) =>
      new Promise<T | undefined>((resolve) => {
        if (!d) return resolve(undefined);
        try {
          const t = d.transaction(store, mode);
          const r = fn(t.objectStore(store));
          t.oncomplete = () => resolve(r ? (r.result as T) : undefined);
          t.onerror = () => resolve(undefined);
          t.onabort = () => resolve(undefined);
        } catch {
          resolve(undefined);
        }
      })
  );
}

const readKey = (user: string, path: string) => `${user}|${path}`;

interface Kept<T> { at: number; data: T }
async function getKept<T>(user: string, path: string): Promise<Kept<T> | undefined> {
  return tx<Kept<T>>(READS, "readonly", (s) => s.get(readKey(user, path)) as IDBRequest<Kept<T>>);
}
async function getRead<T>(user: string, path: string): Promise<T | undefined> {
  return (await getKept<T>(user, path))?.data;
}
async function putRead(user: string, path: string, data: unknown): Promise<void> {
  const rec: Kept<unknown> = { at: Date.now(), data };
  await tx(READS, "readwrite", (s) => {
    s.put(rec, readKey(user, path));
  });
}

// Saves that went up with signal, kept for a while so a kept copy taken
// BEFORE them still shows them when it has to be served with no signal.
const APPLIED_KEY = "rop_outbox_applied_v1";
const APPLIED_KEEP_MS = 60 * 24 * 3600 * 1000;
function appliedOps(user: string): OutboxOp[] {
  try {
    const all = JSON.parse(localStorage.getItem(APPLIED_KEY) || "[]") as OutboxOp[];
    return all.filter((o) => o.user === user);
  } catch {
    return [];
  }
}
function recordApplied(op: OutboxOp): void {
  try {
    const cut = Date.now() - APPLIED_KEEP_MS;
    const all = (JSON.parse(localStorage.getItem(APPLIED_KEY) || "[]") as OutboxOp[])
      .filter((o) => o.queuedAt > cut);
    all.push(op);
    localStorage.setItem(APPLIED_KEY, JSON.stringify(all.slice(-500)));
  } catch {
    /* storage full or blocked — the next online load corrects it */
  }
}

export async function pendingOps(user?: string | null): Promise<OutboxOp[]> {
  const all = (await tx<OutboxOp[]>(OUTBOX, "readonly", (s) => s.getAll() as IDBRequest<OutboxOp[]>)) ?? [];
  return user ? all.filter((o) => o.user === user) : all;
}
async function addOp(op: OutboxOp): Promise<void> {
  await tx(OUTBOX, "readwrite", (s) => {
    s.add(op);
  });
  notifyChange();
}
async function putOp(op: OutboxOp): Promise<void> {
  await tx(OUTBOX, "readwrite", (s) => {
    s.put(op);
  });
}
async function removeOp(seq: number): Promise<void> {
  await tx(OUTBOX, "readwrite", (s) => {
    s.delete(seq);
  });
  notifyChange();
}
async function mapId(temp: string, real: string): Promise<void> {
  await tx(IDMAP, "readwrite", (s) => {
    s.put(real, temp);
  });
}
export async function resolveId(id: string): Promise<string> {
  if (!id.startsWith("local-")) return id;
  return (await tx<string>(IDMAP, "readonly", (s) => s.get(id) as IDBRequest<string>)) ?? id;
}

function notifyChange(): void {
  if (typeof window !== "undefined") window.dispatchEvent(new Event("rop-outbox-changed"));
}

// ----- network judgement -------------------------------------------------

export function looksOffline(): boolean {
  return typeof navigator !== "undefined" && navigator.onLine === false;
}

/** A fetch that never got an HTTP answer (no signal, DNS, dropped). API
 *  errors with a status ("API /x → 403 …") are real answers, not this. */
export function isNetworkError(e: unknown): boolean {
  if (looksOffline()) return true;
  if (e instanceof TypeError) return true;
  const m = e instanceof Error ? e.message : String(e);
  return /Failed to fetch|NetworkError|Load failed|network connection|aborted/i.test(m) && !/→ \d{3}/.test(m);
}

export function tempId(): string {
  const r =
    typeof crypto !== "undefined" && "randomUUID" in crypto
      ? crypto.randomUUID()
      : Math.random().toString(36).slice(2) + Date.now().toString(36);
  return `local-${r}`;
}

// ----- reads -------------------------------------------------------------

/**
 * Load `path` with `fetcher`; keep the answer; serve the kept copy when
 * there is no signal; lay pending saves over the result.
 */
export async function cachedRead<T>(
  path: string,
  fetcher: () => Promise<T>,
  overlay: (data: T, ops: OutboxOp[]) => T
): Promise<T> {
  const user = currentUserKey();
  if (!user) return fetcher();
  let data: T | undefined;
  let keptAt = Infinity;
  if (!looksOffline()) {
    try {
      // Send what is waiting first, so the answer already holds it.
      await flushOutbox();
      data = await fetcher();
      await putRead(user, path, data);
    } catch (e) {
      if (!isNetworkError(e)) throw e;
    }
  }
  if (data === undefined) {
    const kept = await getKept<T>(user, path);
    if (kept === undefined) throw new TypeError("offline and nothing kept for " + path);
    data = kept.data;
    keptAt = kept.at;
  }
  const ops = [
    ...appliedOps(user).filter((o) => o.queuedAt > keptAt),
    ...(await pendingOps(user)),
  ];
  return ops.length ? overlay(structuredCloneSafe(data), ops) : data;
}

function structuredCloneSafe<T>(v: T): T {
  try {
    return typeof structuredClone === "function" ? structuredClone(v) : (JSON.parse(JSON.stringify(v)) as T);
  } catch {
    return JSON.parse(JSON.stringify(v)) as T;
  }
}

/** S578 — last kept copy of a read with the reader's own saves laid over
 *  it, no network. */
export async function keptOverlaid<T>(path: string, overlay: (data: T, ops: OutboxOp[]) => T): Promise<T | undefined> {
  const user = currentUserKey();
  if (!user) return undefined;
  const kept = await getKept<T>(user, path);
  if (kept === undefined) return undefined;
  const ops = [...appliedOps(user).filter((o) => o.queuedAt > kept.at), ...(await pendingOps(user))];
  return ops.length ? overlay(structuredCloneSafe(kept.data), ops) : kept.data;
}

/** Last kept copy of a read, no network. */
export async function keptRead<T>(path: string): Promise<T | undefined> {
  const user = currentUserKey();
  return user ? getRead<T>(user, path) : undefined;
}

// ----- saves -------------------------------------------------------------

export interface SaveSpec<T> {
  kind: OpKind;
  id: string;
  body?: unknown;
  chapterKey?: string;
  display?: unknown;
  /** S578 — checked only when the save is about to be queued (no signal);
   *  throwing refuses the save on the phone and nothing is queued. */
  guard?: () => Promise<void>;
  send: () => Promise<T>;
  /** What the screen gets back when the save is only queued. */
  local: () => T;
}

export async function save<T>(spec: SaveSpec<T>): Promise<T> {
  const user = currentUserKey();
  if (!user) return spec.send();
  const queue = async (maybeSent: boolean) => {
    if (spec.guard) await spec.guard();
    return addOp({
      user,
      kind: spec.kind,
      id: spec.id,
      body: spec.body,
      chapterKey: spec.chapterKey,
      display: spec.display,
      queuedAt: Date.now(),
      maybeSent,
    }).then(() => spec.local());
  };
  if (looksOffline()) return queue(false);
  // Keep order: anything older goes first.
  await flushOutbox();
  if ((await pendingOps(user)).length) return queue(false);
  try {
    const r = await spec.send();
    const realId = (r as { id?: unknown } | undefined)?.id;
    recordApplied({ user, kind: spec.kind, id: typeof realId === "string" ? realId : spec.id,
      body: spec.body, chapterKey: spec.chapterKey, display: spec.display, queuedAt: Date.now() });
    return r;
  } catch (e) {
    if (!isNetworkError(e)) throw e;
    return queue(true);
  }
}

/** Delete/patch against an id that may still be a queued create. Returns
 *  true when the change was folded into the queued create (nothing to send). */
export async function foldIntoQueuedCreate(
  id: string,
  change: "delete" | { merge: Record<string, unknown> }
): Promise<boolean> {
  if (!id.startsWith("local-")) return false;
  const ops = await pendingOps();
  const create = ops.find((o) => o.id === id && /\.(add|put)$/.test(o.kind));
  if (!create || create.seq == null) return false;
  if (change === "delete") {
    await removeOp(create.seq);
  } else {
    create.body = { ...(create.body as object), ...change.merge };
    await putOp(create);
    notifyChange();
  }
  return true;
}

// ----- replay ------------------------------------------------------------

export type Sender = (op: OutboxOp) => Promise<{ realId?: string } | void>;
export type Deduper = (op: OutboxOp) => Promise<string | null>;

let sender: Sender | null = null;
let deduper: Deduper | null = null;
export function setSender(s: Sender, d: Deduper): void {
  sender = s;
  deduper = d;
}

let flushing: Promise<void> | null = null;

export function flushOutbox(): Promise<void> {
  if (flushing) return flushing;
  flushing = (async () => {
    try {
      if (!sender || looksOffline()) return;
      const user = currentUserKey();
      if (!user) return;
      for (const op of await pendingOps(user)) {
        if (op.seq == null) continue;
        try {
          // Ids queued against a create that has since gone up.
          op.id = await resolveId(op.id);
          if (op.kind.endsWith(".add") && op.maybeSent && deduper) {
            const already = await deduper(op);
            if (already) {
              await mapId(op.id, already);
              await removeOp(op.seq);
              continue;
            }
          }
          const r = await sender(op);
          if (r && r.realId && op.id.startsWith("local-")) await mapId(op.id, r.realId);
          recordApplied({ ...op, id: r && r.realId ? r.realId : op.id, queuedAt: Date.now() });
          await removeOp(op.seq);
        } catch (e) {
          if (isNetworkError(e)) return; // still no signal — try later, keep order
          await removeOp(op.seq);
          if (typeof window !== "undefined")
            window.dispatchEvent(
              new CustomEvent("rop-outbox-dropped", {
                detail: { kind: op.kind, message: e instanceof Error ? e.message : String(e) },
              })
            );
        }
      }
    } finally {
      flushing = null;
    }
  })();
  return flushing;
}

let wired = false;
export function wireOutboxTriggers(): void {
  if (wired || typeof window === "undefined") return;
  wired = true;
  window.addEventListener("online", () => void flushOutbox());
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible") void flushOutbox();
  });
  setTimeout(() => void flushOutbox(), 1500);
  // Some phones never fire "online" when signal comes back; keep trying
  // every 30 seconds while anything is waiting.
  setInterval(() => {
    void pendingOps(currentUserKey()).then((ops) => {
      if (ops.length) void flushOutbox();
    });
  }, 30000);
}

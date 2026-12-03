/**
 * SigninReminderModal — the ACCOUNT LANDING PAGE (S576).
 *
 * Yoshi, Dec 3 2026 (3:43–3:44 PM): on every open while signed out, a landing
 * page of its OWN comes FIRST, before the sacred-name box. It says why you need
 * an account, that every feature is free for 7 days when you create one, no
 * credit card required, and what those features are. Buttons: Create free
 * account / Sign in / Maybe later. A "Create free account" button stays on the
 * reader's top bar for a signed-out reader who closes it (see App.tsx).
 *
 * Order in one open: this page → (closed) → onDone() → App lets the sacred-name
 * box mount (if that choice was never made). Never twice in one open: the
 * per-launch session flag in lib/signin-reminder.ts.
 *
 * Shows when: signed OUT (after the native token load), not on /sign-in or
 * /auth-callback, and not yet shown this launch. Otherwise it calls onDone()
 * at once so the sacred-name box is not held back.
 */

import { useEffect, useState } from "react";
import { hasJwtCookie } from "../lib/display-prefs-sync";
import { loadStoredNativeToken } from "../lib/native-auth";
import {
  shouldShowSigninReminder,
  markSigninReminderShown,
} from "../lib/signin-reminder";

function isAuthSurface(pathname: string): boolean {
  return pathname.startsWith("/sign-in") || pathname.startsWith("/auth-callback");
}

const FEATURES: { title: string; text: string }[] = [
  { title: "Your place, on every device", text: "Pick up where you left off on your phone, tablet or the web." },
  { title: "Notes, highlights and bookmarks", text: "12 highlight colors with your own meanings, notes on any verse, bookmarks and a journal — saved to your account, never lost when you change phones." },
  { title: "Every chapter read aloud", text: "Natural-voice audio of every chapter in full." },
  { title: "The whole restored library", text: "The Apocrypha, Enoch, Jubilees, Jasher and the other books the canon left out, with the restored names." },
  { title: "Study notes and cross-references", text: "Chapter commentary and cross-reference threads that tie each passage back to its source." },
];

export default function SigninReminderModal({
  pathname,
  onDone,
}: {
  pathname: string;
  onDone: () => void;
}) {
  const [open, setOpen] = useState(false);

  useEffect(() => {
    if (isAuthSurface(pathname)) { onDone(); return; }
    let cancelled = false;
    void loadStoredNativeToken().then(() => {
      if (cancelled) return;
      if (hasJwtCookie() || !shouldShowSigninReminder()) { onDone(); return; }
      markSigninReminderShown();
      setOpen(true);
    });
    return () => { cancelled = true; };
    // Once per mount (per launch / full navigation).
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  if (!open) return null;

  const go = (url: string) => { if (typeof window !== "undefined") window.location.assign(url); };
  const later = () => { setOpen(false); onDone(); };

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="accountLandingTitle"
      className="fixed inset-0 z-[110] overflow-y-auto overflow-x-hidden bg-[var(--reader-bg)]"
    >
      <div className="mx-auto flex min-h-full w-full max-w-md flex-col px-6 pb-8 pt-[max(2rem,env(safe-area-inset-top))]">
        <p className="text-center font-sans text-xs uppercase tracking-widest text-[var(--reader-muted)]">
          Remnant of Promise · Study Bible
        </p>
        <h1
          id="accountLandingTitle"
          className="mt-4 text-center text-2xl font-semibold tracking-tight text-[var(--reader-text)]"
        >
          Make a free account and keep everything
        </h1>
        <p className="mt-3 text-base leading-relaxed text-[var(--reader-text)]">
          Without an account, your place, notes, highlights and bookmarks live only on
          this device, and they are gone if you reinstall or change phones. With a free
          account they are saved and waiting for you on every device you read on.
        </p>

        <p className="mt-5 rounded-md border border-[var(--reader-accent)] px-3 py-3 text-center font-sans text-base font-semibold text-[var(--reader-text)]">
          Every feature is free for 7 days when you create your account.
          <span className="mt-1 block text-sm font-normal text-[var(--reader-muted)]">
            No credit card required.
          </span>
        </p>

        <ul className="mt-5 space-y-3">
          {FEATURES.map((f) => (
            <li key={f.title} className="flex gap-3">
              <span aria-hidden="true" className="mt-0.5 text-[var(--reader-accent)]">✦</span>
              <span className="text-sm leading-relaxed text-[var(--reader-text)]">
                <span className="font-semibold">{f.title}.</span>{" "}
                <span className="text-[var(--reader-muted)]">{f.text}</span>
              </span>
            </li>
          ))}
        </ul>
        <p className="mt-4 text-center text-sm text-[var(--reader-muted)]">
          Reading the Bible stays free either way.
        </p>

        <div className="mt-6 flex flex-col gap-3">
          <button
            type="button"
            onClick={() => go("/sign-in?intent=create")}
            className="inline-flex items-center justify-center rounded border border-[var(--reader-text)] bg-[var(--reader-text)] px-4 py-3 text-base font-semibold text-[var(--reader-bg)] hover:opacity-90"
          >
            Create free account
          </button>
          <button
            type="button"
            onClick={() => go("/sign-in")}
            className="inline-flex flex-col items-center justify-center rounded border border-[var(--reader-text)] bg-transparent px-4 py-2.5 text-base font-medium text-[var(--reader-text)] hover:opacity-90"
          >
            Sign in
            <span className="text-xs font-normal text-[var(--reader-muted)]">I already have an account</span>
          </button>
          <button
            type="button"
            onClick={later}
            className="mt-1 inline-flex items-center justify-center px-4 py-2 text-sm text-[var(--reader-muted)] hover:underline"
          >
            Maybe later
          </button>
        </div>
      </div>
    </div>
  );
}

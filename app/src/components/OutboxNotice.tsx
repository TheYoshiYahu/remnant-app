/**
 * S577 — tells the reader when a save made with no signal was refused by
 * the server on replay (a free color, the note cap, a note deleted on
 * another device). Saves that went up fine say nothing.
 */
import { useEffect, useState } from "react";

const WHAT: Record<string, string> = {
  highlight: "highlight",
  labels: "color meanings",
  bookmark: "bookmark",
  note: "note",
  journal: "journal entry",
  plannote: "plan note",
};

export default function OutboxNotice() {
  const [msg, setMsg] = useState<string | null>(null);
  useEffect(() => {
    const on = (e: Event) => {
      const d = (e as CustomEvent<{ kind: string; message: string }>).detail;
      const what = WHAT[d.kind.split(".")[0]] ?? "change";
      const why = d.message.replace(/^API \S+ → \d{3}\s*/, "");
      setMsg(`A ${what} you saved with no signal could not be kept${why ? `: ${why}` : "."}`);
    };
    window.addEventListener("rop-outbox-dropped", on);
    return () => window.removeEventListener("rop-outbox-dropped", on);
  }, []);
  if (!msg) return null;
  return (
    <div
      role="status"
      className="fixed inset-x-3 bottom-20 z-50 rounded-lg bg-neutral-900/95 px-4 py-3 text-sm text-white shadow-lg"
    >
      <div className="flex items-start gap-3">
        <span className="flex-1">{msg}</span>
        <button type="button" className="font-semibold underline" onClick={() => setMsg(null)}>
          OK
        </button>
      </div>
    </div>
  );
}

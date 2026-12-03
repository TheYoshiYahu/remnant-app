// S572 — pack the free 66 books inside the app.
//
// Run on the Mac:   cd ~/Desktop/App/app && npm run pack:canon
//
// Reads the LIVE text from the server (exactly what the app shows today, with
// the server's own book / chapter / verse numbers) and writes it to
// app/public/offline/, which ships inside the store apps and the web app:
//
//   public/offline/books.json          the whole book list, as a signed-out
//                                      reader gets it (paid books marked locked)
//   public/offline/canon/<book>.json   { chapters: <chapter list answer>,
//                                        detail: { "<n>": <chapter answer> } }
//   public/offline/manifest.json       when it was packed, and the counts
//
// The app reads these only when it has no stored copy of a chapter (see
// lib/contentCache.ts), so the Bible opens with no signal, no account and no
// download from the first launch. Online, the live answer still replaces it.
//
// The Mac's own source-texts/parsed/canon*.json are NOT used: on Dec 3 2026
// they differed from the live text in 44 of the 66 books (fixes applied on the
// server by migration that the files do not carry).
//
// Run it again before every store build so the packed copy is current.
import fs from "node:fs";
import path from "node:path";

const B = process.env.ROP_API ?? "https://api.bible.remnantofpromise.org/v1";
const out = path.join(path.dirname(new URL(import.meta.url).pathname), "..", "public", "offline");
fs.mkdirSync(path.join(out, "canon"), { recursive: true });

async function get(p) {
  for (let t = 0; ; t++) {
    try {
      const r = await fetch(B + p, { headers: { Accept: "application/json" } });
      if (r.ok) return await r.json();
      throw new Error(`${r.status} ${p}`);
    } catch (e) {
      if (t >= 4) throw e;
      await new Promise((r) => setTimeout(r, 1000 * (t + 1)));
    }
  }
}

const all = await get("/books?include_locked=true");
const canon = all.filter((b) => b.edition_slug === "canon" && b.tier_required === "free");
if (canon.length !== 66) throw new Error(`expected 66 free canon books, the server lists ${canon.length}`);

let chaptersTotal = 0;
let versesTotal = 0;
let bytesTotal = 0;
for (const b of canon) {
  const chapters = await get(`/books/${b.slug}/chapters`);
  const detail = {};
  const list = [...chapters.chapters];
  const worker = async () => {
    while (list.length) {
      const c = list.shift();
      const d = await get(`/books/${b.slug}/chapters/${c.chapter_number}`);
      if (d.teaser) throw new Error(`${b.slug} ${c.chapter_number} came back as a teaser`);
      if (d.verses.length !== c.verse_count) {
        throw new Error(`${b.slug} ${c.chapter_number}: ${d.verses.length} verses, the list says ${c.verse_count}`);
      }
      detail[c.chapter_number] = d;
      versesTotal += d.verses.length;
    }
  };
  await Promise.all([worker(), worker(), worker(), worker()]);
  if (Object.keys(detail).length !== chapters.chapters.length) throw new Error(`${b.slug}: chapters missing`);
  chaptersTotal += chapters.chapters.length;
  const json = JSON.stringify({ chapters, detail });
  bytesTotal += Buffer.byteLength(json);
  fs.writeFileSync(path.join(out, "canon", `${b.slug}.json`), json);
  process.stdout.write(`${b.title} `);
}
fs.writeFileSync(path.join(out, "books.json"), JSON.stringify(all));
fs.writeFileSync(
  path.join(out, "manifest.json"),
  JSON.stringify({ packedAt: new Date().toISOString(), books: canon.length, chapters: chaptersTotal, verses: versesTotal, bytes: bytesTotal }, null, 1),
);
console.log(`\nPacked ${canon.length} books, ${chaptersTotal} chapters, ${versesTotal} verses, ${(bytesTotal / 1048576).toFixed(1)} MB into ${out}`);

// S572 — keep old Android install files out of the store apps.
//
// app/public/download/ holds two old .apk files (228 MB) on this Mac. Vite
// copies all of public/ into dist/, and `cap sync` copies dist/ into the
// iPhone and Android apps, so without this step every store build would carry
// 228 MB of old installers inside it. This removes any .apk / .aab from dist/
// after the build and before the sync. public/ itself is not touched.
import { readdirSync, rmSync, statSync } from "node:fs";
import { join } from "node:path";

const dist = new URL("../dist/", import.meta.url).pathname;
let removed = 0;
let bytes = 0;
function walk(dir) {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    const st = statSync(p);
    if (st.isDirectory()) walk(p);
    else if (/\.(apk|aab)$/i.test(name)) {
      bytes += st.size;
      rmSync(p);
      removed += 1;
    }
  }
}
walk(dist);
console.log(`strip-native: removed ${removed} installer file(s), ${(bytes / 1048576).toFixed(0)} MB, from dist/`);

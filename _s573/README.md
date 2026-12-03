# _s573 (Dec 3 2026): the Mac's Bible files brought to the server's text

- `cmp.py`      runs the S149 modernizer on `source-texts/parsed/canon.json` IN MEMORY and compares, verse by verse, with `canon.modernized.json`. Writes nothing in the repo.
- `carry.py`    how the server's wording was carried into canon.json (names only; never a verb ending, never the noun "art"). Output goes to /tmp; already applied. The file before: `canon.json.pre-s573`.
- `behind.py`   lists the verses where the SERVER is behind the modernizer (`server_behind.json`) and writes `data-schema/migrations/session573_last_sweep.sql` (NOT run).
- `texts.py`    compares `canon.modernized.json`, `audio-text/canon_live.json` and `tts/chapters_all.json` with the packed server text (`app/public/offline/canon`).
- `pull_server_text.py`  HIS to run on the Mac: reads every book from the live database (read only), saves it in `_s573/server_text/` (out of git, out of the app) and compares the restored books with `source-texts/parsed/*.json`.
- `nt_lord_70_to_judge.json`  the 70 New Testament verses where the Mac read "Yahuah (Lord)" and the server reads "the Lord" / "Lord"; carried as the server reads; to be judged against his written rule.

DO NOT run `restoration-pipeline/_session149_modernize_canon.py` by itself: it overwrites `canon.modernized.json` (it did, once, in S573 by mistake; the file was put back from git and checked 0 differ against the server).

# S573 — finish the Mac's Bible files, then the reader's own marks kept on the phone (written Dec 3 2026 at the close of S572)

Load the voice skill and the plain-talk skill, mount the Desktop, read the three S572 entries at the end of `App/S451_APP_FEATURE_ROADMAP.md` and the S572 lines at the end of `App/S446_SESSION_HANDOFF.md`. Ask nothing his files answer. Start without asking.

STANDING (his words, Dec 3): no store listing is touched until everything is lined out; prices are not settled and are not raised; voices are Olivia and Sky only. The offline re-lock is 30 days (`OFFLINE_GRACE_DAYS`) unless he has said otherwise since.

JOB 1 — THE MAC'S BIBLE FILES (his word: "well we need to fix the mac?"). The server is the true text. `app/public/offline/canon/*.json` is the server's text as of Dec 3 (run `npm run pack:canon` on his Mac first if the server text has changed since: his paste). `canon.modernized.json` already equals it (S572). Now:
- `source-texts/parsed/canon.json` (the old "thee / thou" wording): carry every kind of fix listed in the roadmap's S572 close into it, in its own wording, so that `restoration-pipeline/_session149_modernize_canon.py` run on it gives exactly today's `canon.modernized.json`. Prove it by running that script into a scratch file and comparing verse by verse; show the numbers. If the script itself must learn a rule (the New Testament "Lord" rule), put the rule in the script and its tests.
- Compare `tts/chapters_all.json` and `audio-text/canon_live.json` with the server text the same way; say what differs and whether any recorded chapter now reads words the app no longer shows.
- Do the same check for the restored books (Enoch, Jubilees, Jasher, Apocrypha and the rest): server text against `source-texts/parsed/*.json`. That needs their text pulled once (extend `pack-canon.mjs` to write them OUTSIDE the app folder: they are paid books and must not ship in the app).
- Push block for him at the end (the S572 change to canon.modernized.json is not pushed yet).

JOB 1B — THE ACCOUNT DOOR IN PLAIN SIGHT (his word Dec 3: no prompt to create a free account on a new man's phone, "that is a major problem"). The first-open ask is built (S572). Still to do: a "Create free account" button on the reader's top bar for a signed-out reader (today Sign in is inside More). Look at it on a phone-sized screen, light and dark, before showing him. The native account-row branches in App.tsx (reader-app rule: no purchase button in the store apps) stay as they are.

JOB 2 — MISSING ITEM 2: highlights, notes, bookmarks and the journal kept on the phone and sent up when signal returns. Read every save and load first (`HighlightPicker.tsx`, `NotesPanel.tsx`, `BookmarkSheet.tsx`, `MyStudy.tsx`, `routes/Journal.tsx`, the loaders in `App.tsx`, `lib/reading-position.ts` for the pattern already used). Design in one paragraph in chat, then build: a device copy that shows with no signal; a queue of unsent changes that survives closing the app; send on reconnect; the server wins on a clash except that an unsent change is never dropped silently. Try it with `_s572/run2.py` extended (stand-in server), and say plainly it has not been on a phone.

THEN, IN ORDER (roadmap S572 list): voice download book by book (Olivia, Sky); Strong's and search with no signal; the download made faster and timed on his phone; the release items. HIS for any store build: `npm run pack:canon`, `git push`, `npm run cap:sync`, Xcode and Android Studio, the airplane-mode test on his phone.

STILL HIS, ALREADY TOLD (do not ask again): the KDP uploads; the devotionals onto remnantofpromise.org/books; emptying Desktop/_to_delete; the Stripe run. NOT WITHOUT HIM PRESENT: Did God Really Say. EARMARKED, NOT TO BE RAISED: the mission video, merch, the launch offer.

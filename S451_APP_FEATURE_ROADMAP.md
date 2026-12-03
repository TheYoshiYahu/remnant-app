# S451 — App feature roadmap (Yoshi: "do it all", 2026-10-16)

Decided in conversation 2026-10-16. Build in this order, one or two per
session, deploy each as it lands (publish-then-edit). Tick as shipped.

## Shipped in S451
- [x] Free / signed-out taste: natural voices in every picker (Michael default), verses 1–5 of any chapter, then the invite. Partners/trial unchanged.
- [x] Dark-mode read-along highlight was invisible (8% blue on black) — fixed.
- [x] Sleep timer (Off / 15 / 30 / 60 min / End of chapter) under the ⚙ button; badge in the player bar.
- [x] Lock-screen / notification controls via Media Session (play, pause, skip verse; chapter as title).

## Open from S452 (2026-10-16 evening)
- [x] Push the site build — 64ddcee is on origin (S453 checked). BUT the /library/ pages come back as the app shell (no verses) on the live site: the Render rewrite problem S452 predicted. Parked with the Google work by Yoshi's word (2026-10-17); fix = the fallback in S452_SESSION_HANDOFF.md.
- [x] **Stripe checkout email prefilled + locked** to the signed-in account (S453: api/subscriptions.py — token email, else users.email). Sign-in form (native shell) now says to use the registered email, and the failed-sign-in message repeats it.

## Content audit (S453 order: Jasher ✓ → Jubilees ✓ staged → Apocrypha → canon KJV → other extras; then cross-refs; voices last)
- [x] Jubilees audited by content (S453): faithful text, 243 merged rows split → 1,307; deploy script staged (S446_SESSION_HANDOFF.md).
- [x] Apocrypha KJV edition audited by content (S454): faithful; Esther 10 split + 3 small fixes staged (deploy script in S446_SESSION_HANDOFF.md).
- [x] apocrypha-charles-vol1 retired (S455): 3 Maccabees verified 228/228 vs Brenton 1851 and moved into pseudepigrapha (ids kept, all cards survive); deploy script _session455_deploy.sh waits on Yoshi (S446_SESSION_HANDOFF.md, S455).
- [x] canon (KJV) — audited S455 (source-texts/kjv-canon-audit/): faithful, 31,102/31,102. Fix BUILT S456 (Psalm titles → chapter_title, Ps 119 acrostic, 14 subscriptions → JSON footnote, Rom 15:30; Amos 3:7 / 1 John 3:4–8 / Ps 81:3 kept as Yoshi's renderings, registered); canon.json fixed in place, re-diffed 0 differ; `_session456_deploy.sh` waits on Yoshi (S446_SESSION_HANDOFF.md S456). Audio for 15 chapters queued (voices lane).
- [ ] Next audits (scorecard row 5): pseudepigrapha (Charles vol 2), adam-eve-conflict, apocalypse-of-abraham, ascension-isaiah, sonnini-acts-29 — after cross-references, by Yoshi's order.

## Pinned — growth (free)
- [x] **The library on Google** (S452): every chapter of every book is a real page at /library/<book>/<n>/ — canon in full, extras as the FIRST PARAGRAPH only (Yoshi 2026-10-16: never the full extras text, on the web or in the app), then the taste → trial. Sitemap + titles like "Enoch 7 — Restored Names Edition". Sitemap still to be submitted in Search Console (steps in S452_SESSION_HANDOFF.md).
- [ ] YouTube read-along videos per book from the existing Michael recordings (text on screen, app links in description).
- [ ] Store listing keywords: Enoch, Jasher, Jubilees, Apocrypha, audio (title/subtitle, not just "Study Bible").
- [ ] Share cards land on a readable web page (verse + chapter + taste), not a dead image.
- [ ] QR code to the app on the About-the-Ministry page in every book.

## Next — audio
- [ ] Hear the names: tap a restored name → pronunciation audio (names_ipa.py + Kokoro; rules in memory topics/name-pronunciation).
- [x] Background play + lock-screen controls in the shells (S453): @capgo/capacitor-media-session (free, MPL-2.0) — Android foreground media service + notification controls, iOS Now Playing; FOREGROUND_SERVICE(_MEDIA_PLAYBACK) permissions added; versions bumped to 1.1.4 (Android versionCode 14, iOS build 15). Needs the store builds uploaded and a phone check (screen off → audio keeps going; controls on lock screen).

## Next — library (what nobody else has)
- [ ] Witness view: canon chapter beside its extras witness (Genesis 6 ↔ Enoch 6 ↔ Jubilees 5; Exodus ↔ Jasher; Jude ↔ Enoch 1). Pairs come from the existing cross-reference threads. Screenshot for the store.
- [ ] Guided threads: ordered reading trails through the whole library (the gathering of the twelve tribes; the Watchers; the order of the end), verses quoted in full, one tap to the next.
- [ ] Red letter for the Formed One: words of Yahusha in the Gospels, and the Tanakh appearances where the One who appeared speaks.
- [ ] **Ask in Yoshi's voice (paid members)** — decided Oct 19 (S459): build the answer bank first with the big model under the voice skill (the few hundred questions people actually ask — Sabbath, Paul and the law, who the Gentiles are, the olive tree, the rapture, the names, Enoch, the cut books, the Trinity, feasts, baptism, hell), Yoshi reviews and redlines each answer like a chapter; serve from the bank with a cheap model that only matches the question and stitches approved answers with the restored verses quoted in full (Come-and-See) — it never reasons about Torah on its own. Unanswered questions get "nothing here yet" and go on Yoshi's list. Cost control: a per-member monthly spend allowance (~$2, shown as a meter, never a dollar figure) rather than a question cap, plus a daily backend ceiling and a rate limit. Sits after cross-references → features in the app order.

## Next — retention
- [ ] Daily verse push notification + home-screen widget.
- [ ] Reading streaks / chapters completed on Today.
- [ ] Sabbath and feast sundown reminders from the existing Calendar (by location).

## Next — conversion
- [ ] First-open tour (3 screens: restored names, the cut books, the voices) ending at the taste.
- [ ] Ratings prompt after the third chapter of listening.

## S470 — The big vision: on par with Logos (IDEA STILL BEING BUILT — nothing here is settled)
Yoshi, 2026-10-25: make this a multi-million-dollar app on par with Logos, with everything already
stored up and approved, not made on prompt by AI. Conversation not finished — continue in a fresh
session before any spec or build.

Working map (general → specific), from the S470 conversation:
1. Original-language layer — Hebrew + Greek under every verse, Strong's, word studies. Open data only
   (STEPBible CC BY, OpenScriptures morphology CC BY, Strong's public domain). Check what the app's
   lexicon already has first.
2. Reference shelves — public-domain works only (Matthew Henry, Gill, Clarke, Barnes, Easton's, Smith's),
   labeled as what they are. Where they carry church teaching, the Caution layer answers them.
3. Yoshi's stored teaching library — sermons, study guides, a companion per book, drafted from his own
   corpus + restored library under the voice skill, approved by Yoshi in batches; readers only ever get
   approved content (same model as "Ask in Yoshi's voice"). Can feed the workbook series.
4. Caution layer ties shelves to corrections (Phase 3 of S463 roadmap).
5. Search across all of it.

Guard raised in S470: copyrighted sermons/study guides online are NOT source material, not even "to
learn from" — legal risk, and against Yoshi's rule that his teaching comes from his library + corpus.
The edge over Logos is not shelf size: it is the restored names, the full extra-book library, the
witness pairs, and one Torah-keeping voice through all of it.

Added in S470 (idea only, not settled) — "Torah in the order it happened":
- A chronological Torah, Genesis through Deuteronomy, as both a reading option in the app and a
  KDP book. Built a book at a time (Genesis, then Exodus...).
- Facing pages like a Stone edition: restored English in event order on one page, the Hebrew
  for the same verses on the other, consonants only (no nikkud).
- Carries the cross-references and end cards.
- Possibly bound right-to-left on KDP, with a left-to-right option as well. Whether KDP takes a
  right-to-left Hebrew paperback still needs checking.
- What's already on disk: the pointed Hebrew (STEPBible TAHOT, CC BY, verse-aligned), so a
  no-nikkud text can be made by stripping the pointing. Also the S211 Arranged Reading spec plus
  _s211_build_chronological_order.py, whose ordering is still waiting on Yoshi's redline.
- Hard part: the order itself is a judgment call (Numbers/Leviticus/Deuteronomy interleave,
  Genesis genealogies). Jubilees and Jasher can help with the dating. The Hebrew is the easy part.

Added in S470 — Yoshi 2026-10-25: "all of it" (the list of what the big paid apps have that we don't).
Taken into the vision; order, scope and price still open:
- End cards stay short; each one opens a full-length teaching behind it. Teachings ship in approved
  batches (the most-asked chapters first) and are the same body of work as the companion per book (item 3).
- People and places pages: who each one was, their family line, every verse they appear in, and a map
  pin. Includes family-line trees from Adam through the twelve tribes. CORRECTED S471 (Yoshi): NO "Watcher line"
  in the trees — the tares are sown in with the wheat and exist today even within the seed of promise, so marking a
  line as Watcher-descended would be a guess and would cross a line. Do the Adam line; other related lines (Cain,
  Ishmael, Esau, Lot, etc.) may be drawn as scripture gives them, but never label any line "Watcher."
- Passage guide: one screen per verse with the Hebrew/Greek, cross-references, witness texts, teaching,
  people, places and timeline.
- Timeline (ties to the chronological Torah and Arranged Reading).
- Advanced search: Hebrew/Greek root word, word form, phrase, across the extra books too.
- Dictionaries: Easton's, Smith's, ISBE 1915 (public domain), labeled, answered by the Caution layer.
- Notes you can organize and export (a small sermon/study builder for group leaders).
- Group study: shared reading plans and notes for a fellowship.
- Offline download.

Which first (Yoshi 2026-10-25, "sure"): people and places pages with the family-line trees first,
then the passage guide. The rest of the S470 order is still open.

Open questions for the next session (one at a time): free vs paid lines; how many approved pieces before launch of each part.

S471 (2026-10-25 night) — correction: the app ALREADY has its tiers (Free reader / Study Notes $1.99 / Library $4.99 /
Companion $7.49, app/src/routes/Pricing.tsx). The "free vs paid" question is therefore only: which existing tier each
S470 piece lands in (people & places, passage guide, stored teachings, advanced search, chronological Torah), and
whether anything free today moves. Do NOT propose new tiers. Voices stay paid (5-verse free taste) — already decided.
S471 audio: Psalm 23:1 is spoken "Yahuah is my shepherd; I shall not want" (Yoshi) — set in tts/names_ipa.py
SPEECH_FIXES; Ra'ah IPA locked rɑˈʔɑ for all voices. Psalm 23 deleted from af_sky, am_michael, bm_george, am_onyx,
af_heart so the next record_bible.sh run for each voice redoes it, then upload. Sky preview.mp3 remade with the fix.
Other compound-name verses (Gen 22:14, Ex 17:15, Judg 6:24, Jer 23:6, Ezek 48:35) are true names — audio is fine
as is. Ex 15:26 "for I am Yahuah Rapha" loses "that healeth thee" — not yet asked.

SETTLED (Yoshi 2026-10-25): natural voices unlock at the FIRST paid tier (Study Notes). Because the extra-canonical
books are Library (2nd tier), their audio unlocks with them — Study Notes hears the canon, Library hears the canon
plus the extras. Matches the code today (App.tsx hwEntitled = any paid tier or trial), so no change needed.
SETTLED (Yoshi 2026-10-25): people & places pages + family-line trees → Study Notes.
SETTLED (Yoshi 2026-10-25, "sure"): tier principle — everyone should end up on Companion, but the lower tiers must
be genuinely reasonable, not a sham. Passage guide = ONE screen per verse, rows unlocking by tier, visible to all:
  Study Notes: Hebrew/Greek, cross-references, people, places, timeline.
  Library:     + witness texts from the extra books, in the same screen.
  Companion:   + the full stored teaching behind the verse.
A Study Notes reader sees the two locked rows on every verse — the guide sells the upgrade itself.
Stored teaching library and advanced (Hebrew/Greek root) search → Companion.
SETTLED (Yoshi 2026-10-25): chronological Torah reading option → Study Notes (canon text, Hebrew facing);
the Jubilees/Jasher dating notes in it show for Library.
Tier placement is now closed for every S470 piece. Still open: how many approved pieces before each part launches.
LAUNCH GATE — people & places (Yoshi 2026-10-25): these are checkable facts, not approval batches. Verse
occurrences, genealogies and place pins are verified against the app's own library text (pins also against an open
CC BY geocoding set); extra-book people (Enoch, Jasher, Jubilees names) are checked against the text only. Launch a
book once it is verified. Only the short "who this was" blurbs carry the voice and come to Yoshi, in batches.
Still open: launch gate for the passage guide and the stored teachings.


S471 (2026-10-25, cut short — switching model): Sky preview.mp3 made. Ra'ah locked as rɑˈʔɑ (rah-AH) for all
voices. REDO batch: Psalm 23 in af_sky, am_michael, bm_george, am_onyx, af_heart (old Ra'ah); same batch to fix
compound-name verses that drop their meaning in audio (Ps 23:1 says "Yahuah Ra'ah; I shall not want" — no
"is my shepherd"; check Gen 22:14, Ex 15:26, Ex 17:15, Jer 23:6, Ezek 48:35). Open: say name then meaning?
Free vs paid: Yoshi believes three tiers already exist — LOOK IT UP in the code/docs before proposing anything.

S472 (2026-10-25) — STORE BILLING, SETTLED (Yoshi): build it together with the offline store release
(enrollment, bank/tax setup in App Store Connect + Play Console happen then).
- Two doors on the purchase screen: Apple/Google in-app purchase AND the website (Stripe). Existing tiers only.
- Account required before upgrading (plain email sign-up; no "Sign in with Apple", so emails stay real).
  Store purchase carries the account ID (Apple appAccountToken / Google obfuscatedAccountId); server sets the
  tier from store notifications so it follows the person to the web (RevenueCat or direct — decide at build).
- Store prices (monthly; assumes 15% cut — enroll in Apple Small Business Program first):
  Study Notes $1.99 (unchanged), Library $5.49 (+50¢), Companion $8.49 (+$1). Web prices unchanged.
- Coupons stay Stripe/web. US users (store-region check): coupon line with a working link to the website.
  Outside the US: no coupon line in the app (anti-steering, wording doesn't matter); coupons go out by email /
  social / books with the web link. Store offer codes (Apple) / promo codes (Google) possible later.
- Google: enroll in the US external-links program in Play Console for the US link. Check current fees then
  (sources disagreed: 0% vs 10% service fee on link-outs).
- Keep the neutral "manage your account" line in account settings.
- Why: one-tap store checkout converts better; store sales count toward Top Grossing charts.
- Cleanup noted: stray app/src/lib/"native-shell 2.ts" duplicate → _to_delete when in the code.

S472 (2026-10-25/26) — PEOPLE & PLACES BUILT (Study Notes), waiting on Yoshi's deploy run + push.
- Data: STEPBible TIPNR (CC BY 4.0) for who-is-who, family links, Hebrew/Greek forms; OpenBible pins.
  TIPNR's own descriptions (AI-written, church framing) are NOT used anywhere. blurb column empty until
  Yoshi approves "who this was" notes in batches.
- Verified against the live app text (audio-text/canon_live.json, pulled Oct 13): 3,955 people/places ship;
  24,572 of 29,965 verse occurrences confirmed; 8,427 family links; 474 map pins (TIPNR and OpenBible agree
  within 30 km). Full held list: people-places/S472_VERIFY_REPORT.md. Rebuild: python3 _s472_people_places_build.py
- Framework holds built in: Joseph is never drawn as father of Yahusha (Luke 3:23 "as was supposed");
  Arimathaea not merged into Mizpah; tribe/nation usages ("Levite", "Jews", the people Israel, "children of
  Israel") kept OFF the pages of Jacob and his sons — their pages show only where the man himself is in view
  (4,429 such verses held). Family links across verses only count inside genealogy chapters.
- Restored display names: Yahusha (Jesus), Yashar'el (Israel), Yahudah (Judah), Melek Tsadiq, Messiah (Christ).
- App: verse menu → "People & places" (Study Notes+; locked stub below). Sheet: who/where the verse names,
  search, person page (names, Hebrew/Greek, family chips, father line back to Adam where the text confirms,
  every verse tap-to-go), place page with a small map of nearby confirmed places. New Features entry added.
- Deploy: bash _session472_people_places_deploy.sh (loads DB, reads back, commits; stages only the S472 lines
  of App.tsx so the S470 offline work stays uncommitted) → then Yoshi runs git push.
NEXT for this feature: (1) tribe & nation pages (the twelve tribes, Yashar'el as a people, Yahudah/Yahudim,
  the nations) — the held 4,429 verses land there; (2) extra-book people (Enoch, Jubilees, Jasher) checked
  against the text only; (3) blurb batches for Yoshi, most-named people first; (4) the 130 Psalm-title
  references (the app has no Psalm titles) and 834 name-not-found verses — mostly spelling forms, review list.
Then the passage guide (one screen per verse, rows by tier).

S473 (2026-10-26) — TRIBE & NATION PAGES BUILT (Study Notes), waiting on Yoshi's deploy run + push.
- S472 confirmed pushed at session open (local main = origin/main at dd258f7).
- Builder: python3 _s473_tribes_nations_build.py (runs the S472 builder in-process, then adds the pages;
  this is now THE rebuild for people & places — it writes people_places.json and session473_people_places.sql,
  a full rebuild that supersedes the S472 migration). Report: people-places/S473_TRIBES_NATIONS_REPORT.md.
- 36 pages: Yashar'el (Israel) as a people; 14 tribes (Reuben, Simeon, Levi, Yahudah, Dan, Naphtali, Gad,
  Asher, Issachar, Zebulun, Joseph, Ephraim, Manasseh, Benjamin); 21 named nations (Egyptians, Canaanites,
  Hittites, Moabites, Ammonites, Edomites, Philistines, Midianites, Amalekites, Ishmaelites, Syrians,
  Assyrians, Chaldeans, Babylonians, Persians, Medes, Greeks, Romans, Samaritans, Ethiopians, Arabians).
  The S472 people-groups (Amorites, Jebusites, Hivites...) join the browse list.
- 4,414 of the 4,427 S472-held verses now have a page (13 left: Bethlehem-judah, Ephrathite, Ashurites,
  two Psalm titles — listed in the report). Every verse checked: it must carry the tribe's or nation's name.
- Sections on each page are the words the verse uses (children of / house of / tribe of / Levites /
  Yahudim (Jews) / kings of / land and cities of / Jacob as the people's name / Jeshurun). Nothing interpreted.
- Fixes to S472 found on the way: Javan's page carried Paul's "Greeks" and "Gentiles" (TIPNR folds them into
  the man) — cleared; Greeks go to the Greeks page. Jacob's page got back 36 verses where the man is named
  ("Abraham, Isaac, and Jacob"; 1 Sam 12:8; Josh 24:4,32; Ps 105:23; Mal 1:2, Rom 9:13 on both).
  The sons' pages got back "the son of Levi", "the bones of Joseph", family-list verses (69, kept on the
  tribe page too). 45 verses spelled with æ (Judæa, Cæsarea, Tiberius Cæsar...) S472 had missed — now on.
  Judea's page was showing as "Galilee" — fixed, and 6 Galilee-only verses taken off it. 794 verses that name
  a people but not its land ("the Egyptians", "the Philistines") moved from the place page to the people page.
- App: People & places sheet gets "Browse the tribes and peoples"; tribe/nation pages show verses in
  collapsible sections; a man's page shows "The people called by his name", nations show "Their land".
  New Features entry "tribes-nations". Typecheck clean.
- HELD for Yoshi (not on any page): "Gentiles" / "heathen" / "nations" verses — 6 Gentile verses came off
  Javan's page and sit nowhere. Open question: does "Gentiles" get a page at all, and if so where.
- Noticed, not fixed: S472 entry eznites-2sa-23-8 shows as "spear" (TIPNR quirk) — fix in a later pass.
- Deploy: bash _session473_tribes_nations_deploy.sh → then Yoshi runs git push.
NEXT for this feature: extra-book people (Enoch, Jubilees, Jasher), then blurb batches, then the passage guide.
S473 — VOICES: splice instead of full re-record (Yoshi's idea, 2026-10-26). Michael (am_michael) and Olivia
(af_heart) were recorded before the names were settled by ear. Instead of re-recording every chapter,
tts/splice_names.py re-speaks only the verses that carry a name (and the chapter heading if it does) and
swaps them into the existing chapter mp3 using the verse marks in its .json; marks after are shifted.
~15,800 of 48,267 verses (a third of the audio); 2,064 of 2,269 chapter files change.
Tested in the cloud on Psalm 1 and 117 against a fresh full recording: marks agree within 0.01 s, every verse
matches (0.97–1.00), untouched verses are the original recording. Originals kept in audio/_redo/<voice>/s473-splice.
Run: bash ~/Desktop/App/tts/record_splice.sh am_michael af_heart  (resumable) → node _s444_upload_audio.mjs
(upload re-sends any file whose size changed). Listen test first: splice_names.py <voice> --test psalms/1 →
audio/_splice_test/<voice>/ (before/after). Chapters whose timing file doesn't match the text are skipped and
listed in audio/<voice>/.splice-skipped-s473.txt.
S473 — MICHAEL REMOVED (Yoshi 2026-10-26: "I hate Michael's voice"). Gone from the picker (recordedAudio.ts);
Olivia (af_heart) is now the default and first in the list; record scripts no longer default to am_michael.
Readers who had Michael saved fall back to the default. Michael's files stay in R2 and audio/ until Yoshi says
to delete them. A replacement male voice is being picked: samples of am_echo, am_adam, am_eric, am_fenrir,
am_liam, am_puck, bm_daniel, bm_lewis, bm_fable sent (Psalm 1:1-2, Deut 6:4, John 3:3). Note: George (16
chapters) and Ivan (2) are barely recorded — Olivia is the only complete voice right now.
The splice now only matters for Olivia: bash tts/record_splice.sh af_heart.
IDEA (Yoshi, not started): YouTube audiobook readings from the recorded voices. Rights are fine (Kokoro is
Apache-2.0, the text is his edition). Ad money is the risk: YouTube's July 2025 "inauthentic content" rule
demonetizes mass-produced AI-voice uploads; his own human input on each video (spoken intro, on-screen text)
is what keeps it monetizable.
S473 — REPLACEMENT VOICE, still open. Yoshi heard 9 male Kokoro voices, then 4 American voices with British
speech rules (lang en-gb), then Liam+Echo blends (70/30, 50/50, 30/70, 50/50 British) — style vectors mixed in
kokoro_onnx, names tuned on Echo applied. No pick yet.
NEW IDEA (Yoshi): his OWN voice. Kokoro can't learn a voice. Chatterbox (Resemble AI, MIT, free, runs locally)
clones from a recording. Next step: Yoshi records 1–2 minutes (quiet room, phone close) reading Psalm 1 + verses
with Yahuah / Yahusha / Yashar'el / Elohim, attaches it; Claude builds the same Psalm 1 test passage in his voice.
Measure speed on one chapter before promising a full-library run (Chatterbox is much heavier than Kokoro).
Yoshi (00:45): Liam+Echo blends liam30-echo70 and liam50-echo50 are "pretty good" — the front-runners. The blend is
style = w*am_liam + (1-w)*am_echo (kokoro get_voice_style), am_echo's IPA overrides, lang en-us. record_bible.sh /
gen_bible.py take a voice name only — a blend needs a small change (new voice id, e.g. "liam_echo", mapped to the mix).
S474 (2026-10-26) — VOICES.
- S473 push confirmed at session open (origin/main = b356d31).
- Blends now record: tts/names_ipa.py has BLENDS (liam30_echo70, liam40_echo60, liam50_echo50 — style mix of
  am_liam + am_echo, Echo's settled names, en-us). gen_bible.py and splice_names.py take a blend id like any voice:
  bash tts/record_bible.sh liam30_echo70. Tested on Psalm 117. Samples of all three sent (Psalm 1, Ps 23:1, Deut 6:4,
  John 3:3, names roll) — tts/blend_sample.py remakes them. Yoshi's pick: still open.
- Olivia splice: --test on Psalm 1 sent (vv. 2 and 6 re-spoken); Yoshi started record_splice.sh af_heart (01:40),
  stopping the Sky recording to do it — restart Sky after with bash tts/record_bible.sh af_sky (resumable).
- Noticed: chapters_all.json keeps the English bracket after restored names in 1,713 verses, so the recordings say
  it aloud ("Yahuah Eloheinu, the LORD our God, is one Yahuah"). Yoshi to decide whether that stays.
- His own voice: Chatterbox clone built in the cloud from voice-clone/yoshi-normal-take1.m4a (first 13 s as the
  reference). Names respelled for it (it can't take IPA): Ee-ah-oo-ah, Ee-ah-oo-sha, Yah-shar-el, El-oh-heem...
  First cut saved: voice-clone/yoshi-clone-psalm1.mp3. Speed: 1 min 48 s of audio took ~20 min on 2 cloud CPUs —
  far too slow for the whole library on CPU; a full run would need a GPU. Allowlist now has huggingface.co, *.hf.co,
  download.pytorch.org (Yoshi added 01:39).
- Yoshi on the clone (02:07): "sounds nothing like me" (not bad, but not him); ordinary words decent; sacred and
  Hebrew names butchered. Chatterbox reads spelled-out text only, so the names can't be set the way Kokoro's are.
  Cut B (other reference stretch) stopped. Whether to keep trying his own voice: open, his call.
- Second route tried (02:10): Kokoro reads (blend liam30_echo70, names as settled), then Chatterbox's voice
  converter (chatterbox.vc) turns that voice into Yoshi's (reference = first 13 s of his take). Sample:
  voice-clone/yoshi-voice-from-blend.mp3. Speed: 74 s of audio in ~6 min on 2 cloud CPUs. Waiting on his ear.
- Yoshi (02:16): the voice-converter route is "much better." He noticed it raised his pitch, so he recorded
  Desktop/"a deeper version.m4a" (19 s) → voice-clone/yoshi-deeper-from-blend.mp3. KEEP the normal take too —
  "we may use it as one of my voices." Fun clips (Desktop: just for fun / even funnier / morgan rediculous claude)
  converted too → voice-clone/*-claude-voice.mp3. Clips that go in are untouched on his Desktop.
- Note for scripting: the converter keeps the SOURCE reading's rhythm and pitch shape (Kokoro's); the clip gives
  only the voice. Singing into the clip won't make it sing. To sing scripture, sing the source and convert that.
- To make each sample: cloud venv with chatterbox-tts (torch 2.6 CPU, setuptools<81 for perth), vc.py
  <source.wav> <ref.wav> <out.wav>. Load-once multi-ref runs died after the first file — run one at a time.
- Yoshi (11:16) kept three samples: voice-clone/yoshi-clone-psalm1.mp3, morgan-ridiculous-claude-voice.mp3,
  yoshi-deeper-from-blend.mp3. Deleted the other samples. All his recordings (.m4a) kept.
S475 (2026-10-26) — VOICES.
- Olivia splice (record_splice.sh af_heart) still running at 11:26: 1,311 of ~2,064 chapters done (in Jubilees),
  ~200 chapters/hour, so about 3.5–4 hours left. After "All done": Yoshi runs node _s444_upload_audio.mjs, then
  restarts Sky with bash tts/record_bible.sh af_sky.
- Yoshi's pick for the male voice: liam50_echo50 (50/50 Liam+Echo). Next is tuning the names by ear on that
  blend, then recording it (bash tts/record_bible.sh liam50_echo50). Don't start it while the splice is running.
- Yoshi's own voice: BOTH takes, as two voices (the normal take and the deeper take). Still open: the speed of a
  full run. The converter took ~6 min for 74 s on 2 CPUs, and two voices doubles the work, so a GPU is needed.
- EXTRA-BOOK PEOPLE, pass 1 (built, NOT in the app or DB yet): _s475_extra_people_build.py →
  people-places/s475_extra_people.json + S475_EXTRA_PEOPLE_REPORT.md. 1 Enoch, 2 Enoch, Jubilees, Jasher.
  6,347 verse occurrences linked to 283 canon people; 1,163 held (100 names) with reasons; 791 raw extra-only words.
  Rule: a name links only when exactly one person by that name stands in the canon era the book covers
  (Enoch books: Genesis 1–11; Jubilees: Genesis–Exodus; Jasher: Genesis–Judges 2). Shared names settle by family
  names in the verse → chapter → two chapters either side → (Enoch books only) the book itself, by count.
  Person/place names (Shechem, Hebron, Adam...) link only when the verse settles it, or when the name is mostly a
  person in the canon and the verse has no place wording. 1 Enoch's title "that/the Son of Adam" (46–48) is
  never linked to Adam the man (Red Line 12). Spot-check of 12 links: all right.
  Held, correctly: Pharaoh (several kings), Canaan/Moab/Seir/Cush/Midian (lands and peoples), Eliezer in Jasher
  (Abraham's servant has no family on file to settle him), 7 Jubilees "Enoch" verses (44:11 is Reuben's son).
  Per-verse fix: Jasher 5:1 "Enoch the son of Seth … 905 years" → Enosh. FLAG for Yoshi: check whether Jasher 5:1
  in his edition should read Enosh (Gen 5:11 gives Enosh 905 years); not changed in the text.
- Open question for Yoshi: angels (Michael, Gabriel, Uriel, Raphael) — Michael is held because the canon only has
  him in Daniel/Jude/Revelation, outside the era. Angels likely need their own rule (not era-bound).
NEXT (S476): sort the 791 extra-only words into real people / places / ordinary words (Jasher's kings and
  generals — Angeas, Rikayon, Zelicah, Kikianus, Latinus, Turnus, Azdrubal, Niblos; watchers and angels), then
  the app/DB step for the links, then blurb batches, then the passage guide. Olivia splice upload + Sky restart
  if not done; tune names on liam50_echo50; GPU plan for Yoshi's two voices.
- Yoshi (11:56): FREE ONLY for his own voice — no money for paid/rented services (he stressed "free" from the start).
  He'll record ~30 min if it sounds more like him. Route: train a fast reader on his voice on a free GPU
  (Kaggle/Colab), then record on his Mac. Chatterbox full-library conversion is dropped as too heavy.
- REVIEW of S471–S475 (Opus sessions) against the files, S475 on Fable: commits and deploys match the notes (S472
  people & places, S473 tribes/nations + Michael removed, three S473 commits all pushed); the 35 changed verses in
  tts/chapters_all.json are the approved S456 canon fix (Ps 119 letters, 14 epistle subscriptions); S474's blend
  code is sound (uncommitted with the S470 offline work). ONE REAL BUG FOUND: the "bracket" note was a strip-list
  gap, not a decision — app/src/lib/stripParentheticals.ts lacked "(the Lord)", possessives "(Lord's)" "(God's)",
  "(most high God)", "(Lord Jesus Christ)" etc., so 835 verses (722 in Jasher) were SPOKEN with the English bracket.
  Fixed: list extended (typecheck clean; the reader's hide-brackets toggle gains the same forms), chapters_all.json
  spoken text regenerated. The running Olivia splice loaded the old text (77 Jasher chapters already done), so after
  "All done" Yoshi runs: bash tts/redo_bracket_chapters.sh af_heart (drops the 270 affected chapters from the
  done-list and splices them again), then upload. Sky and George need the same redo later. Still uncommitted.
- S475 (Fable) BUILT, uncommitted: voice picker BEFORE the first play of each app open (Yoshi's idea) — App.tsx
  startPlaybackAsking / handleVoiceAskPick / voiceAskStart effect; VoicePickerModal exported from AudioPlayer.tsx.
  Top ▶ and "Play from here" ask once per app open; skips and chapter auto-advance never ask. Typecheck clean.
- BUG (Yoshi, 2026-10-26): the spoken-verse highlight does not carry into the next chapter on auto-advance; the
  audio keeps reading. Not found by reading; needs a live test. Look first at (1) queueChapterFromVerse: speak()
  is called BEFORE the onStart/onEnd handlers are subscribed, so a run that starts synchronously is missed;
  (2) the recorded engine's prefetched next-chapter run and which handlers are live when it starts.
- IDEA (Yoshi): a modern version in the app. NIV/ESV/NLT need publisher licenses (not free). The Berean Standard
  Bible (public domain 2023) and World English Bible (public domain) can take the restored names through the
  existing pipeline. Claude's verdict: restore the Berean rather than hand-modernize the KJV; needs the S455-style
  audit of translation choices against the settled principles first, and audio later. Not decided by Yoshi yet.
- APPROVED (Yoshi, 2026-10-26 14:28): BUILD the Restored-Name Berean as a second canon edition. Berean Standard
  Bible is public domain (berean.bible/licensing.htm, April 30 2023; derivatives for commercial use allowed).
  Source: ebible.org engbsb. Yoshi read Ps 23, Matt 5:17–19, Gal 3 side by side and approved.
  Order of work: (1) marks saved by reference (book/chapter/verse) added BESIDE verse_id — existing rows untouched,
  run on a DB copy first, counts before/after; whole-verse highlights, bookmarks, notes, reading place cross over;
  word/phrase highlights carried by matching the words in the other edition, else whole verse + a per-verse note
  "carried over from the other edition — may need adjusting", plus a one-time message on first edition switch.
  (2) Edition picker: "Restored King James" / "Restored Berean"; canon books open in the chosen edition.
  (3) Restore the names on the Berean with the existing pipeline; then the S455-style audit of translation choices
  against the settled principles. Flags already seen: Matt 5:17 "abolish" (KJV "destroy"); Gal 3:10 "rely on works
  of the law" ("rely" is not in the Greek); Gal 3:23 "held in custody / locked up". Keep "Gentiles" where it stands.
  (4) Audio: Berean ships text-first. Until its recordings exist, pressing play in the Berean shows:
  "Voices are still being recorded for this version. Please switch to the Restored King James edition for the
  natural voices." (Yoshi's wording, lightly tidied — check with him.) Recordings for the Berean come after.
  (5) Strong's in the Berean (Yoshi): the Strong's numbers are tied to KJV words, so a Strong's press in the
  Berean opens a sheet: "There is no Strong's version for this edition" + the same verse in the Restored King
  James; the reader taps the KJV word they mean and gets the Hebrew/Greek as usual. Later possibility: the
  Berean's own word-to-Greek/Hebrew tagging (Berean Interlinear, same public-domain family) could tag the Berean
  directly and retire the sheet. Yoshi: "very useful" — so check the Berean Interlinear's license and format
  FIRST when the edition is built; the KJV-word sheet is the fallback if it can't be used.
- S475 BEREAN STEP 1 BUILT (Fable), uncommitted, NOT yet applied to the DB: DESIGN CHANGE — no partner-data
  migration. verses.canonical_verse_id (NULL = self) points a Berean verse at the King James verse at the same
  reference; canon_verse_id() helper. Writes: whole-verse highlights, bookmarks and notes store the canonical id;
  word/phrase highlights stay on the verse whose words they mark. Chapter reads find marks through the canonical
  verse and return THIS edition's verse_id; a word mark from the other edition comes back whole-verse with
  carried=true (Highlight model). Chapter text now carries verse.canonical_id (set only in the Berean) for xrefs,
  commentary, Strong's and people lookups. Files: data-schema/migrations/session475_canonical_verse.sql,
  data-schema/schema.sql, api/main.py (highlights/bookmarks/notes/chapter), api/models.py.
  Apply + dry run in one: python3 _session475_canonical_verse_apply.py (keeps nothing unless old and new
  queries match row for row for every partner). Reading position already resolves by reference (unchanged).
  NEXT (step 1b): app side — show "carried" marks with the note; use verse.canonical_id for lookups.
- WIN-BACK, AUTOMATIC (Yoshi 2026-10-26): first offer at 30 days after sign-up (was 90), the same offer again every
  90 days while they still have no subscription, the 7-day nudge after each send. Runs by itself once a day inside
  the API (lifespan task in api/main.py → jobs.winback.run_daily; job_runs table claims the day so two instances
  never both send; 90 sends/day budget, Resend free plan). Manual runs still work: python -m jobs.winback [--dry-run].
- EDITION PICKER placement (Yoshi): "Restored King James / Restored Berean" must be reachable from the top bar
  menu, or at least in Settings — ideally both. Part of Berean step 2.
- BOOK MENU (Yoshi 2026-10-26), built: (1) Acts 29 sits right after Acts in canon order. (2) First row of the
  Book menu switches the order: "Canon order" ↔ "Story order" (our own SHELVES, learned from the Cepher.s shape but not its order: canon order kept inside each shelf; extras set on the
  shelf they belong to — book-order.ts STORY_SHELVES; unplaced books land on a last "More" shelf). Saved in
  localStorage rop_book_order_v1. The placement table is a DRAFT for Yoshi to adjust by name.
- Josephus: off every Scripture shelf; last shelf named "Josephus — history, not Scripture". Yoshi unsure he belongs in the Book menu at all; moving him to a separate "Histories" door under the top menu is a later job (reader/search/audio all key off the one book list).

## 2026-11-23 — opening screen / "we want paying customers, not free users" (talked through, NOT built)

- His words: "that whole for-free premise I think is a misguided tactic… we really don't want free users, we want happy paying customers."
- Where the numbers sit: ~120 downloads, ~80 accounts, 3 buyers; ~4 Play installs in a month. The gap is account → paid, and installs.
- Apple 5.1.1(v): an app without significant account-based features must be usable without a login; a prompt is fine if it can be dismissed. Reading is the non-account feature; highlights, journal, plan tracking, My Teachings and the paid tiers already require sign-in. A wall on the whole app would likely be rejected. (Only Apple's wording was checked.)
- What exists now: the one-time sign-in ask (step 2 of the first-run welcome, "Not now — continue reading") and the recurring SigninReminderModal, softened at S430 (skips the first launch, waits 45 s, 3-day cooldown — lib/signin-reminder.ts).
- Direction he chose: replace "Not now — continue reading" with a FULL-SCREEN ask with a small X at top right (X visibly findable, ~44 pt tap area, so a reviewer can get past it). Same layout for the first-run ask and the recurring reminder.
- The screen should sell the paid product, not a free account: the trial, what is locked, a taste of the voice — the account is a step inside starting the trial.
- His order before building it ("so I guess we won't do that tonight"): first a how-to / instructional for the app; add some teachings into the app; connect all his books as e-readers — "so that we cover everything they see would be beneficial for paying." THEN the opening screen.
- Manage.tsx currently tells readers "Reading the free canon never requires an account" — stands unless he decides otherwise.

Dec 3 2026, 9:09 AM — HIS WORD ON THE STORES AND THE APPS (after a store-listing review he pasted in; Claude had offered to paste the S514 copy into Play Console): "we dont touch the app and play store until we line everything out, we need an app in every corner of the market and the devotionals and readers are the easiest for us, we also need screenshots that are white in stead of black with white letters, those are missing from the stores, we need to make this bible app usable offline". So: NO store listing change (either store) until the whole line-out is agreed; light-theme screenshots (white page, dark letters) are to be made for both stores; the Study Bible is to work offline; the next apps are the devotional app and a reader app for his books. Checked the same morning on the live store pages: Apple subtitle is still "The sacred names restored", category Reference, 3 ratings, accessibility not filled in; Play shows 50+ downloads, no rating, updated Jun 7 2026 — neither store carries the S514 copy. Line-out as put to him in chat Dec 3 (NOT yet agreed): (1) Study Bible offline build + store billing + ratings prompt + light screenshots + S514 copy, all in ONE store release; (2) Devotional & Journal app from the fourteen devotionals; (3) ONE reader app holding all his books (not one app per book: Apple rule 4.3); (4) teaching/courses app last.
Dec 3 2026, 9:14 AM — HIS ORDER OF THE WHOLE WORK (his words): "i think those things matter way more than uploading to kindle and bookspace becase the app market is so much more lucrative with so much more potential and from my understanding, only people who are absolutely saturated across every corner of the market and are on every social media platform are the ones that ai and google keep recomending so, after we launch all our apps, fix books, and prepare as scripture says for a windfall with faith and hope, then launch across every social media app, start being short leaving people wanting more". So: apps first, then the books, then every social platform at once, with short pieces that leave people wanting more. PUT TO HIM BY CLAUDE THE SAME MINUTE (his to overrule, not yet answered): the KDP uploads are finished files and about an hour of his clicks, and every book now carries the app page and its 10% code, so they feed the apps rather than compete with them; and the thing the Study Bible lacks is people (about 120 downloads and 3 buyers in six months), which more apps do not supply, so one short-video channel started now would give the launch someone to launch to.

Dec 3 2026, 12:11–12:29 PM — S572: THE OFFLINE WORK, ALL OF IT LOOKED AT; WHERE IT STANDS. Read in full: capacitor.config.ts, contentCache.ts, offlineDownload.ts, offlineKeep.ts, downloadManager.ts, contentVersion.ts, recordedAudio.ts (audio), the boot path in App.tsx and main.tsx, every place a highlight / note / bookmark / journal entry is saved or loaded. Tests run (offlineKeep 7 of 7, offlineDownload 11 of 11, stripParentheticals 13 of 13, verse-align 8 of 8, new offlineEntitlement 15 of 15); `tsc -b` clean; web app built. TRIED WITH THE NETWORK CUT: the built app in a real browser against a STAND-IN server (`_s572/run.py`, `run2.py`: 2 free books, 1 Enoch as a paid book), not the real API (neither Claude's workspace nor the shell on the Mac can reach api.bible.remnantofpromise.org) and NOT on a phone.
DAYS OFFLINE BEFORE RE-LOCK: no answer was written in the handoff, so 30 DAYS is used (`OFFLINE_GRACE_DAYS` in app/src/lib/offlineEntitlement.ts, one number to change).
THE SEVEN QUESTIONS, AS THE CODE STOOD AT THE START OF S572:
 1. Does the app open with no signal? Store apps (June builds): NO, they load the live site. The code since S470 serves its own pages, so a NEW build opens; but `npx cap sync` has not been run since (android and ios still carry server.url = the live site in their synced config; app/dist is from Oct 28). The website in a browser does not open offline (no service worker): by design, the store apps are the offline product.
 2. Does the 66-book text read? Only what "Keep available offline" downloaded (Settings; one switch; everything the reader's membership includes). Nothing is packed inside the app, so a first launch with no signal shows the menu and no text. AND A REAL FAULT: on every launch the first chapter was asked for before the app knew the reader's tier, which skipped the saved copy, so with no signal the opening chapter showed no text EVEN WITH THE WHOLE LIBRARY DOWNLOADED (seen in the browser trial). The S470 note "opens with no signal and reads downloaded text" was never true on a cold open.
 3. Restored books: same download, for the tiers that include them; same fault.
 4. Does a downloaded voice play? There is NO voice download. Natural voices stream from the audio server; only the next chapter is fetched ahead. One voice for the whole library is 2.7 GB on disk (Olivia; Genesis 70 MB, John 35 MB, Psalms 81 MB), so a voice download has to be book by book.
 5. Highlights, notes, bookmarks, journal: NOTHING is saved on the device. Each save goes straight to the server; with no signal the save fails with an error and existing marks do not show. No queue to sync later. (Reading position and display settings DO keep a device copy.)
 6. Signed-out reader with no signal: reads what was downloaded as the free reader (after the fault in 2).
 7. Paying member with no signal: the downloads were found by a stored tier that NEVER EXPIRED (no re-lock at all), the app treated the member as signed out (no member features), and a signed-out answer from the server was treated the same as no signal (so a signed-out reader kept reading the paid copy).
ALSO FOUND: (a) iPhone: with server.url gone the iPhone app's address is capacitor://localhost, which the API did not allow (only https://localhost, the Android one): a new iPhone build would have shown no text even ONLINE. (b) `app/public/download/` holds two old .apk files (228 MB, not in git): a build on this Mac would have packed them into both store apps. (c) Study tools are not in the download and fail with no signal: Strong's / lexicon entries (the interlinear words ARE downloaded; tapping one is not), TSK, Nave's, Vincent's, Compare, Maps, People & Places, Nikkudot, Search, Reading Plans (shows the raw words "TypeError: Failed to fetch"), Today's devotional, teachings. The Appointed Times calendar works with no signal (it is computed on the device). (d) The download asks the server about seven times per chapter, one at a time, for every chapter of every book: over ten thousand requests for a full library. HOW LONG IT TAKES ON A PHONE IS NOT MEASURED. (e) On iPhone the app cannot tell Wi-Fi from cellular, so the automatic refresh after a deploy waits for "Allow updates over cellular" or "Sync now" (already said on the Downloads screen). (f) Readers on the June builds run at the live site's address; the new build runs at the app's own, so their device settings and any download start fresh on update (sign-in on the phone survives: it is kept in the phone's own store). (g) NOT CHECKED: whether the audio server (R2) allows the app's own address for the timing files.
BUILT IN S572 (in the files, NOT pushed, NOT in any store build):
 - app/src/lib/offlineEntitlement.ts (+ test): every good membership check is stored with its time; with no signal the stored membership stands for 30 days, then the app opens as the free reader until a check succeeds; nothing is deleted, and the paid downloads open again at the next good check; a clock set back more than a day does not stretch it; a signed-out answer from the server (401/403) drops the stored membership at once. With no signal and inside the 30 days the app treats the reader as the member they are.
 - contentCache.ts: the saved copy is opened for READING at the first frame under the last confirmed tier (writes still wait for the server's answer, so nothing can be filed under the wrong tier); the free text stored under any tier is served to any reader when the payload itself says the book is free (so a member past the 30 days, or whose tier changed, still reads the 66 books).
 - main.tsx, App.tsx: wired; a chapter not on the device with no signal now says so in plain words.
 - hosting/render.yaml: capacitor://localhost added to CORS_ORIGINS (takes effect when the API redeploys with it; if Render does not take the value from the file it must be typed into the dashboard: HIS).
 - app/scripts/strip-native.mjs and the three cap: scripts in package.json: installers are removed from dist before the sync.
 BROWSER TRIAL AFTER THE CHANGES (stand-in server): cold open with no signal reads the last chapter and any downloaded chapter, signed out and as a member; the member reads the paid book; 31 days on with no signal the member reads Genesis and NOT the paid book; one good check opens it again; after a signed-out answer the paid book is closed and the free text still reads.
WHAT IS MISSING, IN ORDER (none built):
 1. The free 66 books packed inside the app, so it reads from the first second with no signal, no account and no download. About 1.8 MB packed. Needs the text exported from the live server in the app's own shape (verse numbers must match the server's for highlights): a script run once on the Mac.
 2. Highlights, notes, bookmarks and the journal kept on the device and sent up when signal returns.
 3. Voice download, book by book.
 4. Strong's / lexicon and search with no signal; then the other study tools, or a plain "needs a connection" on each.
 5. The download made faster (one request per book instead of seven per chapter) and timed on a real phone.
 6. The rest of release (1): ratings prompt after the third chapter of listening, "Our other apps" page, light screenshots, S514 copy, Apple's accessibility boxes.
 HIS STEPS FOR ANY STORE BUILD: `git push`; `npm run cap:sync` on the Mac; Xcode (archive, upload) and Android Studio (signed bundle); the test on his own phone in airplane mode.

Dec 3 2026, 12:38 PM — VOICES CUT TO THE TWO THAT EXIST (his words, 12:37 PM: "you need to delete all voice options but olivia and sky also because they are the only two that are even there, you click ivan, it plays one of the girl voices, since people will download, they only need the built options"). Counted on the Desktop: Olivia 2,270 chapters, Sky 2,270 (the same list, book for book); George a few Psalms; Ivan none. On the audio server: Sky Genesis 1 and Revelation 22 answer, Ivan Genesis 1 does not (three files tried, not every file). `app/src/lib/recordedAudio.ts`: the list is Olivia (default) and Sky; Sky loses the "still recording" words; a reader whose saved voice was George or Ivan gets Olivia, and the old Sky name still finds Sky. `AudioPlayer.tsx`: the free-reader line says "Olivia and Sky". The voice download (missing item 3) is for these two only. NOT pushed.
Dec 3 2026, 12:48 PM — S572 CONTINUED: MISSING ITEM 1 BUILT (the 66 books packed inside the app), waiting on ONE block in his Terminal. His words when told the text had to come from the server: "what are you talking about, they went to the server from my mac"; then "i know im ignorant, just need you to explain". CHECKED, BY CONTENT: the live server text was read through the browser pane on his Mac (all 66 books, 1,189 chapters, 31,102 verses; about one minute, four requests at a time) and each chapter compared with `source-texts/parsed/canon.modernized.json`: 44 OF THE 66 BOOKS DIFFER. Philemon read side by side: the live text has "Lord Yahusha HaMashiach (Jesus Christ)" and "in the Lord" and no closing subscription; canon.modernized.json has "Yahuah (Lord) Yahusha HaMashiach" and "in Yahuah (Lord)" and still carries "Written from Rome to Philemon, by Onesimus, a servant."; canon.json has the old "thy / thee" wording. So NEITHER MAC FILE IS THE TEXT THE APP SHOWS: the server holds fixes (the New Testament Lord rule, the subscriptions, others) that were applied there and never written back into the files. ANYTHING REBUILT FROM THOSE FILES (a re-load of the canon, a printed Bible volume) WOULD UNDO THEM: to be put right before either is done; not done here. Also learned: the server's numbers run in one unbroken line (books 671-736, chapters from 11385, verses from 244097 for Genesis 1:1, 31,102 in order); 33 chapters carry an intro (Matthew 1-28 at 20-53 thousand characters each, Deuteronomy 32, Isaiah 56, Mark 9, John 20, 1 Corinthians 11).
 BUILT: `app/scripts/pack-canon.mjs` (`npm run pack:canon`, run on the Mac): reads the live text and writes `app/public/offline/books.json`, `offline/canon/<book>.json` (the server's own answers, numbers included) and `offline/manifest.json`; it stops if the server does not list 66 free canon books or a chapter's verse count is off. `contentCache.ts`: when no copy of a chapter is stored on the device, the packed copy is read (free canon only); the download does not count the packed copy as stored, so "Keep available offline" still saves the live text and keeps it current. `App.tsx`: with no stored book list and no signal, the packed list is used. BROWSER TRIAL (stand-in pack of Genesis): first launch with no signal reads Genesis 1 and 2 and shows the whole menu; a book not in the pack gives the plain no-connection line; online, the live text replaces the packed copy; the earlier trial (download, 31 days, sign-out) still passes. tsc clean; tests 15, 7, 11 pass.
 NOT DONE UNTIL HE RUNS IT: the real pack (the folder `app/public/offline/` does not exist yet). The pack is a copy taken on the day it is run: `npm run pack:canon` again before every store build.
Dec 3 2026, 1:05 PM — S572 CLOSE: THE PACK IS REAL AND LIVE; THE FIRST MAC FILE NOW EQUALS THE SERVER. He ran the block at 12:58 PM and pushed (62f619d..065027c). (1) THE PACK: `app/public/offline/` = 66 books, 1,189 chapters, 31,102 verses, 7.5 MB; verse numbers in one unbroken line from 244097; each of the 66 books' text equal to the server's as read separately through the browser pane (66 of 66 by a per-chapter fingerprint of every verse's words). Live after the push: bible.remnantofpromise.org serves /offline/manifest.json, the API reports commit 065027c, Philemon reads on the live site. (2) HIS WORD, 12:57 PM: "well we need to fix the mac?" — yes. `source-texts/parsed/canon.modernized.json`: 606 verses rewritten to the server's words, 0 now differ, 31,102 verses, nothing but verse text touched; the old file kept beside it as `canon.modernized.json.pre-s572` (the folder's own habit). NOT YET PUSHED. What the 606 were: "Yahuah (Lord)" -> "the Lord" / "Lord" where it is said of Yahusha (464 places), "Yahuah" -> "Adonai" (130), 14 letter endings removed, the 21 Psalm 119 letter headings out of the verse text, JEHOVAH forms, Psalm 81:3, Amos 3:7, 1 John 3:4-5, Galatians 1:3 and 1:19, Romans 15:30, and 14 single places. STILL WRONG ON THE MAC: `canon.json` (the "thee / thou" wording the modern file was first made from) carries none of these, and `restoration-pipeline/_session149_modernize_canon.py` would rebuild the modern file from it and undo them; `tts/chapters_all.json` and the book manuscripts were not compared. First job of S573. NOT CHECKED: whether Render took `capacitor://localhost` into CORS_ORIGINS from render.yaml (cannot be asked from a browser; it shows on the first iPhone build or in the Render dashboard).
Dec 3 2026, 1:10 PM — THE ACCOUNT ASK NOW COMES ON THE FIRST OPEN (his words, 1:08 PM: "today i met a man and showed him how to downoad the bible app and there was no prompt to create free accounti had to find the sign in ... that is a major problem"). CAUSE: the S430 "scripture-first" rule skipped the first open on purpose, waited 45 seconds on later opens, at most once in 3 days, and Sign in sat inside the More menu. CHANGED: `app/src/lib/signin-reminder.ts` and `components/SigninReminderModal.tsx`: on the first open the ask ("Keep your place — for free": Create free account / Sign in / Maybe later) comes 4 seconds after the sacred-name choice; later opens are as before (45 seconds, once in 3 days). Seen in the browser trial on a phone-sized screen (`_s572/` run4): not during the name choice, up 6 seconds after it, not again on the next page of the same launch. The store apps load the live site, so this reaches phones on his push with no store build. NOT pushed. STILL TO DO (S573): a "Create free account" button that stays in plain sight on the top bar for a signed-out reader, instead of inside More.
Dec 3 2026, 1:15 PM — THE ACCOUNT ASK ON EVERY OPEN (his words, 1:14 PM: "it should prompt to sign in or create a free account every time the app is oppened once...i mean i dont think thats unreasonable"; and of the old rule: "it should have never been that way"). `signin-reminder.ts`: REMINDER_COOLDOWN_HOURS 72 -> 0 (once per open while signed out, never twice in one open), REMINDER_DELAY_SECONDS 45 -> 4. tsc clean; the once-per-open guard is the same code tried at 1:10 PM (no second ask on the next page of the same open); the every-open case itself was not run again in the browser. The 1:13 PM push (first-open ask, Mac file) went through; THIS change is not pushed.
Dec 3 2026, 1:25 PM — BEFORE THE KDP UPLOADS (his question: "all my kdp books are ready to be uploaded for newest files and book covers correct?"). CHECKED: every paperback cover in FINAL Book Covers against its inside PDF in FINAL Books (cover width = two trims + spine for that page count + bleed): all 14 fit; the 14 hardcover covers step by page count consistently; every inside, Kindle file and listing present, dated Dec 3. NOT READY ON ONE COUNT: the 14 Kindle files were searched for every place where the Mac Bible file differed from the server (the 606 verses of S572): 40 PLACES IN 11 BOOKS quote the old Mac form (Enoch 14, Rapture Case Closed 7, Ephraim Rising 3, My Yoke Is Easy 3, Revelation Explained 3, Exposing the Wolves 2, Galatian Deception 2, The Sides of the North 2, What Is Zionism 2, Jubilees 1, Not My People 1; none in Decoding Salvation, The Faith in Jesus That Saves, You Should Have Known Better). Mostly Isaiah 11:11 and like verses ("Yahuah (Lord)" where the server reads "Adonai (Lord)") and New Testament places ("Yahuah (Lord)" where the server reads "the Lord" / "Lord": Acts 10:14, 21:20, 17:27, 22:16, Romans 10:12, Hebrews 8:2, 12:14, Luke 13:35), Psalm 81:3, Genesis 22:14. The books were checked against the Mac file, which was behind. TO SETTLE BEFORE FIXING: Luke 13:35 and Acts 22:16 are Old Testament words quoted in the New (Psalm 118:26; Joel 2:32), where his written rule gives "Yahuah (Lord)": there the BOOK may be right and the SERVER wrong. The devotionals (14) were NOT searched: only their covers are in FINAL Book Covers. Search script: this session, not saved; method = for each changed verse, the changed words with three words either side, looked for in each book.

Dec 3 2026, 1:40 PM — S573: JOB 1 (THE MAC'S BIBLE FILES), DONE AS FAR AS THE MAC ALONE CAN PROVE IT; JOB 2 NOT STARTED (usage). All compared verse by verse, by content. Tools and lists: `_s573/` (README there).
 (1) `source-texts/parsed/canon.json` (the "thee / thou" wording): 542 verses changed to carry the server's NAMES in the old wording, nothing else in the file touched (checked: every other field identical); the file before is `canon.json.pre-s573`. What the 542 were: "Yahusha (Lord)" -> "the Lord" / "The Lord" (153 places), "Adonai (Lord)" -> "Lord" / "the Lord" where it is said to or of Yahusha (95), "Yahuah" -> "Adonai" (126), "Yahuah (Lord)" -> "the Lord" / "Lord" in the New Testament (73 places in 70 verses), "Yahusha (Lord)" -> "Yahuah (Lord)" (7), Deuteronomy 10:17, Psalm 136:3, Acts 2:36, Revelation 19:16. The letter endings, the Psalm 119 headings, the JEHOVAH forms, Psalm 81:3, Amos 3:7, 1 John 3:4-5 were ALREADY in canon.json (it was ahead of the modern file there).
 (2) `restoration-pipeline/_session149_modernize_canon.py` learned the one rule it lacked: every verbal "art" reads "are" (as the server does), except "Our Father which art in heaven" and "art" the noun; and "honoureth" -> "honours" (the text spells "honour" 133 times; it had "honors"). Its own tests pass, 34 of 34 (7 new).
 (3) THE PROOF: the script run on canon.json in memory against canon.modernized.json (= the server, 0 differ, checked again against the packed text): 31,102 verses, 30,844 IDENTICAL, 258 DIFFER, 0 unexplained. All 258 are places where THE SERVER IS BEHIND, not the Mac: 253 verses with an old verb ending the S149 sweep was meant to take out and never reached the server (261 words: "you fearest", "cheweth", "holdeth", "What thinkest you"...); 4 where the server turned the NOUN "art" into "are" (Exodus 30:25 and 30:35 "after the are of the apothecary", 2 Chronicles 16:14 "the apothecaries' are", Acts 17:29 "graven by are and man's device": plain faults a reader sees today); Obadiah 1:5 ("how art you cut off"). List: `_s573/server_behind.json`. Migration WRITTEN, NOT RUN: `data-schema/migrations/session573_last_sweep.sql` (each verse changes only if it still reads exactly the old text). canon.modernized.json was left equal to the server.
 (4) FOUND, BIGGER THAN THE 258: the S149 modernizer works from a LIST of verbs. After its whole list has run, about 600 other old verb forms still stand in about 1,070 verses of the live 66 books (aileth, selleth, careth, changeth, shewedst...; mostly words used 7 times or fewer). So the live text is modern in most verses and old in about 1,330. RECOMMENDED: ONE complete pass (every remaining -eth / -est verb, each form checked), ONE migration, instead of 258 now and the rest later. That is scripture text: Opus session, his yes.
 (5) THE RECORDED VOICES: `tts/chapters_all.json` (the words Olivia and Sky read, Oct 26) against the server today: 280 verses in 162 of the 1,189 chapters differ; 276 of them differ in what is SPOKEN. Kinds: "the LORD's" then, "Yahuah's (LORD's)" now (107); "Lord GOD" then, "Adonai Yahuah (Lord GOD)" now (28 and the Psalm 68:20 kind); the New Testament Greek-form names then (Elias, Esaias, Jonas, Noe, Juda, Sion...), the Old Testament spellings now (S499); JEHOVAH; the S570 verses. So in 162 chapters the voice says a word the screen no longer shows. `audio-text/canon_live.json` (Oct 13): 315 verses in 177 chapters. Any text migration adds to this: the 258 alone take it from 162 chapters to 328. Re-recording is by chapter (two voices).
 (6) 70 NEW TESTAMENT VERSES TO JUDGE (`_s573/nt_lord_70_to_judge.json`): the Mac read "Yahuah (Lord)", the server reads "the Lord" / "Lord"; carried as the server reads, by the standing rule that the server is the true text. His written rule keeps "Yahuah (Lord)" where the New Testament quotes the Name from the Old or speaks to the Father, and the server DOES keep it at Romans 10:13, Acts 2:21, Hebrews 1:10, 1 Corinthians 12:3 (123 New Testament verses in all). But among the 70 are Luke 13:35 and 19:38 (Psalm 118:26), Acts 22:16 (Joel 2:32), Luke 2:29, Luke 10:21 ("Father, Lord of heaven and earth"), Acts 4:24, Acts 17:24, where the rule points to the Name and the server reads "Lord". Not changed; to be judged verse by verse (Opus), then server and Mac changed together. This is the same question the 1:25 PM entry left open for the books.
 (7) THE RESTORED BOOKS: not compared. Neither shell can reach the server, and the paid books cannot be read through the app's public address. `_s573/pull_server_text.py` is written for his Terminal: one read-only SELECT of every verse, saved to `_s573/server_text/` (in .gitignore; outside the app), then each `source-texts/parsed/*.json` compared and one line printed per file. NOT RUN. (pack-canon.mjs was left alone: it reads the public address, which gives only the free books.)
 MY MISTAKE, PUT RIGHT: the modernizer was run once by itself, which overwrote canon.modernized.json; it was put back from git and checked 0 differ against the server. It also rewrote the two `_scratch/_session149_*` report files (scratch, out of git).
 NOT VERIFIED: the migration (never run); that `restore.py` run on the King James source would give today's canon.json (not asked, not tried); the restored books; anything on a phone. NOT STARTED: JOB 1B, JOB 2 and all after.

Dec 3 2026, ~2:30 PM — S574 (Opus): JOB A STEPS 2 AND 3 DONE ON THE MAC; NOTHING RUN ON THE SERVER. Tools and lists: `_s574/`.
 (1) STEP 1 (restored books): `_s573/pull_server_text.py` had not been run (no `_s573/server_text/`); the line was given again.
 (2) THE 70 JUDGED by his written NT Lord rule. 32 GO BACK TO THE NAME "Yahuah (Lord)": Mark 5:19 (Luke 8:39 reads Elohim); Luke 2:29, 10:21, Acts 4:24, 4:29 (the Father spoken to); Luke 5:17 (Exodus 15:26); Luke 13:35, 19:38 (Psalm 118:26); Acts 8:24 (8:22 "pray Elohim"); Acts 12:17 (12:11 Yahuah sent his angel); Acts 13:10 (Hosea 14:9); Acts 17:24 (Isaiah 42:5); 17:27 (Isaiah 55:6); 18:25 (Isaiah 40:3); 21:20 (21:19 what Elohim wrought); 22:16 (Joel 2:32); Romans 10:12 (10:13, Joel 2:32); 1 Corinthians 10:22 (Deuteronomy 32:21); 2 Corinthians 3:16, 3:17, 3:18 (Exodus 34:34); 8:21 (Proverbs 3:4); 10:18 (10:17, Jeremiah 9:24); 2 Thessalonians 1:9 (Isaiah 2:10); Hebrews 8:2 (the Father pitched the tabernacle); 12:14 (Matthew 5:8 "see Elohim"); James 1:7, 1:12, 4:10, 5:14, 5:15 (James's "Lord" is the Father: 1:5, 1:13, 5:4, 5:10-11 already read Yahuah); 2 Peter 2:11 (Jude 9, Zechariah 3:2). 38 STAY "Lord" as the server reads (said to or of Yahusha, an angel, or no Old Testament source: Acts 1:24, 2:47, 5:14, 9:35, 9:42, 10:4, 10:14, 11:8, 11:23, 11:24, 13:2, 13:12, 13:48, 13:49, 14:3, 14:23, 15:35, 15:36, 16:10, 16:14, 16:15, 16:32, 18:8, 20:19, 21:14; Romans 12:11; 1 Corinthians 3:5, 4:19, 7:17, 14:37, 16:7; 2 Corinthians 2:12, 8:5, 8:19; Ephesians 5:17; 1 Thessalonians 1:8; 2 Thessalonians 2:13, 3:1). canon.json carries the 32 (32 lines changed, nothing else). FOR THE BOOKS: Luke 13:35, Acts 17:27, 21:20, 22:16, Romans 10:12, Hebrews 8:2, 12:14 -> the BOOK is right; Acts 10:14 -> the book changes to "Lord". NOTICED, NOT CHANGED: 1 Corinthians 10:21 reads "the cup of the Lord ... Yahuah's (Lord's) table" (Malachi 1:7, 12) in one verse.
 (3) THE REST OF THE OLD VERBS: 615 forms added to the modernizer (VERB_ENDINGS_S574), each read in its verse; left alone: names (Japheth, Kir-haraseth, Pi-beseth, Mephibosheth...), nouns and adjectives (priest, teeth, harvest, midst, lowest, eldest...), "meetest" at 2 Kings 10:3 (adjective; changed only after "you", Isaiah 64:5); spelling kept (honour, shew); "listeth" -> "wills", "wotteth" -> "knows", "dureth" -> "endures". Tests 44 of 44 (10 new). After the run nothing old is left but those names, nouns and adjectives (91 words, all read).
 PROOF ON THE MAC: `_s573/cmp.py` before: differ 258. After: differ 1,341 = 1,312 verb verses (the 258 inside them) + 29 Name verses not already among them; every changed word checked to be one of the listed forms or one of the 258 (no other change). Every verse old -> new: `_s574/changed_verses.txt`.
 MIGRATION: `data-schema/migrations/session574_live_text.sql`, 1,341 rows, each changed only if it still reads the old text. It REPLACES session573_last_sweep.sql, which was moved to Desktop/_to_delete (do not run it). NOT RUN.
 (4) VOICES: once this is live, 1,613 verses in 690 chapters will differ from what Olivia and Sky speak (`_s574/rerecord_chapters.txt`); re-record once, after the last text change.
 NOT DONE: the run on the server, `npm run pack:canon`, the after-proof (`texts.py` / `cmp.py` differ 0), canon.modernized.json brought up; JOB A2 (books), B, C.
Dec 3 2026, 2:20 PM — S574: THE LIVE TEXT IS FINAL. His IP had to be added to the Render database access list (the cause of "connection was closed in the middle of operation"). He ran the pull, the migration and the pack: "verses changed: 1341 | still in the old form: 0". PROOF (checked here after his pack): all 1,341 read the new text on the server; `cmp.py` differ 0; `texts.py`: canon.modernized.json differ 0 (brought up, 1,341 verses); recorded voices: tts/chapters_all.json differs in 1,613 verses in 690 chapters (list `_s574/rerecord_chapters.txt`), audio-text/canon_live.json 1,648 in 697. RESTORED BOOKS vs server (`_s573/restored_report.json`): all equal but 4: Jasher 79:43 server dropped "(Jehovah)" after Yahuah (file right, source-echo); Hermas 15:3 file has OCR "Cod" (server right); Hermas 25:3 to read; Barnabas 1:22 holds a page of garbled Greek OCR of Hermas on BOTH sides (fault in both). Not changed. NOT PUSHED: modernizer, canon.json, canon.modernized.json, the new pack.

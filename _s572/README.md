# S572 no-signal harness

Runs the BUILT web app in a real browser with a stand-in server, then cuts the network.

1. Build: `cd app && npx vite build --outDir /tmp/s572/dist` (leave out `download/`).
2. Serve: `python3 serve.py /tmp/s572/dist` (port 5173, every route falls back to index.html).
3. `python3 run2.py` (needs Python Playwright + Chromium).

`run.py` holds the stand-in server (2 free books, 1 Enoch as a paid book, 2 chapters each, verses marked TESTVERSE) and the first survey;
`run2.py` turns on Keep available offline, cuts the network, opens cold, moves the clock 31 days, signs out.
The stand-in is NOT the real API: payload shapes for the study layers (words, commentary, cross-references) are not exercised.

#!/usr/bin/env python3
"""
S149 — Canon Modernization Overhaul (Part A)
=============================================

Modernizes the archaic 1611/1769 English skin from the canon edition's
verses.text while LEAVING THE RESTORED SACRED NAMES UNTOUCHED.

Restoration scope (per the S149 session-open prompt):
  * -eth verb endings        →   modern -s   (falleth → falls, hath → has,
                                              doeth → does, saith → says,
                                              cometh → comes, …)
  * thou / thee / thy / thine →  you / you / your / yours
  * hast / wast / wert /      →  have / were / were / do / did /
    dost / didst / shalt /        shall / should
    shouldst
  * ye                        →  you

Liberal-but-bounded additions (analogous verb-form layer; voice-gated):
  * art (in 2nd-person verbal context: thou art / who art / Lord art /
    God art / …) → are
  * doth / didst / shalt / wilt / mayst / mightst / canst / couldst → modern
  * mine X (attributive) → my X

Explicitly NOT touched (out of scope for S149; framework may want preserved):
  * unto (23.7% of canon verses — elevated cadence)
  * spake, smote (KJV past-tense forms)
  * brethren (Hebrew-resonance noun)
  * archaic vocabulary (whilst, amongst, betwixt, peradventure, oftentimes,
    whensoever, wherein, …)

Pre-stash discipline (CRITICAL):
  Restored Hebrew heads followed by source-echo parentheticals
  (e.g., ``Yahuah Rapha (the LORD that healeth thee)``,
  ``Yahuah Elohayka (the LORD thy God)``) MUST NOT be modernized inside
  the parenthetical — the parenthetical echoes the source's casing per
  the voice skill's Sacred Names Convention. We import _HEBREW_HEADS and
  the apostrophe-tolerant matcher from restoration_pipeline.restore so
  the protection set matches the live restoration pipeline exactly.

  Genuine KJV parenthetical body text (e.g.,
  ``(thou shalt eat unleavened bread …)`` at Exodus 23:15) is NOT
  preceded by a Hebrew head and is therefore left exposed to
  modernization — which is correct.

Specific verse-level edit:
  Proverbs 24:16:  *just man* → *righteous man*.
  Plus the framework-aligned tsaddiq parallels surfaced by the audit at
  the bottom of this file (TSADDIQ_TARGETS).

Usage:
    cd ~/Desktop/App
    python3 restoration-pipeline/_session149_modernize_canon.py

Outputs (no DB writes — pure file I/O):
    source-texts/parsed/canon.json.s149-pre-modernization     (backup copy)
    source-texts/parsed/canon.modernized.json                 (working output)
    _scratch/_session149_modernization_diff.txt               (full diff sample)
    _scratch/_session149_canon_changes.json                   (per-verse changes;
                                                               feeds the SQL
                                                               migration builder)

Determinism: this script is idempotent — running it twice produces the
same canon.modernized.json. Re-running over already-modernized text is a
no-op on verses with no remaining archaic forms.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import Iterable

# --------------------------------------------------------------------------
# Project paths
# --------------------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parent.parent  # ~/Desktop/App
CANON_JSON_PATH = REPO_ROOT / "source-texts" / "parsed" / "canon.json"
BACKUP_PATH = REPO_ROOT / "source-texts" / "parsed" / "canon.json.s149-pre-modernization"
OUT_JSON_PATH = REPO_ROOT / "source-texts" / "parsed" / "canon.modernized.json"
SCRATCH_DIR = REPO_ROOT / "_scratch"
DIFF_PATH = SCRATCH_DIR / "_session149_modernization_diff.txt"
CHANGES_PATH = SCRATCH_DIR / "_session149_canon_changes.json"
PIPELINE_DIR = REPO_ROOT / "restoration-pipeline"

# Make sure we can import restore.py for the Hebrew-head pre-stash.
sys.path.insert(0, str(PIPELINE_DIR))
from restore import _HEBREW_HEADS, _apostrophe_tolerant  # noqa: E402


# --------------------------------------------------------------------------
# Pre-stash: protect Hebrew-head(English-paren) source-echo
# --------------------------------------------------------------------------
# Same pattern as restore.py's _ALREADY_RESTORED_PAT, but we only need to
# stash here (the modernizer doesn't restore names — that's restore.py's
# job, which has already been run on canon.json). The pattern matches a
# Hebrew head (possibly followed by 's possessive) followed by an
# English-language parenthetical, and the parenthetical's CONTENT is what
# we are protecting from the modernization rules.
_HEBREW_HEADS_SORTED = sorted(_HEBREW_HEADS, key=len, reverse=True)
_PROTECTED_PAREN_PAT = re.compile(
    r"(?:" + "|".join(_apostrophe_tolerant(re.escape(h)) for h in _HEBREW_HEADS_SORTED) + r")"
    r"(?:['’]s)?"
    r"\s*\([^)]+\)"
)
_SENTINEL_FMT = "\x00S149_{}\x00"
_SENTINEL_PAT = re.compile(r"\x00S149_(\d+)\x00")


def stash_protected(text: str) -> tuple[str, list[str]]:
    """Pre-stash every Hebrew-head + source-echo parenthetical so the
    modernization rules cannot touch their interiors.

    Returns ``(stashed_text, stash_list)`` where ``stash_list[i]`` is the
    original substring replaced by ``\\x00S149_i\\x00``."""
    stash: list[str] = []

    def _sub(m: re.Match) -> str:
        i = len(stash)
        stash.append(m.group(0))
        return _SENTINEL_FMT.format(i)

    return _PROTECTED_PAREN_PAT.sub(_sub, text), stash


def unstash(text: str, stash: list[str]) -> str:
    """Restore stashed substrings."""
    return _SENTINEL_PAT.sub(lambda m: stash[int(m.group(1))], text)


# --------------------------------------------------------------------------
# Modernization patterns (adapted from
# restoration-pipeline/_reference_modernize_from_apocrypha.py)
# --------------------------------------------------------------------------
# Order matters: longest / most-specific matches first so we don't strip
# context off shorter patterns.

# Pair of (regex, replacement). Each entry is anchored on \b ... \b so
# we never touch the middle of a name or compound token.

# 1. Pronoun + verb-form pairs (highest priority — these set the
#    surrounding context for everything else).
PRONOUN_VERB_PAIRS: list[tuple[str, str]] = [
    # "beseech thee" idiom
    (r"\bbeseech thee\b",   "beseech you"),
    (r"\bBeseech thee\b",   "Beseech you"),
    # thou + verb pairs
    (r"\bthou art\b",       "you are"),
    (r"\bThou art\b",       "You are"),
    (r"\bthou wast\b",      "you were"),
    (r"\bThou wast\b",      "You were"),
    (r"\bthou wert\b",      "you were"),
    (r"\bThou wert\b",      "You were"),
    (r"\bthou hast\b",      "you have"),
    (r"\bThou hast\b",      "You have"),
    (r"\bthou hadst\b",     "you had"),
    (r"\bThou hadst\b",     "You had"),
    (r"\bthou shalt\b",     "you shall"),
    (r"\bThou shalt\b",     "You shall"),
    (r"\bthou shouldst\b",  "you should"),
    (r"\bThou shouldst\b",  "You should"),
    (r"\bthou shouldest\b", "you should"),
    (r"\bThou shouldest\b", "You should"),
    (r"\bthou wilt\b",      "you will"),
    (r"\bThou wilt\b",      "You will"),
    (r"\bthou wouldst\b",   "you would"),
    (r"\bThou wouldst\b",   "You would"),
    (r"\bthou wouldest\b",  "you would"),
    (r"\bThou wouldest\b",  "You would"),
    (r"\bthou mayest\b",    "you may"),
    (r"\bThou mayest\b",    "You may"),
    (r"\bthou mayst\b",     "you may"),
    (r"\bThou mayst\b",     "You may"),
    (r"\bthou mightest\b",  "you might"),
    (r"\bThou mightest\b",  "You might"),
    (r"\bthou mightst\b",   "you might"),
    (r"\bThou mightst\b",   "You might"),
    (r"\bthou canst\b",     "you can"),
    (r"\bThou canst\b",     "You can"),
    (r"\bthou couldst\b",   "you could"),
    (r"\bThou couldst\b",   "You could"),
    (r"\bthou couldest\b",  "you could"),
    (r"\bThou couldest\b",  "You could"),
    (r"\bthou doest\b",     "you do"),
    (r"\bThou doest\b",     "You do"),
    (r"\bthou dost\b",      "you do"),
    (r"\bThou dost\b",      "You do"),
    (r"\bthou didst\b",     "you did"),
    (r"\bThou didst\b",     "You did"),
    (r"\bthou knowest\b",   "you know"),
    (r"\bThou knowest\b",   "You know"),
    (r"\bthou seest\b",     "you see"),
    (r"\bThou seest\b",     "You see"),
    (r"\bthou sayest\b",    "you say"),
    (r"\bThou sayest\b",    "You say"),
    (r"\bthou hearest\b",   "you hear"),
    (r"\bThou hearest\b",   "You hear"),
    (r"\bthou understandest\b", "you understand"),
    (r"\bThou understandest\b", "You understand"),
    (r"\bthou speakest\b",  "you speak"),
    (r"\bThou speakest\b",  "You speak"),
    (r"\bthou askest\b",    "you ask"),
    (r"\bThou askest\b",    "You ask"),
    (r"\bthou givest\b",    "you give"),
    (r"\bThou givest\b",    "You give"),
    (r"\bthou takest\b",    "you take"),
    (r"\bThou takest\b",    "You take"),
    (r"\bthou comest\b",    "you come"),
    (r"\bThou comest\b",    "You come"),
    (r"\bthou goest\b",     "you go"),
    (r"\bThou goest\b",     "You go"),
    (r"\bthou bringest\b",  "you bring"),
    (r"\bThou bringest\b",  "You bring"),
    (r"\bthou rememberest\b", "you remember"),
    (r"\bThou rememberest\b", "You remember"),
    (r"\bthou settest\b",   "you set"),
    (r"\bThou settest\b",   "You set"),
    # Pronoun base forms (after the pairs so the longer forms win first)
    (r"\bthou\b",           "you"),
    (r"\bThou\b",           "You"),
    (r"\bthee\b",           "you"),
    (r"\bThee\b",           "You"),
    (r"\bthy\b",            "your"),
    (r"\bThy\b",            "Your"),
    (r"\bye\b",             "you"),
    (r"\bYe\b",             "You"),
]

# Thine — predicate uses keep "yours"; attributive-before-vowel becomes "your".
THINE_PREDICATE = [
    (r"\bthine (is|was|are|were|will|shall|may|might|can|could|hath|has|had)\b", r"yours \1"),
    (r"\bThine (is|was|are|were|will|shall|may|might|can|could|hath|has|had)\b", r"Yours \1"),
]
THINE_BEFORE_VOWEL_OR_H = [
    # KJV often used "thine" before vowels and silent-h words ("thine hand",
    # "thine eyes", "thine heart"). Modern English uses "your" in all
    # attributive positions; the predicate use of "thine" is preserved as
    # "yours" via the THINE_PREDICATE pass above. Anything else falls through
    # to "your" via the generic THINE_FALLTHROUGH below.
    (r"\bthine ([aeiouhAEIOUH])", r"your \1"),
    (r"\bThine ([aeiouhAEIOUH])", r"Your \1"),
]
THINE_OWN = [
    (r"\bthine own\b", "your own"),
    (r"\bThine own\b", "Your own"),
]
THINE_FALLTHROUGH = [
    # Any remaining standalone "thine" — almost always predicate or
    # adverbial. KJV is consistent enough that THINE_PREDICATE + THINE_OWN +
    # THINE_BEFORE_VOWEL_OR_H clear nearly every case; fallthrough is "yours"
    # (the standalone modern equivalent).
    (r"\bthine\b", "yours"),
    (r"\bThine\b", "Yours"),
]

# "mine X" → "my X" attributive (KJV's mine-before-vowel-or-h
# phonological hangover). Predicate "mine" (e.g., "the kingdom is mine")
# left alone.
MINE_ATTRIBUTIVE = [
    (r"\bmine own\b", "my own"),
    (r"\bMine own\b", "My own"),
    # "mine hand", "mine eyes", "mine heart", "mine iniquities", "mine adversary"
    # — modern English uses "my" universally for attributive position.
    (r"\bmine ([a-zA-Z])", r"my \1"),
    (r"\bMine ([a-zA-Z])", r"My \1"),
]

# Auxiliary / linking verbs in 2nd-person archaic form.
AUX_VERBS = [
    (r"\bhast\b",   "have"),
    (r"\bHast\b",   "Have"),
    (r"\bhadst\b",  "had"),
    (r"\bHadst\b",  "Had"),
    (r"\bwast\b",   "were"),
    (r"\bWast\b",   "Were"),
    (r"\bwert\b",   "were"),
    (r"\bWert\b",   "Were"),
    (r"\bshalt\b",  "shall"),
    (r"\bShalt\b",  "Shall"),
    (r"\bshouldst\b",  "should"),
    (r"\bShouldst\b",  "Should"),
    (r"\bshouldest\b", "should"),
    (r"\bShouldest\b", "Should"),
    (r"\bwouldst\b",   "would"),
    (r"\bWouldst\b",   "Would"),
    (r"\bwouldest\b",  "would"),
    (r"\bWouldest\b",  "Would"),
    (r"\bwilt\b",   "will"),
    (r"\bWilt\b",   "Will"),
    (r"\bmayst\b",  "may"),
    (r"\bMayst\b",  "May"),
    (r"\bmayest\b", "may"),
    (r"\bMayest\b", "May"),
    (r"\bmightst\b",  "might"),
    (r"\bMightst\b",  "Might"),
    (r"\bmightest\b", "might"),
    (r"\bMightest\b", "Might"),
    (r"\bcanst\b",   "can"),
    (r"\bCanst\b",   "Can"),
    (r"\bcouldst\b", "could"),
    (r"\bCouldst\b", "Could"),
    (r"\bcouldest\b", "could"),
    (r"\bCouldest\b", "Could"),
    (r"\bdidst\b",  "did"),
    (r"\bDidst\b",  "Did"),
    (r"\bdost\b",   "do"),
    (r"\bDost\b",   "Do"),
]

# "art" — DELIBERATELY NOT MODERNIZED.
#
# Voice-gate finding (S149 spot-check, Matt 6:9 / the Lord's Prayer):
# "Our Father which art in heaven" → "Our Father which are in heaven"
# is grammatically broken in modern English. The KJV's "which art"
# construction binds a 3rd-person noun ("Father") to a 2nd-person verb
# form ("art"), which is fine in archaic English (which can take 2nd-
# person verbs) but wrong in modern English. The natural modernization
# would be "Our Father, who is in heaven" — but that requires
# changing both the relative pronoun ("which" → "who") and the verb
# (3rd-person singular), and produces a register-shift the framework's
# voice gate does not authorize.
#
# Yoshi's S149 scope explicitly listed: thou/thee/thy/thine; ye;
# hast/wast/wert/dost/didst/shalt/shouldst. "art" was NOT in the list.
# The "thou art" case is already handled by the PRONOUN_VERB_PAIRS
# block above ("thou art" → "you are", grammatical). The remaining
# "art" occurrences (~36 verses across the canon) carry the
# 3rd-person-noun + 2nd-person-verb construction whose elevated
# register the framework preserves. Leaving them intact.
#
# S573 (Dec 3 2026): the rule the live text actually carries, written back here.
# The server reads "are" for every verbal "art" ("Where are you?", "you,
# Yahuah (LORD), are our father") and keeps "art" in two kinds of place only:
#   * "Our Father which art in heaven" (Matthew 6:9, Luke 11:2), kept as above;
#   * "art" the NOUN, which is not a verb at all: "after the art of the
#     apothecary" (Exodus 30:25, 30:35), "the apothecaries’ art"
#     (2 Chronicles 16:14), "graven by art and man’s device" (Acts 17:29).
# Without this rule a rebuild from canon.json put "art" back in 173 verses.
ART_AFTER_2P_CONTEXT: list[tuple[str, str]] = [
    (r"(?<!\bthe )(?<!\bby )(?<!apothecaries’ )(?<!apothecaries' )\bart\b(?! in heaven\b)", "are"),
    (r"\bArt\b", "Are"),
]

# -eth and -est verb endings. The reference apocrypha modernizer carries
# the canonical list (~160 entries); we reuse it verbatim because the
# patterns are word-boundaried and case-preserved, and they apply
# identically to canon English. Anything not in the explicit list falls
# through unchanged (the generic -eth catch-all is deliberately disabled
# to avoid false positives on names ending in -eth like Japheth, Sheth,
# Magdaleneth-of-... etc.).
VERB_ENDINGS = [
    # high-frequency
    (r"\bhath\b",   "has"),
    (r"\bHath\b",   "Has"),
    (r"\bdoth\b",   "does"),
    (r"\bDoth\b",   "Does"),
    (r"\bsaith\b",  "says"),
    (r"\bSaith\b",  "Says"),
    (r"\bcometh\b", "comes"),
    (r"\bCometh\b", "Comes"),
    (r"\bcommeth\b", "comes"),
    (r"\bCommeth\b", "Comes"),
    (r"\bgoeth\b",  "goes"),
    (r"\bGoeth\b",  "Goes"),
    (r"\bmaketh\b", "makes"),
    (r"\bMaketh\b", "Makes"),
    (r"\btaketh\b", "takes"),
    (r"\bTaketh\b", "Takes"),
    (r"\bgiveth\b", "gives"),
    (r"\bGiveth\b", "Gives"),
    (r"\bspeaketh\b", "speaks"),
    (r"\bSpeaketh\b", "Speaks"),
    # action / state
    (r"\brunneth\b",   "runs"),
    (r"\bRunneth\b",   "Runs"),
    (r"\bwalketh\b",   "walks"),
    (r"\bWalketh\b",   "Walks"),
    (r"\btalketh\b",   "talks"),
    (r"\bTalketh\b",   "Talks"),
    (r"\bworketh\b",   "works"),
    (r"\bWorketh\b",   "Works"),
    (r"\bturneth\b",   "turns"),
    (r"\bTurneth\b",   "Turns"),
    (r"\breturneth\b", "returns"),
    (r"\bReturneth\b", "Returns"),
    (r"\bappeareth\b", "appears"),
    (r"\bAppeareth\b", "Appears"),
    (r"\bbeareth\b",   "bears"),
    (r"\bBeareth\b",   "Bears"),
    (r"\bbringeth\b",  "brings"),
    (r"\bBringeth\b",  "Brings"),
    (r"\bteacheth\b",  "teaches"),
    (r"\bTeacheth\b",  "Teaches"),
    (r"\bpreacheth\b", "preaches"),
    (r"\bPreacheth\b", "Preaches"),
    (r"\bjudgeth\b",   "judges"),
    (r"\bJudgeth\b",   "Judges"),
    (r"\bdriveth\b",   "drives"),
    (r"\bDriveth\b",   "Drives"),
    (r"\bdwelleth\b",  "dwells"),
    (r"\bDwelleth\b",  "Dwells"),
    (r"\bsitteth\b",   "sits"),
    (r"\bSitteth\b",   "Sits"),
    (r"\bstandeth\b",  "stands"),
    (r"\bStandeth\b",  "Stands"),
    (r"\briseth\b",    "rises"),
    (r"\bRiseth\b",    "Rises"),
    (r"\barriveth\b",  "arrives"),
    (r"\bArriveth\b",  "Arrives"),
    (r"\bsetteth\b",   "sets"),
    (r"\bSetteth\b",   "Sets"),
    (r"\bcalleth\b",   "calls"),
    (r"\bCalleth\b",   "Calls"),
    (r"\banswereth\b", "answers"),
    (r"\bAnswereth\b", "Answers"),
    (r"\bcrieth\b",    "cries"),
    (r"\bCrieth\b",    "Cries"),
    (r"\bweepeth\b",   "weeps"),
    (r"\bWeepeth\b",   "Weeps"),
    (r"\bloveth\b",    "loves"),
    (r"\bLoveth\b",    "Loves"),
    (r"\bhateth\b",    "hates"),
    (r"\bHateth\b",    "Hates"),
    (r"\bfeareth\b",   "fears"),
    (r"\bFeareth\b",   "Fears"),
    (r"\bbelieveth\b", "believes"),
    (r"\bBelieveth\b", "Believes"),
    (r"\btrusteth\b",  "trusts"),
    (r"\bTrusteth\b",  "Trusts"),
    (r"\bsendeth\b",   "sends"),
    (r"\bSendeth\b",   "Sends"),
    (r"\bcommandeth\b", "commands"),
    (r"\bCommandeth\b", "Commands"),
    (r"\bblesseth\b",  "blesses"),
    (r"\bBlesseth\b",  "Blesses"),
    (r"\bcurseth\b",   "curses"),
    (r"\bCurseth\b",   "Curses"),
    (r"\bdesireth\b",  "desires"),
    (r"\bDesireth\b",  "Desires"),
    (r"\brequireth\b", "requires"),
    (r"\bRequireth\b", "Requires"),
    (r"\brejoiceth\b", "rejoices"),
    (r"\bRejoiceth\b", "Rejoices"),
    (r"\boffereth\b",  "offers"),
    (r"\bOffereth\b",  "Offers"),
    (r"\breceiveth\b", "receives"),
    (r"\bReceiveth\b", "Receives"),
    (r"\bgathereth\b", "gathers"),
    (r"\bGathereth\b", "Gathers"),
    (r"\bscattereth\b", "scatters"),
    (r"\bScattereth\b", "Scatters"),
    (r"\bdeparteth\b", "departs"),
    (r"\bDeparteth\b", "Departs"),
    (r"\bremaineth\b", "remains"),
    (r"\bRemaineth\b", "Remains"),
    (r"\bcontinueth\b", "continues"),
    (r"\bContinueth\b", "Continues"),
    (r"\bgroweth\b",   "grows"),
    (r"\bGroweth\b",   "Grows"),
    (r"\bbeholdeth\b", "beholds"),
    (r"\bBeholdeth\b", "Beholds"),
    (r"\bvexeth\b",    "vexes"),
    (r"\bVexeth\b",    "Vexes"),
    (r"\bmoveth\b",    "moves"),
    (r"\bMoveth\b",    "Moves"),
    (r"\bliveth\b",    "lives"),
    (r"\bLiveth\b",    "Lives"),
    (r"\bdieth\b",     "dies"),
    (r"\bDieth\b",     "Dies"),
    (r"\beateth\b",    "eats"),
    (r"\bEateth\b",    "Eats"),
    (r"\bdrinketh\b",  "drinks"),
    (r"\bDrinketh\b",  "Drinks"),
    (r"\bsleepeth\b",  "sleeps"),
    (r"\bSleepeth\b",  "Sleeps"),
    (r"\bawaketh\b",   "awakes"),
    (r"\bAwaketh\b",   "Awakes"),
    (r"\bsuffereth\b", "suffers"),
    (r"\bSuffereth\b", "Suffers"),
    (r"\bprovideth\b", "provides"),
    (r"\bProvideth\b", "Provides"),
    (r"\bdivideth\b",  "divides"),
    (r"\bDivideth\b",  "Divides"),
    (r"\bsatisfieth\b", "satisfies"),
    (r"\bSatisfieth\b", "Satisfies"),
    (r"\bjustifieth\b", "justifies"),
    (r"\bJustifieth\b", "Justifies"),
    (r"\bmagnifieth\b", "magnifies"),
    (r"\bMagnifieth\b", "Magnifies"),
    (r"\bmocketh\b",   "mocks"),
    (r"\bMocketh\b",   "Mocks"),
    (r"\bspoileth\b",  "spoils"),
    (r"\bSpoileth\b",  "Spoils"),
    (r"\bdestroyeth\b", "destroys"),
    (r"\bDestroyeth\b", "Destroys"),
    (r"\bsaveth\b",    "saves"),
    (r"\bSaveth\b",    "Saves"),
    (r"\bdelivereth\b", "delivers"),
    (r"\bDelivereth\b", "Delivers"),
    (r"\bpunisheth\b", "punishes"),
    (r"\bPunisheth\b", "Punishes"),
    (r"\bproveth\b",   "proves"),
    (r"\bProveth\b",   "Proves"),
    (r"\bdiscovereth\b", "discovers"),
    (r"\bDiscovereth\b", "Discovers"),
    (r"\boppresseth\b", "oppresses"),
    (r"\bOppresseth\b", "Oppresses"),
    (r"\bquencheth\b", "quenches"),
    (r"\bQuencheth\b", "Quenches"),
    (r"\bperisheth\b", "perishes"),
    (r"\bPerisheth\b", "Perishes"),
    (r"\bperformeth\b", "performs"),
    (r"\bPerformeth\b", "Performs"),
    (r"\bnourisheth\b", "nourishes"),
    (r"\bNourisheth\b", "Nourishes"),
    (r"\bbreaketh\b",  "breaks"),
    (r"\bBreaketh\b",  "Breaks"),
    (r"\bsmiteth\b",   "smites"),
    (r"\bSmiteth\b",   "Smites"),
    (r"\bdraweth\b",   "draws"),
    (r"\bDraweth\b",   "Draws"),
    (r"\bweareth\b",   "wears"),
    (r"\bWeareth\b",   "Wears"),
    (r"\bbindeth\b",   "binds"),
    (r"\bBindeth\b",   "Binds"),
    (r"\bopeneth\b",   "opens"),
    (r"\bOpeneth\b",   "Opens"),
    (r"\bshutteth\b",  "shuts"),
    (r"\bShutteth\b",  "Shuts"),
    (r"\bcleanseth\b", "cleanses"),
    (r"\bCleanseth\b", "Cleanses"),
    (r"\bdefileth\b",  "defiles"),
    (r"\bDefileth\b",  "Defiles"),
    (r"\bbeginneth\b", "begins"),
    (r"\bBeginneth\b", "Begins"),
    (r"\bendeth\b",    "ends"),
    (r"\bEndeth\b",    "Ends"),
    (r"\bfaileth\b",   "fails"),
    (r"\bFaileth\b",   "Fails"),
    (r"\bjoineth\b",   "joins"),
    (r"\bJoineth\b",   "Joins"),
    (r"\baboundeth\b", "abounds"),
    (r"\bAboundeth\b", "Abounds"),
    (r"\bissueth\b",   "issues"),
    (r"\bIssueth\b",   "Issues"),
    (r"\benvieth\b",   "envies"),
    (r"\bEnvieth\b",   "Envies"),
    (r"\bsoweth\b",    "sows"),
    (r"\bSoweth\b",    "Sows"),
    (r"\breapeth\b",   "reaps"),
    (r"\bReapeth\b",   "Reaps"),
    (r"\bplougheth\b", "plows"),
    (r"\bPlougheth\b", "Plows"),
    (r"\bdoubleth\b",  "doubles"),
    (r"\bDoubleth\b",  "Doubles"),
    (r"\bpierceth\b",  "pierces"),
    (r"\bPierceth\b",  "Pierces"),
    (r"\bteareth\b",   "tears"),
    (r"\bTeareth\b",   "Tears"),
    (r"\bfalleth\b",   "falls"),
    (r"\bFalleth\b",   "Falls"),
    (r"\btrembleth\b", "trembles"),
    (r"\bTrembleth\b", "Trembles"),
    (r"\bsnareth\b",   "snares"),
    (r"\bSnareth\b",   "Snares"),
    (r"\bcatcheth\b",  "catches"),
    (r"\bCatcheth\b",  "Catches"),
    (r"\bclotheth\b",  "clothes"),
    (r"\bClotheth\b",  "Clothes"),
    (r"\bunderstandeth\b", "understands"),
    (r"\bUnderstandeth\b", "Understands"),
    (r"\bpraiseth\b",  "praises"),
    (r"\bPraiseth\b",  "Praises"),
    (r"\bpreserveth\b", "preserves"),
    (r"\bPreserveth\b", "Preserves"),
    (r"\binstructeth\b", "instructs"),
    (r"\bInstructeth\b", "Instructs"),
    (r"\bcorrecteth\b", "corrects"),
    (r"\bCorrecteth\b", "Corrects"),
    (r"\bchasteneth\b", "chastens"),
    (r"\bChasteneth\b", "Chastens"),
    (r"\binheriteth\b", "inherits"),
    (r"\bInheriteth\b", "Inherits"),
    (r"\bgaineth\b",   "gains"),
    (r"\bGaineth\b",   "Gains"),
    (r"\bloseth\b",    "loses"),
    (r"\bLoseth\b",    "Loses"),
    (r"\bfindeth\b",   "finds"),
    (r"\bFindeth\b",   "Finds"),
    (r"\bseeketh\b",   "seeks"),
    (r"\bSeeketh\b",   "Seeks"),
    (r"\bknocketh\b",  "knocks"),
    (r"\bKnocketh\b",  "Knocks"),
    (r"\boweth\b",     "owes"),
    (r"\bOweth\b",     "Owes"),
    (r"\bowneth\b",    "owns"),
    (r"\bOwneth\b",    "Owns"),
    (r"\bhelpeth\b",   "helps"),
    (r"\bHelpeth\b",   "Helps"),
    (r"\bhopeth\b",    "hopes"),
    (r"\bHopeth\b",    "Hopes"),
    (r"\bgrieveth\b",  "grieves"),
    (r"\bGrieveth\b",  "Grieves"),
    (r"\bestablisheth\b", "establishes"),
    (r"\bEstablisheth\b", "Establishes"),
    # Additional -eth verbs surfaced by the S149 canon residual scan.
    # Apocrypha reference modernizer didn't carry these because the
    # canon corpus is larger / different in vocabulary.
    (r"\bknoweth\b",   "knows"),
    (r"\bKnoweth\b",   "Knows"),
    (r"\bdoeth\b",     "does"),
    (r"\bDoeth\b",     "Does"),
    (r"\blieth\b",     "lies"),
    (r"\bLieth\b",     "Lies"),
    (r"\bendureth\b",  "endures"),
    (r"\bEndureth\b",  "Endures"),
    (r"\bseeth\b",     "sees"),
    (r"\bSeeth\b",     "Sees"),
    (r"\bheareth\b",   "hears"),
    (r"\bHeareth\b",   "Hears"),
    (r"\bkeepeth\b",   "keeps"),
    (r"\bKeepeth\b",   "Keeps"),
    (r"\btoucheth\b",  "touches"),
    (r"\bToucheth\b",  "Touches"),
    (r"\bpasseth\b",   "passes"),
    (r"\bPasseth\b",   "Passes"),
    (r"\blooketh\b",   "looks"),
    (r"\bLooketh\b",   "Looks"),
    (r"\bcauseth\b",   "causes"),
    (r"\bCauseth\b",   "Causes"),
    (r"\bputteth\b",   "puts"),
    (r"\bPutteth\b",   "Puts"),
    (r"\babideth\b",   "abides"),
    (r"\bAbideth\b",   "Abides"),
    (r"\bcovereth\b",  "covers"),
    (r"\bCovereth\b",  "Covers"),
    (r"\bseemeth\b",   "seems"),
    (r"\bSeemeth\b",   "Seems"),
    (r"\bkilleth\b",   "kills"),
    (r"\bKilleth\b",   "Kills"),
    (r"\bsinneth\b",   "sins"),
    (r"\bSinneth\b",   "Sins"),
    (r"\bsheweth\b",   "shows"),
    (r"\bSheweth\b",   "Shows"),
    (r"\bentereth\b",  "enters"),
    (r"\bEntereth\b",  "Enters"),
    (r"\bbelongeth\b", "belongs"),
    (r"\bBelongeth\b", "Belongs"),
    (r"\bcommitteth\b", "commits"),
    (r"\bCommitteth\b", "Commits"),
    (r"\bdespiseth\b", "despises"),
    (r"\bDespiseth\b", "Despises"),
    (r"\bburneth\b",   "burns"),
    (r"\bBurneth\b",   "Burns"),
    (r"\blayeth\b",    "lays"),
    (r"\bLayeth\b",    "Lays"),
    (r"\bhideth\b",    "hides"),
    (r"\bHideth\b",    "Hides"),
    (r"\bcasteth\b",   "casts"),
    (r"\bCasteth\b",   "Casts"),
    (r"\bsojourneth\b", "sojourns"),
    (r"\bSojourneth\b", "Sojourns"),
    (r"\bregardeth\b", "regards"),
    (r"\bRegardeth\b", "Regards"),
    (r"\bfolloweth\b", "follows"),
    (r"\bFolloweth\b", "Follows"),
    (r"\bincreaseth\b", "increases"),
    (r"\bIncreaseth\b", "Increases"),
    (r"\bbecometh\b",  "becomes"),
    (r"\bBecometh\b",  "Becomes"),
    (r"\bcreepeth\b",  "creeps"),
    (r"\bCreepeth\b",  "Creeps"),
    (r"\bspreadeth\b", "spreads"),
    (r"\bSpreadeth\b", "Spreads"),
    (r"\breacheth\b",  "reaches"),
    (r"\bReacheth\b",  "Reaches"),
    (r"\bdealeth\b",   "deals"),
    (r"\bDealeth\b",   "Deals"),
    (r"\bbeggeth\b",   "begs"),
    (r"\bBeggeth\b",   "Begs"),
    (r"\bblameth\b",   "blames"),
    (r"\bBlameth\b",   "Blames"),
    (r"\bclimbeth\b",  "climbs"),
    (r"\bClimbeth\b",  "Climbs"),
    (r"\bdresseth\b",  "dresses"),
    (r"\bDresseth\b",  "Dresses"),
    (r"\bbloweth\b",   "blows"),
    (r"\bBloweth\b",   "Blows"),
    (r"\bgleaneth\b",  "gleans"),
    (r"\bGleaneth\b",  "Gleans"),
    (r"\brendereth\b", "renders"),
    (r"\bRendereth\b", "Renders"),
    (r"\bobserveth\b", "observes"),
    (r"\bObserveth\b", "Observes"),
    (r"\bservereth\b", "severs"),
    (r"\bSevereth\b",  "Severs"),
    (r"\brefraineth\b", "refrains"),
    (r"\bRefraineth\b", "Refrains"),
    (r"\bovercometh\b", "overcomes"),
    (r"\bOvercometh\b", "Overcomes"),
    (r"\bobtaineth\b", "obtains"),
    (r"\bObtaineth\b", "Obtains"),
    (r"\bdiggeth\b",   "digs"),
    (r"\bDiggeth\b",   "Digs"),
    (r"\bbeheadeth\b", "beheads"),
    (r"\bBeheadeth\b", "Beheads"),
    (r"\bvaunteth\b",  "vaunts"),
    (r"\bVaunteth\b",  "Vaunts"),
    (r"\bvanisheth\b", "vanishes"),
    (r"\bVanisheth\b", "Vanishes"),
    (r"\buttereth\b",  "utters"),
    (r"\bUttereth\b",  "Utters"),
    (r"\brideth\b",    "rides"),
    (r"\bRideth\b",    "Rides"),
    (r"\bwithdraweth\b", "withdraws"),
    (r"\bWithdraweth\b", "Withdraws"),
    (r"\bbiteth\b",    "bites"),
    (r"\bBiteth\b",    "Bites"),
    (r"\boppresseth\b", "oppresses"),
    (r"\bappointeth\b", "appoints"),
    (r"\bAppointeth\b", "Appoints"),
    (r"\bteachest\b",  "teach"),
    (r"\bTeachest\b",  "Teach"),
    (r"\bdesireth\b",  "desires"),
    (r"\bDesireth\b",  "Desires"),

    # 2nd-person -est endings (less common but they appear)
    (r"\bknowest\b",   "know"),
    (r"\bKnowest\b",   "Know"),
    (r"\bseest\b",     "see"),
    (r"\bSeest\b",     "See"),
    (r"\bsayest\b",    "say"),
    (r"\bSayest\b",    "Say"),
    (r"\bhearest\b",   "hear"),
    (r"\bHearest\b",   "Hear"),
    (r"\bspeakest\b",  "speak"),
    (r"\bSpeakest\b",  "Speak"),
    (r"\bdoest\b",     "do"),
    (r"\bDoest\b",     "Do"),
    (r"\bunderstandest\b", "understand"),
    (r"\bUnderstandest\b", "Understand"),
    (r"\baskest\b",    "ask"),
    (r"\bAskest\b",    "Ask"),
    (r"\bgivest\b",    "give"),
    (r"\bGivest\b",    "Give"),
    (r"\btakest\b",    "take"),
    (r"\bTakest\b",    "Take"),
    (r"\bcomest\b",    "come"),
    (r"\bComest\b",    "Come"),
    (r"\bgoest\b",     "go"),
    (r"\bGoest\b",     "Go"),
    (r"\bbringest\b",  "bring"),
    (r"\bBringest\b",  "Bring"),
    (r"\brememberest\b", "remember"),
    (r"\bRememberest\b", "Remember"),
    (r"\bsettest\b",   "set"),
    (r"\bSettest\b",   "Set"),

    # Additional -est verbs surfaced by the S149 canon residual scan.
    # Irregular -est past tenses (gave/saw/came/etc. + -st).
    (r"\bgavest\b",    "gave"),
    (r"\bGavest\b",    "Gave"),
    (r"\bcamest\b",    "came"),
    (r"\bCamest\b",    "Came"),
    (r"\bmakest\b",    "make"),
    (r"\bMakest\b",    "Make"),
    (r"\bsawest\b",    "saw"),
    (r"\bSawest\b",    "Saw"),
    (r"\bdwellest\b",  "dwell"),
    (r"\bDwellest\b",  "Dwell"),
    (r"\bwentest\b",   "went"),
    (r"\bWentest\b",   "Went"),
    (r"\bbroughtest\b", "brought"),
    (r"\bBroughtest\b", "Brought"),
    (r"\bheardest\b",  "heard"),
    (r"\bHeardest\b",  "Heard"),
    (r"\blovest\b",    "love"),
    (r"\bLovest\b",    "Love"),
    (r"\bknewest\b",   "knew"),
    (r"\bKnewest\b",   "Knew"),
    (r"\bspakest\b",   "spoke"),
    (r"\bSpakest\b",   "Spoke"),
    (r"\bmadest\b",    "made"),
    (r"\bMadest\b",    "Made"),
    (r"\bseekest\b",   "seek"),
    (r"\bSeekest\b",   "Seek"),
    (r"\bjudgest\b",   "judge"),
    (r"\bJudgest\b",   "Judge"),
    (r"\bsittest\b",   "sit"),
    (r"\bSittest\b",   "Sit"),
    (r"\bputtest\b",   "put"),
    (r"\bPuttest\b",   "Put"),
    (r"\bwalkest\b",   "walk"),
    (r"\bWalkest\b",   "Walk"),
    (r"\bstandest\b",  "stand"),
    (r"\bStandest\b",  "Stand"),
    (r"\bsendest\b",   "send"),
    (r"\bSendest\b",   "Send"),
    (r"\bgrievest\b",  "grieve"),
    (r"\bGrievest\b",  "Grieve"),
    (r"\bcalledst\b",  "called"),
    (r"\bCalledst\b",  "Called"),
    (r"\bwroughtest\b", "wrought"),
    (r"\bWroughtest\b", "Wrought"),
    (r"\beatest\b",    "eat"),
    (r"\bEatest\b",    "Eat"),
    (r"\bdrinkest\b",  "drink"),
    (r"\bDrinkest\b",  "Drink"),
    (r"\bdeliveredst\b", "delivered"),
    (r"\bDeliveredst\b", "Delivered"),
    (r"\bcastest\b",   "cast"),
    (r"\bCastest\b",   "Cast"),
    (r"\bsmotest\b",   "struck"),
    (r"\bSmotest\b",   "Struck"),
    (r"\bsworest\b",   "swore"),
    (r"\bSworest\b",   "Swore"),
    (r"\bremovest\b",  "remove"),
    (r"\bRemovest\b",  "Remove"),
    (r"\bsavedst\b",   "saved"),
    (r"\bSavedst\b",   "Saved"),
    (r"\bcursedst\b",  "cursed"),
    (r"\bCursedst\b",  "Cursed"),
    (r"\bvisitest\b",  "visit"),
    (r"\bVisitest\b",  "Visit"),
    (r"\bbeholdest\b", "behold"),
    (r"\bBeholdest\b", "Behold"),
    (r"\brebukest\b",  "rebuke"),
    (r"\bRebukest\b",  "Rebuke"),
    (r"\bturnest\b",   "turn"),
    (r"\bTurnest\b",   "Turn"),
    (r"\bregardest\b", "regard"),
    (r"\bRegardest\b", "Regard"),
    (r"\bhonorest\b",  "honor"),
    (r"\bHonorest\b",  "Honor"),
    (r"\brequirest\b", "require"),
    (r"\bRequirest\b", "Require"),
    (r"\bprovest\b",   "prove"),
    (r"\bProvest\b",   "Prove"),
    (r"\bsatest\b",    "sat"),
    (r"\bSatest\b",    "Sat"),
    (r"\bbearest\b",   "bear"),
    (r"\bBearest\b",   "Bear"),
    (r"\bappearest\b", "appear"),
    (r"\bAppearest\b", "Appear"),
    (r"\bcausest\b",   "cause"),
    (r"\bCausest\b",   "Cause"),
    (r"\breignest\b",  "reign"),
    (r"\bReignest\b",  "Reign"),
    (r"\bbelievest\b", "believe"),
    (r"\bBelievest\b", "Believe"),
    (r"\bproceedest\b", "proceed"),
    (r"\bProceedest\b", "Proceed"),
    (r"\benlargest\b", "enlarge"),
    (r"\bEnlargest\b", "Enlarge"),
    (r"\bsearchest\b", "search"),
    (r"\bSearchest\b", "Search"),
    (r"\bfindest\b",   "find"),
    (r"\bFindest\b",   "Find"),
    (r"\breturnest\b", "return"),
    (r"\bReturnest\b", "Return"),
    (r"\boffendest\b", "offend"),
    (r"\bOffendest\b", "Offend"),

    # Additional -eth verbs surfaced by the second residual scan.
    (r"\bleadeth\b",   "leads"),
    (r"\bLeadeth\b",   "Leads"),
    (r"\bruleth\b",    "rules"),
    (r"\bRuleth\b",    "Rules"),
    (r"\bdelighteth\b", "delights"),
    (r"\bDelighteth\b", "Delights"),
    (r"\bcleaveth\b",  "cleaves"),
    (r"\bCleaveth\b",  "Cleaves"),
    (r"\breigneth\b",  "reigns"),
    (r"\bReigneth\b",  "Reigns"),
    (r"\bfloweth\b",   "flows"),
    (r"\bFloweth\b",   "Flows"),
    (r"\bproceedeth\b", "proceeds"),
    (r"\bProceedeth\b", "Proceeds"),
    (r"\basketh\b",    "asks"),
    (r"\bAsketh\b",    "Asks"),
    (r"\bsweareth\b",  "swears"),
    (r"\bSweareth\b",  "Swears"),
    (r"\bmourneth\b",  "mourns"),
    (r"\bMourneth\b",  "Mourns"),
    (r"\bariseth\b",   "arises"),
    (r"\bAriseth\b",   "Arises"),
    (r"\bwaiteth\b",   "waits"),
    (r"\bWaiteth\b",   "Waits"),
    (r"\btreadeth\b",  "treads"),
    (r"\bTreadeth\b",  "Treads"),
    (r"\blifteth\b",   "lifts"),
    (r"\bLifteth\b",   "Lifts"),
    (r"\btroubleth\b", "troubles"),
    (r"\bTroubleth\b", "Troubles"),
    (r"\bdevoureth\b", "devours"),
    (r"\bDevoureth\b", "Devours"),
    (r"\bpoureth\b",   "pours"),
    (r"\bPoureth\b",   "Pours"),
    (r"\bceaseth\b",   "ceases"),
    (r"\bCeaseth\b",   "Ceases"),
    (r"\brefuseth\b",  "refuses"),
    (r"\bRefuseth\b",  "Refuses"),
    (r"\bserveth\b",   "serves"),
    (r"\bServeth\b",   "Serves"),
    (r"\bbuildeth\b",  "builds"),
    (r"\bBuildeth\b",  "Builds"),
    (r"\bgetteth\b",   "gets"),
    (r"\bGetteth\b",   "Gets"),
    (r"\brejoiceth\b", "rejoices"),  # already above; keep idempotent
    (r"\bmingleth\b",  "mingles"),
    (r"\bMingleth\b",  "Mingles"),
    (r"\bdepriveth\b", "deprives"),
    (r"\bDepriveth\b", "Deprives"),
    (r"\bdivideth\b",  "divides"),  # already; idempotent
    (r"\bpartaketh\b", "partakes"),
    (r"\bPartaketh\b", "Partakes"),
    (r"\bdrieth\b",    "dries"),
    (r"\bDrieth\b",    "Dries"),
    (r"\babhorreth\b", "abhors"),
    (r"\bAbhorreth\b", "Abhors"),
    (r"\bconsumeth\b", "consumes"),
    (r"\bConsumeth\b", "Consumes"),
    (r"\bdrowneth\b",  "drowns"),
    (r"\bDrowneth\b",  "Drowns"),
    (r"\benticeth\b",  "entices"),
    (r"\bEnticeth\b",  "Entices"),
    (r"\bavengeth\b",  "avenges"),
    (r"\bAvengeth\b",  "Avenges"),
    (r"\beraseth\b",   "erases"),
    (r"\bEraseth\b",   "Erases"),
    (r"\bbreatheth\b", "breathes"),
    (r"\bBreatheth\b", "Breathes"),
    (r"\bcalleth\b",   "calls"),    # already
    (r"\bswelleth\b",  "swells"),
    (r"\bSwelleth\b",  "Swells"),
    (r"\bquencheth\b", "quenches"), # already
    (r"\bmolesteth\b", "molests"),
    (r"\bMolesteth\b", "Molests"),
    (r"\baccepteth\b", "accepts"),
    (r"\bAccepteth\b", "Accepts"),
    (r"\bdescendeth\b", "descends"),
    (r"\bDescendeth\b", "Descends"),
    (r"\bascendeth\b", "ascends"),
    (r"\bAscendeth\b", "Ascends"),
    (r"\bcontendeth\b", "contends"),
    (r"\bContendeth\b", "Contends"),
    (r"\boffendeth\b", "offends"),
    (r"\bOffendeth\b", "Offends"),
    (r"\bperverteth\b", "perverts"),
    (r"\bPerverteth\b", "Perverts"),
    (r"\bsharpeneth\b", "sharpens"),
    (r"\bSharpeneth\b", "Sharpens"),
    (r"\bquicheth\b",  "quickens"),  # rare
    (r"\bquickeneth\b", "quickens"),
    (r"\bQuickeneth\b", "Quickens"),
    (r"\bpunisheth\b", "punishes"),  # already
    (r"\bjustifyeth\b", "justifies"),  # rare spelling variant

    # Additional -est verbs surfaced by the second residual scan.
    (r"\bhatest\b",      "hate"),
    (r"\bHatest\b",      "Hate"),
    (r"\btrustest\b",    "trust"),
    (r"\bTrustest\b",    "Trust"),
    (r"\bholdest\b",     "hold"),
    (r"\bHoldest\b",     "Hold"),
    (r"\bhidest\b",      "hide"),
    (r"\bHidest\b",      "Hide"),
    (r"\bpersecutest\b", "persecute"),
    (r"\bPersecutest\b", "Persecute"),
    (r"\bliest\b",       "lie"),
    (r"\bLiest\b",       "Lie"),
    (r"\bcriest\b",      "cry"),
    (r"\bCriest\b",      "Cry"),
    (r"\bswarest\b",     "swore"),
    (r"\bSwarest\b",     "Swore"),
    (r"\bbroughtst\b",   "brought"),
    (r"\bBroughtst\b",   "Brought"),
    (r"\bspeakest\b",    "speak"),  # already
    (r"\bcommandedst\b", "commanded"),
    (r"\bCommandedst\b", "Commanded"),
    (r"\bbiddest\b",     "bid"),
    (r"\bBiddest\b",     "Bid"),
    (r"\btellest\b",     "tell"),
    (r"\bTellest\b",     "Tell"),
    (r"\bbringedst\b",   "brought"),
    (r"\bdidst not\b",   "did not"),  # idempotent
    (r"\beatest\b",      "eat"),    # already
    (r"\bdrinkest\b",    "drink"),  # already
    (r"\bhast not\b",  "have not"),       # idempotent safety; rare miss
    (r"\bHast not\b",  "Have not"),

    # Final residual sweep — additional high-frequency -eth verbs.
    (r"\bholdeth\b",      "holds"),
    (r"\bHoldeth\b",      "Holds"),
    (r"\bhasteth\b",      "hastens"),
    (r"\bHasteth\b",      "Hastens"),
    (r"\bshineth\b",      "shines"),
    (r"\bShineth\b",      "Shines"),
    (r"\bexalteth\b",     "exalts"),
    (r"\bExalteth\b",     "Exalts"),
    (r"\bhonoureth\b",    "honours"),   # S573: the text spells "honour" (133 places)
    (r"\bHonoureth\b",    "Honours"),
    (r"\bconsidereth\b",  "considers"),
    (r"\bConsidereth\b",  "Considers"),
    (r"\bcheweth\b",      "chews"),
    (r"\bCheweth\b",      "Chews"),
    (r"\bpursueth\b",     "pursues"),
    (r"\bPursueth\b",     "Pursues"),
    (r"\bfleeth\b",       "flees"),
    (r"\bFleeth\b",       "Flees"),
    (r"\bmeaneth\b",      "means"),
    (r"\bMeaneth\b",      "Means"),
    (r"\bstirreth\b",     "stirs"),
    (r"\bStirreth\b",     "Stirs"),
    (r"\braiseth\b",      "raises"),
    (r"\bRaiseth\b",      "Raises"),
    (r"\bsearcheth\b",    "searches"),
    (r"\bSearcheth\b",    "Searches"),
    (r"\bwithereth\b",    "withers"),
    (r"\bWithereth\b",    "Withers"),
    (r"\bdeviseth\b",     "devises"),
    (r"\bDeviseth\b",     "Devises"),
    (r"\bfeedeth\b",      "feeds"),
    (r"\bFeedeth\b",      "Feeds"),
    (r"\blanguisheth\b",  "languishes"),
    (r"\bLanguisheth\b",  "Languishes"),
    (r"\bbearest\b",      "bear"),  # also covered above; idempotent
    (r"\bavengeth\b",     "avenges"),
    (r"\bclotheth\b",     "clothes"),  # already; idempotent
    (r"\bcleaveth\b",     "cleaves"),  # already; idempotent
    (r"\bsoftens\b",      "softens"),  # idempotent
    (r"\bgrindeth\b",     "grinds"),
    (r"\bGrindeth\b",     "Grinds"),
    (r"\bcompasseth\b",   "compasses"),
    (r"\bCompasseth\b",   "Compasses"),
    (r"\bdivinth\b",      "divines"),  # rare; safety
    (r"\bdivineth\b",     "divines"),
    (r"\bDivineth\b",     "Divines"),
    (r"\bdiscerneth\b",   "discerns"),
    (r"\bDiscerneth\b",   "Discerns"),
    (r"\bbridleth\b",     "bridles"),
    (r"\bBridleth\b",     "Bridles"),
    (r"\bquencheth\b",    "quenches"),  # already; idempotent
    (r"\benricheth\b",    "enriches"),
    (r"\bEnricheth\b",    "Enriches"),
    (r"\bperisheth\b",    "perishes"),  # already; idempotent
    (r"\benlighteneth\b", "enlightens"),
    (r"\bEnlighteneth\b", "Enlightens"),
    (r"\bgaspeth\b",      "gasps"),
    (r"\bsigheth\b",      "sighs"),
    (r"\bSigheth\b",      "Sighs"),
    (r"\boveruleth\b",    "overrules"),
    (r"\bOveruleth\b",    "Overrules"),
    (r"\bbeguileth\b",    "beguiles"),
    (r"\bBeguileth\b",    "Beguiles"),
    (r"\brusheth\b",      "rushes"),
    (r"\bRusheth\b",      "Rushes"),
    (r"\bgapeth\b",       "gapes"),
    (r"\bGapeth\b",       "Gapes"),
    (r"\bclappeth\b",     "claps"),
    (r"\bClappeth\b",     "Claps"),
    (r"\bcoupleth\b",     "couples"),
    (r"\bCoupleth\b",     "Couples"),
    (r"\bsanctifieth\b",  "sanctifies"),
    (r"\bSanctifieth\b",  "Sanctifies"),
    (r"\bspareth\b",      "spares"),
    (r"\bSpareth\b",      "Spares"),
    (r"\boppresseth\b",   "oppresses"),  # already; idempotent
    (r"\bgladdeneth\b",   "gladdens"),
    (r"\bGladdeneth\b",   "Gladdens"),
    (r"\bhardeneth\b",    "hardens"),
    (r"\bHardeneth\b",    "Hardens"),
    (r"\bsofteneth\b",    "softens"),
    (r"\bSofteneth\b",    "Softens"),
    (r"\bbeggareth\b",    "begs"),
    (r"\benvyeth\b",      "envies"),
    (r"\bcleaveth\b",     "cleaves"),  # already
    (r"\bworshippeth\b",  "worships"),
    (r"\bWorshippeth\b",  "Worships"),
    (r"\bdispiseth\b",    "despises"),  # alternative spelling

    # Final residual sweep — additional high-frequency -est verbs.
    (r"\bbrakest\b",     "broke"),
    (r"\bBrakest\b",     "Broke"),
    (r"\bpassest\b",     "pass"),
    (r"\bPassest\b",     "Pass"),
    (r"\bbuildest\b",    "build"),
    (r"\bBuildest\b",    "Build"),
    (r"\banswerest\b",   "answer"),
    (r"\bAnswerest\b",   "Answer"),
    (r"\bleddest\b",     "led"),
    (r"\bLeddest\b",     "Led"),
    (r"\bshewest\b",     "show"),
    (r"\bShewest\b",     "Show"),
    (r"\bthinkest\b",    "think"),
    (r"\bThinkest\b",    "Think"),
    (r"\bmeanest\b",     "mean"),
    (r"\bMeanest\b",     "Mean"),
    (r"\bsentest\b",     "sent"),
    (r"\bSentest\b",     "Sent"),
    (r"\blivest\b",      "live"),
    (r"\bLivest\b",      "Live"),
    (r"\boughtest\b",    "ought"),
    (r"\bOughtest\b",    "Ought"),
    (r"\bkeepest\b",     "keep"),
    (r"\bKeepest\b",     "Keep"),
    (r"\bdestroyest\b",  "destroy"),
    (r"\bDestroyest\b",  "Destroy"),
    (r"\bliftest\b",     "lift"),
    (r"\bLiftest\b",     "Lift"),
    (r"\bsleepest\b",    "sleep"),
    (r"\bSleepest\b",    "Sleep"),
    (r"\bowest\b",       "owe"),
    (r"\bOwest\b",       "Owe"),
    (r"\bfearest\b",     "fear"),
    (r"\bFearest\b",     "Fear"),
    (r"\bnumberest\b",   "number"),
    (r"\bNumberest\b",   "Number"),
    (r"\bsettlest\b",    "settle"),
    (r"\bSettlest\b",    "Settle"),
    (r"\bservest\b",     "serve"),
    (r"\bServest\b",     "Serve"),
    (r"\bworshippest\b", "worship"),
    (r"\bWorshippest\b", "Worship"),
    (r"\bappointest\b",  "appoint"),
    (r"\bAppointest\b",  "Appoint"),
    (r"\beatedst\b",     "ate"),
    (r"\bEatedst\b",     "Ate"),
    (r"\bbidst\b",       "bid"),
    (r"\bBidst\b",       "Bid"),
    (r"\bbowest\b",      "bow"),
    (r"\bBowest\b",      "Bow"),
    (r"\bcoveredst\b",   "covered"),
    (r"\bCoveredst\b",   "Covered"),
    (r"\bpunishest\b",   "punish"),
    (r"\bPunishest\b",   "Punish"),
    (r"\brepayest\b",    "repay"),
    (r"\bRepayest\b",    "Repay"),
    (r"\brejoicest\b",   "rejoice"),
    (r"\bRejoicest\b",   "Rejoice"),
]


# --------------------------------------------------------------------------
# Tsaddiq parallel restorations — verse-level edits
# --------------------------------------------------------------------------
# Yoshi's S149 prompt names Proverbs 24:16 directly: "just man" → "righteous
# man", on the Hebrew tsaddiq (צַדִּיק, H6662). The framework's reading of
# the verse — *the righteous man falls seven times and rises* — depends on
# the wheat-vs-tares architecture: it is the seed-of-promise sons of Adam
# who fall and rise in the post-harvest sifting, not generic moral
# "just men."
#
# The audit asks: where else in the canon does the 1611/1769 translation
# render tsaddiq as "just" where the framework's reading prefers
# "righteous"? Tsaddiq is the heavy lift word — the KJV-NT use of
# "the just" (dikaios in Greek) is often a translation of tsaddiq via the
# LXX, and the framework's reading on those passages also prefers
# "righteous":
#
#   - Genesis 6:9        — Noah, "a just man" → "a righteous man"
#                          (the wheat-vs-tares figure walking with Elohim
#                          before the flood).
#   - Genesis 7:1        — *thee have I seen righteous before me* (already
#                          "righteous" in KJV; no change).
#   - Habakkuk 2:4       — "the just shall live by his faith" → "the
#                          righteous shall live by his faith" (the
#                          Pauline chain in Romans 1:17 / Galatians 3:11 /
#                          Hebrews 10:38 all carry this; standardize to
#                          "righteous" across all four).
#   - Romans 1:17        — "the just shall live by faith" → "the
#                          righteous shall live by faith"
#   - Galatians 3:11     — "The just shall live by faith" → "The
#                          righteous shall live by faith"
#   - Hebrews 10:38      — "Now the just shall live by faith" → "Now the
#                          righteous shall live by faith"
#   - Proverbs 24:16     — *for a just man falleth seven times* → *for a
#                          righteous man falls seven times* (the S149
#                          NAMED edit; the modernizer's falleth→falls
#                          handles the verb; this list handles
#                          just→righteous).
#
# The list is conservative on purpose. "Just" in other senses (just
# weights, the just judgment of God, just dealing, etc.) is a translation
# of a different Hebrew/Greek family (mishpat / tsedek-as-justice) and
# the framework's voice doesn't disturb those usages. Adding broader
# tsaddiq cases is at Yoshi's call after this first pass lands.
TSADDIQ_TARGETS: list[tuple[str, int, int, list[tuple[str, str]]]] = [
    # (book_id, chapter, verse, [(find, replace), ...])
    ("genesis",   6, 9,
        [("Noah was a just man",       "Noah was a righteous man")]),
    ("proverbs", 24, 16,
        [("For a just man",            "For a righteous man")]),
    ("habakkuk",  2, 4,
        [("the just shall live",       "the righteous shall live")]),
    ("romans",    1, 17,
        [("The just shall live",       "The righteous shall live")]),
    ("galatians", 3, 11,
        [("The just shall live",       "The righteous shall live")]),
    ("hebrews",  10, 38,
        [("Now the just shall live",   "Now the righteous shall live")]),
]


# --------------------------------------------------------------------------
# The modernizer
# --------------------------------------------------------------------------

# S574 (Dec 3 2026): every -eth / -est / -edst verb left in the 66 books after the
# lists above had run (615 forms, each read in its verse; names, nouns and adjectives
# such as Japheth, Kir-haraseth, Pi-beseth, teeth, priest, harvest, midst, lowest left out).
# Spelling kept as the text has it (honour, shew). "meetest" only after "you" (2 Kings 10:3
# "best and meetest" is the adjective).
VERB_ENDINGS_S574: list[tuple[str, str]] = [
    (r"\babhorrest\b", "abhor"), (r"\bAbhorrest\b", "Abhor"),
    (r"\babodest\b", "abode"), (r"\bAbodest\b", "Abode"),
    (r"\bacceptest\b", "accept"), (r"\bAcceptest\b", "Accept"),
    (r"\baccuseth\b", "accuses"), (r"\bAccuseth\b", "Accuses"),
    (r"\backnowledgeth\b", "acknowledges"), (r"\bAcknowledgeth\b", "Acknowledges"),
    (r"\baddeth\b", "adds"), (r"\bAddeth\b", "Adds"),
    (r"\badorneth\b", "adorns"), (r"\bAdorneth\b", "Adorns"),
    (r"\badvantageth\b", "advantages"), (r"\bAdvantageth\b", "Advantages"),
    (r"\baffecteth\b", "affects"), (r"\bAffecteth\b", "Affects"),
    (r"\bafflictest\b", "afflict"), (r"\bAfflictest\b", "Afflict"),
    (r"\bagreeth\b", "agrees"), (r"\bAgreeth\b", "Agrees"),
    (r"\baileth\b", "ails"), (r"\bAileth\b", "Ails"),
    (r"\balloweth\b", "allows"), (r"\bAlloweth\b", "Allows"),
    (r"\baltereth\b", "alters"), (r"\bAltereth\b", "Alters"),
    (r"\banointedst\b", "anointed"), (r"\bAnointedst\b", "Anointed"),
    (r"\banointest\b", "anoint"), (r"\bAnointest\b", "Anoint"),
    (r"\bansweredst\b", "answered"), (r"\bAnsweredst\b", "Answered"),
    (r"\bappeaseth\b", "appeases"), (r"\bAppeaseth\b", "Appeases"),
    (r"\bappertaineth\b", "appertains"), (r"\bAppertaineth\b", "Appertains"),
    (r"\bapproacheth\b", "approaches"), (r"\bApproacheth\b", "Approaches"),
    (r"\bapprovest\b", "approve"), (r"\bApprovest\b", "Approve"),
    (r"\bapproveth\b", "approves"), (r"\bApproveth\b", "Approves"),
    (r"\bavaileth\b", "avails"), (r"\bAvaileth\b", "Avails"),
    (r"\bawakest\b", "awake"), (r"\bAwakest\b", "Awake"),
    (r"\bbackbiteth\b", "backbites"), (r"\bBackbiteth\b", "Backbites"),
    (r"\bbadest\b", "bade"), (r"\bBadest\b", "Bade"),
    (r"\bbaketh\b", "bakes"), (r"\bBaketh\b", "Bakes"),
    (r"\bbaptizest\b", "baptize"), (r"\bBaptizest\b", "Baptize"),
    (r"\bbaptizeth\b", "baptizes"), (r"\bBaptizeth\b", "Baptizes"),
    (r"\bbarest\b", "bore"), (r"\bBarest\b", "Bore"),
    (r"\bbeatest\b", "beat"), (r"\bBeatest\b", "Beat"),
    (r"\bbeateth\b", "beats"), (r"\bBeateth\b", "Beats"),
    (r"\bbecamest\b", "became"), (r"\bBecamest\b", "Became"),
    (r"\bbefalleth\b", "befalls"), (r"\bBefalleth\b", "Befalls"),
    (r"\bbegettest\b", "beget"), (r"\bBegettest\b", "Beget"),
    (r"\bbegetteth\b", "begets"), (r"\bBegetteth\b", "Begets"),
    (r"\bbeginnest\b", "begin"), (r"\bBeginnest\b", "Begin"),
    (r"\bbehaveth\b", "behaves"), (r"\bBehaveth\b", "Behaves"),
    (r"\bbelongest\b", "belong"), (r"\bBelongest\b", "Belong"),
    (r"\bbendeth\b", "bends"), (r"\bBendeth\b", "Bends"),
    (r"\bbereaveth\b", "bereaves"), (r"\bBereaveth\b", "Bereaves"),
    (r"\bbetrayest\b", "betray"), (r"\bBetrayest\b", "Betray"),
    (r"\bbetrayeth\b", "betrays"), (r"\bBetrayeth\b", "Betrays"),
    (r"\bbewaileth\b", "bewails"), (r"\bBewaileth\b", "Bewails"),
    (r"\bbewrayeth\b", "bewrays"), (r"\bBewrayeth\b", "Bewrays"),
    (r"\bbiddeth\b", "bids"), (r"\bBiddeth\b", "Bids"),
    (r"\bblasphemest\b", "blaspheme"), (r"\bBlasphemest\b", "Blaspheme"),
    (r"\bblasphemeth\b", "blasphemes"), (r"\bBlasphemeth\b", "Blasphemes"),
    (r"\bblessest\b", "bless"), (r"\bBlessest\b", "Bless"),
    (r"\bblindeth\b", "blinds"), (r"\bBlindeth\b", "Blinds"),
    (r"\bblotteth\b", "blots"), (r"\bBlotteth\b", "Blots"),
    (r"\bboastest\b", "boast"), (r"\bBoastest\b", "Boast"),
    (r"\bboasteth\b", "boasts"), (r"\bBoasteth\b", "Boasts"),
    (r"\bborroweth\b", "borrows"), (r"\bBorroweth\b", "Borrows"),
    (r"\bboweth\b", "bows"), (r"\bBoweth\b", "Bows"),
    (r"\bbreakest\b", "break"), (r"\bBreakest\b", "Break"),
    (r"\bbuildedst\b", "built"), (r"\bBuildedst\b", "Built"),
    (r"\bbuyest\b", "buy"), (r"\bBuyest\b", "Buy"),
    (r"\bbuyeth\b", "buys"), (r"\bBuyeth\b", "Buys"),
    (r"\bcallest\b", "call"), (r"\bCallest\b", "Call"),
    (r"\bcalveth\b", "calves"), (r"\bCalveth\b", "Calves"),
    (r"\bcarest\b", "care"), (r"\bCarest\b", "Care"),
    (r"\bcareth\b", "cares"), (r"\bCareth\b", "Cares"),
    (r"\bcarriest\b", "carry"), (r"\bCarriest\b", "Carry"),
    (r"\bcarrieth\b", "carries"), (r"\bCarrieth\b", "Carries"),
    (r"\bcastedst\b", "cast"), (r"\bCastedst\b", "Cast"),
    (r"\bchallengeth\b", "challenges"), (r"\bChallengeth\b", "Challenges"),
    (r"\bchanceth\b", "chances"), (r"\bChanceth\b", "Chances"),
    (r"\bchangest\b", "change"), (r"\bChangest\b", "Change"),
    (r"\bchangeth\b", "changes"), (r"\bChangeth\b", "Changes"),
    (r"\bchargedst\b", "charged"), (r"\bChargedst\b", "Charged"),
    (r"\bchargest\b", "charge"), (r"\bChargest\b", "Charge"),
    (r"\bchaseth\b", "chases"), (r"\bChaseth\b", "Chases"),
    (r"\bchastenest\b", "chasten"), (r"\bChastenest\b", "Chasten"),
    (r"\bchastiseth\b", "chastises"), (r"\bChastiseth\b", "Chastises"),
    (r"\bcheereth\b", "cheers"), (r"\bCheereth\b", "Cheers"),
    (r"\bcherisheth\b", "cherishes"), (r"\bCherisheth\b", "Cherishes"),
    (r"\bchoosest\b", "choose"), (r"\bChoosest\b", "Choose"),
    (r"\bchooseth\b", "chooses"), (r"\bChooseth\b", "Chooses"),
    (r"\bclosest\b", "close"), (r"\bClosest\b", "Close"),
    (r"\bclothest\b", "clothe"), (r"\bClothest\b", "Clothe"),
    (r"\bcomfortedst\b", "comforted"), (r"\bComfortedst\b", "Comforted"),
    (r"\bcomforteth\b", "comforts"), (r"\bComforteth\b", "Comforts"),
    (r"\bcommandest\b", "command"), (r"\bCommandest\b", "Command"),
    (r"\bcommendeth\b", "commends"), (r"\bCommendeth\b", "Commends"),
    (r"\bcommittest\b", "commit"), (r"\bCommittest\b", "Commit"),
    (r"\bcompassest\b", "compass"), (r"\bCompassest\b", "Compass"),
    (r"\bcompellest\b", "compel"), (r"\bCompellest\b", "Compel"),
    (r"\bcompoundeth\b", "compounds"), (r"\bCompoundeth\b", "Compounds"),
    (r"\bconcealeth\b", "conceals"), (r"\bConcealeth\b", "Conceals"),
    (r"\bconcerneth\b", "concerns"), (r"\bConcerneth\b", "Concerns"),
    (r"\bcondemnest\b", "condemn"), (r"\bCondemnest\b", "Condemn"),
    (r"\bcondemneth\b", "condemns"), (r"\bCondemneth\b", "Condemns"),
    (r"\bconfesseth\b", "confesses"), (r"\bConfesseth\b", "Confesses"),
    (r"\bconfirmeth\b", "confirms"), (r"\bConfirmeth\b", "Confirms"),
    (r"\bconsentedst\b", "consented"), (r"\bConsentedst\b", "Consented"),
    (r"\bconsiderest\b", "consider"), (r"\bConsiderest\b", "Consider"),
    (r"\bconsisteth\b", "consists"), (r"\bConsisteth\b", "Consists"),
    (r"\bconstraineth\b", "constrains"), (r"\bConstraineth\b", "Constrains"),
    (r"\bconsulteth\b", "consults"), (r"\bConsulteth\b", "Consults"),
    (r"\bcontaineth\b", "contains"), (r"\bContaineth\b", "Contains"),
    (r"\bcontemneth\b", "contemns"), (r"\bContemneth\b", "Contemns"),
    (r"\bcontendest\b", "contend"), (r"\bContendest\b", "Contend"),
    (r"\bconverteth\b", "converts"), (r"\bConverteth\b", "Converts"),
    (r"\bconvinceth\b", "convinces"), (r"\bConvinceth\b", "Convinces"),
    (r"\bcorrupteth\b", "corrupts"), (r"\bCorrupteth\b", "Corrupts"),
    (r"\bcoucheth\b", "couches"), (r"\bCoucheth\b", "Couches"),
    (r"\bcounteth\b", "counts"), (r"\bCounteth\b", "Counts"),
    (r"\bcoverest\b", "cover"), (r"\bCoverest\b", "Cover"),
    (r"\bcoveteth\b", "covets"), (r"\bCoveteth\b", "Covets"),
    (r"\bcraveth\b", "craves"), (r"\bCraveth\b", "Craves"),
    (r"\bcreateth\b", "creates"), (r"\bCreateth\b", "Creates"),
    (r"\bcroucheth\b", "crouches"), (r"\bCroucheth\b", "Crouches"),
    (r"\bcrownedst\b", "crowned"), (r"\bCrownedst\b", "Crowned"),
    (r"\bcrownest\b", "crown"), (r"\bCrownest\b", "Crown"),
    (r"\bcrowneth\b", "crowns"), (r"\bCrowneth\b", "Crowns"),
    (r"\bcumbereth\b", "cumbers"), (r"\bCumbereth\b", "Cumbers"),
    (r"\bcursest\b", "curse"), (r"\bCursest\b", "Curse"),
    (r"\bcuttest\b", "cut"), (r"\bCuttest\b", "Cut"),
    (r"\bcutteth\b", "cuts"), (r"\bCutteth\b", "Cuts"),
    (r"\bdarkeneth\b", "darkens"), (r"\bDarkeneth\b", "Darkens"),
    (r"\bdasheth\b", "dashes"), (r"\bDasheth\b", "Dashes"),
    (r"\bdealest\b", "deal"), (r"\bDealest\b", "Deal"),
    (r"\bdecayeth\b", "decays"), (r"\bDecayeth\b", "Decays"),
    (r"\bdeceiveth\b", "deceives"), (r"\bDeceiveth\b", "Deceives"),
    (r"\bdeckedst\b", "decked"), (r"\bDeckedst\b", "Decked"),
    (r"\bdeckest\b", "deck"), (r"\bDeckest\b", "Deck"),
    (r"\bdecketh\b", "decks"), (r"\bDecketh\b", "Decks"),
    (r"\bdeclareth\b", "declares"), (r"\bDeclareth\b", "Declares"),
    (r"\bdeclineth\b", "declines"), (r"\bDeclineth\b", "Declines"),
    (r"\bdefendest\b", "defend"), (r"\bDefendest\b", "Defend"),
    (r"\bdeferreth\b", "defers"), (r"\bDeferreth\b", "Defers"),
    (r"\bdefiledst\b", "defiled"), (r"\bDefiledst\b", "Defiled"),
    (r"\bdelayeth\b", "delays"), (r"\bDelayeth\b", "Delays"),
    (r"\bdelightest\b", "delight"), (r"\bDelightest\b", "Delight"),
    (r"\bdeliverest\b", "deliver"), (r"\bDeliverest\b", "Deliver"),
    (r"\bdenieth\b", "denies"), (r"\bDenieth\b", "Denies"),
    (r"\bdescribeth\b", "describes"), (r"\bDescribeth\b", "Describes"),
    (r"\bdeserveth\b", "deserves"), (r"\bDeserveth\b", "Deserves"),
    (r"\bdesiredst\b", "desired"), (r"\bDesiredst\b", "Desired"),
    (r"\bdesirest\b", "desire"), (r"\bDesirest\b", "Desire"),
    (r"\bdespisest\b", "despise"), (r"\bDespisest\b", "Despise"),
    (r"\bdevourest\b", "devour"), (r"\bDevourest\b", "Devour"),
    (r"\bdiddest\b", "did"), (r"\bDiddest\b", "Did"),
    (r"\bdiest\b", "die"), (r"\bDiest\b", "Die"),
    (r"\bdiffereth\b", "differs"), (r"\bDiffereth\b", "Differs"),
    (r"\bdiggedst\b", "digged"), (r"\bDiggedst\b", "Digged"),
    (r"\bdippeth\b", "dips"), (r"\bDippeth\b", "Dips"),
    (r"\bdirecteth\b", "directs"), (r"\bDirecteth\b", "Directs"),
    (r"\bdisannulleth\b", "disannuls"), (r"\bDisannulleth\b", "Disannuls"),
    (r"\bdisappointeth\b", "disappoints"), (r"\bDisappointeth\b", "Disappoints"),
    (r"\bdisguiseth\b", "disguises"), (r"\bDisguiseth\b", "Disguises"),
    (r"\bdishonourest\b", "dishonour"), (r"\bDishonourest\b", "Dishonour"),
    (r"\bdishonoureth\b", "dishonours"), (r"\bDishonoureth\b", "Dishonours"),
    (r"\bdissembleth\b", "dissembles"), (r"\bDissembleth\b", "Dissembles"),
    (r"\bdissolvest\b", "dissolve"), (r"\bDissolvest\b", "Dissolve"),
    (r"\bdistributeth\b", "distributes"), (r"\bDistributeth\b", "Distributes"),
    (r"\bdoubteth\b", "doubts"), (r"\bDoubteth\b", "Doubts"),
    (r"\bdreameth\b", "dreams"), (r"\bDreameth\b", "Dreams"),
    (r"\bdrewest\b", "drew"), (r"\bDrewest\b", "Drew"),
    (r"\bdriedst\b", "dried"), (r"\bDriedst\b", "Dried"),
    (r"\bdroppeth\b", "drops"), (r"\bDroppeth\b", "Drops"),
    (r"\bdureth\b", "endures"), (r"\bDureth\b", "Endures"),
    (r"\bearneth\b", "earns"), (r"\bEarneth\b", "Earns"),
    (r"\bedifieth\b", "edifies"), (r"\bEdifieth\b", "Edifies"),
    (r"\bemboldeneth\b", "emboldens"), (r"\bEmboldeneth\b", "Emboldens"),
    (r"\bencampeth\b", "encamps"), (r"\bEncampeth\b", "Encamps"),
    (r"\benlargeth\b", "enlarges"), (r"\bEnlargeth\b", "Enlarges"),
    (r"\benquirest\b", "enquire"), (r"\bEnquirest\b", "Enquire"),
    (r"\benrichest\b", "enrich"), (r"\bEnrichest\b", "Enrich"),
    (r"\bentangleth\b", "entangles"), (r"\bEntangleth\b", "Entangles"),
    (r"\bentreateth\b", "entreats"), (r"\bEntreateth\b", "Entreats"),
    (r"\benviest\b", "envy"), (r"\bEnviest\b", "Envy"),
    (r"\berreth\b", "errs"), (r"\bErreth\b", "Errs"),
    (r"\bescapeth\b", "escapes"), (r"\bEscapeth\b", "Escapes"),
    (r"\bescheweth\b", "eschews"), (r"\bEscheweth\b", "Eschews"),
    (r"\besteemeth\b", "esteems"), (r"\bEsteemeth\b", "Esteems"),
    (r"\bexacteth\b", "exacts"), (r"\bExacteth\b", "Exacts"),
    (r"\bexaltest\b", "exalt"), (r"\bExaltest\b", "Exalt"),
    (r"\bexceedest\b", "exceed"), (r"\bExceedest\b", "Exceed"),
    (r"\bexceedeth\b", "exceeds"), (r"\bExceedeth\b", "Exceeds"),
    (r"\bexcellest\b", "excel"), (r"\bExcellest\b", "Excel"),
    (r"\bexcelleth\b", "excels"), (r"\bExcelleth\b", "Excels"),
    (r"\bexecutedst\b", "executed"), (r"\bExecutedst\b", "Executed"),
    (r"\bexecutest\b", "execute"), (r"\bExecutest\b", "Execute"),
    (r"\bexecuteth\b", "executes"), (r"\bExecuteth\b", "Executes"),
    (r"\bexerciseth\b", "exercises"), (r"\bExerciseth\b", "Exercises"),
    (r"\bexhorteth\b", "exhorts"), (r"\bExhorteth\b", "Exhorts"),
    (r"\bextendeth\b", "extends"), (r"\bExtendeth\b", "Extends"),
    (r"\bfadeth\b", "fades"), (r"\bFadeth\b", "Fades"),
    (r"\bfaintest\b", "faint"), (r"\bFaintest\b", "Faint"),
    (r"\bfainteth\b", "faints"), (r"\bFainteth\b", "Faints"),
    (r"\bfallest\b", "fall"), (r"\bFallest\b", "Fall"),
    (r"\bfashioneth\b", "fashions"), (r"\bFashioneth\b", "Fashions"),
    (r"\bfastest\b", "fast"), (r"\bFastest\b", "Fast"),
    (r"\bfavourest\b", "favour"), (r"\bFavourest\b", "Favour"),
    (r"\bfavoureth\b", "favours"), (r"\bFavoureth\b", "Favours"),
    (r"\bfeedest\b", "feed"), (r"\bFeedest\b", "Feed"),
    (r"\bfeignest\b", "feign"), (r"\bFeignest\b", "Feign"),
    (r"\bfellest\b", "fell"), (r"\bFellest\b", "Fell"),
    (r"\bfetcheth\b", "fetches"), (r"\bFetcheth\b", "Fetches"),
    (r"\bfighteth\b", "fights"), (r"\bFighteth\b", "Fights"),
    (r"\bfilledst\b", "filled"), (r"\bFilledst\b", "Filled"),
    (r"\bfillest\b", "fill"), (r"\bFillest\b", "Fill"),
    (r"\bfilleth\b", "fills"), (r"\bFilleth\b", "Fills"),
    (r"\bfitteth\b", "fits"), (r"\bFitteth\b", "Fits"),
    (r"\bflattereth\b", "flatters"), (r"\bFlattereth\b", "Flatters"),
    (r"\bfleddest\b", "fled"), (r"\bFleddest\b", "Fled"),
    (r"\bflieth\b", "flies"), (r"\bFlieth\b", "Flies"),
    (r"\bflourisheth\b", "flourishes"), (r"\bFlourisheth\b", "Flourishes"),
    (r"\bfluttereth\b", "flutters"), (r"\bFluttereth\b", "Flutters"),
    (r"\bfoameth\b", "foams"), (r"\bFoameth\b", "Foams"),
    (r"\bfoldeth\b", "folds"), (r"\bFoldeth\b", "Folds"),
    (r"\bfollowedst\b", "followed"), (r"\bFollowedst\b", "Followed"),
    (r"\bforbeareth\b", "forbears"), (r"\bForbeareth\b", "Forbears"),
    (r"\bforbiddeth\b", "forbids"), (r"\bForbiddeth\b", "Forbids"),
    (r"\bforeseeth\b", "foresees"), (r"\bForeseeth\b", "Foresees"),
    (r"\bforgavest\b", "forgave"), (r"\bForgavest\b", "Forgave"),
    (r"\bforgettest\b", "forget"), (r"\bForgettest\b", "Forget"),
    (r"\bforgetteth\b", "forgets"), (r"\bForgetteth\b", "Forgets"),
    (r"\bforgiveth\b", "forgives"), (r"\bForgiveth\b", "Forgives"),
    (r"\bformeth\b", "forms"), (r"\bFormeth\b", "Forms"),
    (r"\bforsaketh\b", "forsakes"), (r"\bForsaketh\b", "Forsakes"),
    (r"\bforsookest\b", "forsook"), (r"\bForsookest\b", "Forsook"),
    (r"\bfouledst\b", "fouled"), (r"\bFouledst\b", "Fouled"),
    (r"\bfoundest\b", "found"), (r"\bFoundest\b", "Found"),
    (r"\bframeth\b", "frames"), (r"\bFrameth\b", "Frames"),
    (r"\bfretteth\b", "frets"), (r"\bFretteth\b", "Frets"),
    (r"\bfrustrateth\b", "frustrates"), (r"\bFrustrateth\b", "Frustrates"),
    (r"\bgaddest\b", "gad"), (r"\bGaddest\b", "Gad"),
    (r"\bgatherest\b", "gather"), (r"\bGatherest\b", "Gather"),
    (r"\bgendereth\b", "genders"), (r"\bGendereth\b", "Genders"),
    (r"\bgirdedst\b", "girded"), (r"\bGirdedst\b", "Girded"),
    (r"\bgirdeth\b", "girds"), (r"\bGirdeth\b", "Girds"),
    (r"\bgloriest\b", "glory"), (r"\bGloriest\b", "Glory"),
    (r"\bglorieth\b", "glories"), (r"\bGlorieth\b", "Glories"),
    (r"\bglorifieth\b", "glorifies"), (r"\bGlorifieth\b", "Glorifies"),
    (r"\bgnasheth\b", "gnashes"), (r"\bGnasheth\b", "Gnashes"),
    (r"\bgraveth\b", "graves"), (r"\bGraveth\b", "Graves"),
    (r"\bgreeteth\b", "greets"), (r"\bGreeteth\b", "Greets"),
    (r"\bgroaneth\b", "groans"), (r"\bGroaneth\b", "Groans"),
    (r"\bgropeth\b", "gropes"), (r"\bGropeth\b", "Gropes"),
    (r"\bhalteth\b", "halts"), (r"\bHalteth\b", "Halts"),
    (r"\bhandleth\b", "handles"), (r"\bHandleth\b", "Handles"),
    (r"\bhangeth\b", "hangs"), (r"\bHangeth\b", "Hangs"),
    (r"\bhappeneth\b", "happens"), (r"\bHappeneth\b", "Happens"),
    (r"\bhasteneth\b", "hastens"), (r"\bHasteneth\b", "Hastens"),
    (r"\bhatcheth\b", "hatches"), (r"\bHatcheth\b", "Hatches"),
    (r"\bhealeth\b", "heals"), (r"\bHealeth\b", "Heals"),
    (r"\bheapeth\b", "heaps"), (r"\bHeapeth\b", "Heaps"),
    (r"\bhearkenedst\b", "hearkened"), (r"\bHearkenedst\b", "Hearkened"),
    (r"\bhearkeneth\b", "hearkens"), (r"\bHearkeneth\b", "Hearkens"),
    (r"\bheweth\b", "hews"), (r"\bHeweth\b", "Hews"),
    (r"\bhindereth\b", "hinders"), (r"\bHindereth\b", "Hinders"),
    (r"\bhirest\b", "hire"), (r"\bHirest\b", "Hire"),
    (r"\bhonourest\b", "honour"), (r"\bHonourest\b", "Honour"),
    (r"\bhumbledst\b", "humbled"), (r"\bHumbledst\b", "Humbled"),
    (r"\bhumbleth\b", "humbles"), (r"\bHumbleth\b", "Humbles"),
    (r"\bhuntest\b", "hunt"), (r"\bHuntest\b", "Hunt"),
    (r"\bhunteth\b", "hunts"), (r"\bHunteth\b", "Hunts"),
    (r"\bhurleth\b", "hurls"), (r"\bHurleth\b", "Hurls"),
    (r"\bimagineth\b", "imagines"), (r"\bImagineth\b", "Imagines"),
    (r"\bimputeth\b", "imputes"), (r"\bImputeth\b", "Imputes"),
    (r"\binclineth\b", "inclines"), (r"\bInclineth\b", "Inclines"),
    (r"\bincreasest\b", "increase"), (r"\bIncreasest\b", "Increase"),
    (r"\binhabitest\b", "inhabit"), (r"\bInhabitest\b", "Inhabit"),
    (r"\binhabiteth\b", "inhabits"), (r"\bInhabiteth\b", "Inhabits"),
    (r"\bintendest\b", "intend"), (r"\bIntendest\b", "Intend"),
    (r"\bintermeddleth\b", "intermeddles"), (r"\bIntermeddleth\b", "Intermeddles"),
    (r"\bkilledst\b", "killed"), (r"\bKilledst\b", "Killed"),
    (r"\bkillest\b", "kill"), (r"\bKillest\b", "Kill"),
    (r"\bkindleth\b", "kindles"), (r"\bKindleth\b", "Kindles"),
    (r"\blaboureth\b", "labours"), (r"\bLaboureth\b", "Labours"),
    (r"\blackest\b", "lack"), (r"\bLackest\b", "Lack"),
    (r"\blacketh\b", "lacks"), (r"\bLacketh\b", "Lacks"),
    (r"\bladeth\b", "lades"), (r"\bLadeth\b", "Lades"),
    (r"\blaidst\b", "laid"), (r"\bLaidst\b", "Laid"),
    (r"\blappeth\b", "laps"), (r"\bLappeth\b", "Laps"),
    (r"\blaugheth\b", "laughs"), (r"\bLaugheth\b", "Laughs"),
    (r"\blayedst\b", "laid"), (r"\bLayedst\b", "Laid"),
    (r"\blayest\b", "lay"), (r"\bLayest\b", "Lay"),
    (r"\bleadest\b", "lead"), (r"\bLeadest\b", "Lead"),
    (r"\bleaneth\b", "leans"), (r"\bLeaneth\b", "Leans"),
    (r"\bleaveneth\b", "leavens"), (r"\bLeaveneth\b", "Leavens"),
    (r"\bleaveth\b", "leaves"), (r"\bLeaveth\b", "Leaves"),
    (r"\bleftest\b", "left"), (r"\bLeftest\b", "Left"),
    (r"\blendeth\b", "lends"), (r"\bLendeth\b", "Lends"),
    (r"\blettest\b", "let"), (r"\bLettest\b", "Let"),
    (r"\bletteth\b", "lets"), (r"\bLetteth\b", "Lets"),
    (r"\blicketh\b", "licks"), (r"\bLicketh\b", "Licks"),
    (r"\blighteneth\b", "lightens"), (r"\bLighteneth\b", "Lightens"),
    (r"\blightest\b", "light"), (r"\bLightest\b", "Light"),
    (r"\blighteth\b", "lights"), (r"\bLighteth\b", "Lights"),
    (r"\bliketh\b", "likes"), (r"\bLiketh\b", "Likes"),
    (r"\blimiteth\b", "limits"), (r"\bLimiteth\b", "Limits"),
    (r"\blingereth\b", "lingers"), (r"\bLingereth\b", "Lingers"),
    (r"\blisteth\b", "wills"), (r"\bListeth\b", "Wills"),
    (r"\bloadeth\b", "loads"), (r"\bLoadeth\b", "Loads"),
    (r"\bloatheth\b", "loathes"), (r"\bLoatheth\b", "Loathes"),
    (r"\blodgest\b", "lodge"), (r"\bLodgest\b", "Lodge"),
    (r"\blodgeth\b", "lodges"), (r"\bLodgeth\b", "Lodges"),
    (r"\blongedst\b", "longed"), (r"\bLongedst\b", "Longed"),
    (r"\blongeth\b", "longs"), (r"\bLongeth\b", "Longs"),
    (r"\blookest\b", "look"), (r"\bLookest\b", "Look"),
    (r"\blooseth\b", "looses"), (r"\bLooseth\b", "Looses"),
    (r"\blotheth\b", "loathes"), (r"\bLotheth\b", "Loathes"),
    (r"\blovedst\b", "loved"), (r"\bLovedst\b", "Loved"),
    (r"\bloweth\b", "lows"), (r"\bLoweth\b", "Lows"),
    (r"\blusteth\b", "lusts"), (r"\bLusteth\b", "Lusts"),
    (r"\bmaintainest\b", "maintain"), (r"\bMaintainest\b", "Maintain"),
    (r"\bmarchedst\b", "marched"), (r"\bMarchedst\b", "Marched"),
    (r"\bmarkest\b", "mark"), (r"\bMarkest\b", "Mark"),
    (r"\bmarketh\b", "marks"), (r"\bMarketh\b", "Marks"),
    (r"\bmarrieth\b", "marries"), (r"\bMarrieth\b", "Marries"),
    (r"\bmeddleth\b", "meddles"), (r"\bMeddleth\b", "Meddles"),
    (r"\bmeeteth\b", "meets"), (r"\bMeeteth\b", "Meets"),
    (r"\bmelteth\b", "melts"), (r"\bMelteth\b", "Melts"),
    (r"\bministereth\b", "ministers"), (r"\bMinistereth\b", "Ministers"),
    (r"\bmockest\b", "mock"), (r"\bMockest\b", "Mock"),
    (r"\bmovedst\b", "moved"), (r"\bMovedst\b", "Moved"),
    (r"\bmultipliedst\b", "multiplied"), (r"\bMultipliedst\b", "Multiplied"),
    (r"\bmultiplieth\b", "multiplies"), (r"\bMultiplieth\b", "Multiplies"),
    (r"\bmustereth\b", "musters"), (r"\bMustereth\b", "Musters"),
    (r"\bnameth\b", "names"), (r"\bNameth\b", "Names"),
    (r"\bneedest\b", "need"), (r"\bNeedest\b", "Need"),
    (r"\bneedeth\b", "needs"), (r"\bNeedeth\b", "Needs"),
    (r"\bobeyedst\b", "obeyed"), (r"\bObeyedst\b", "Obeyed"),
    (r"\bobeyeth\b", "obeys"), (r"\bObeyeth\b", "Obeys"),
    (r"\bobservest\b", "observe"), (r"\bObservest\b", "Observe"),
    (r"\boccupieth\b", "occupies"), (r"\bOccupieth\b", "Occupies"),
    (r"\bopenest\b", "open"), (r"\bOpenest\b", "Open"),
    (r"\bopposest\b", "oppose"), (r"\bOpposest\b", "Oppose"),
    (r"\bopposeth\b", "opposes"), (r"\bOpposeth\b", "Opposes"),
    (r"\bordaineth\b", "ordains"), (r"\bOrdaineth\b", "Ordains"),
    (r"\bordereth\b", "orders"), (r"\bOrdereth\b", "Orders"),
    (r"\boverfloweth\b", "overflows"), (r"\bOverfloweth\b", "Overflows"),
    (r"\bovertaketh\b", "overtakes"), (r"\bOvertaketh\b", "Overtakes"),
    (r"\boverthroweth\b", "overthrows"), (r"\bOverthroweth\b", "Overthrows"),
    (r"\boverturneth\b", "overturns"), (r"\bOverturneth\b", "Overturns"),
    (r"\bpacifieth\b", "pacifies"), (r"\bPacifieth\b", "Pacifies"),
    (r"\bpaintedst\b", "painted"), (r"\bPaintedst\b", "Painted"),
    (r"\bpanteth\b", "pants"), (r"\bPanteth\b", "Pants"),
    (r"\bpardoneth\b", "pardons"), (r"\bPardoneth\b", "Pardons"),
    (r"\bpartakest\b", "partake"), (r"\bPartakest\b", "Partake"),
    (r"\bparteth\b", "parts"), (r"\bParteth\b", "Parts"),
    (r"\bpassedst\b", "passed"), (r"\bPassedst\b", "Passed"),
    (r"\bpaweth\b", "paws"), (r"\bPaweth\b", "Paws"),
    (r"\bpayeth\b", "pays"), (r"\bPayeth\b", "Pays"),
    (r"\bperceivest\b", "perceive"), (r"\bPerceivest\b", "Perceive"),
    (r"\bperceiveth\b", "perceives"), (r"\bPerceiveth\b", "Perceives"),
    (r"\bpersuadest\b", "persuade"), (r"\bPersuadest\b", "Persuade"),
    (r"\bpersuadeth\b", "persuades"), (r"\bPersuadeth\b", "Persuades"),
    (r"\bpertaineth\b", "pertains"), (r"\bPertaineth\b", "Pertains"),
    (r"\bpineth\b", "pines"), (r"\bPineth\b", "Pines"),
    (r"\bpisseth\b", "pisses"), (r"\bPisseth\b", "Pisses"),
    (r"\bpitieth\b", "pities"), (r"\bPitieth\b", "Pities"),
    (r"\bplantedst\b", "planted"), (r"\bPlantedst\b", "Planted"),
    (r"\bplanteth\b", "plants"), (r"\bPlanteth\b", "Plants"),
    (r"\bplayedst\b", "played"), (r"\bPlayedst\b", "Played"),
    (r"\bplayeth\b", "plays"), (r"\bPlayeth\b", "Plays"),
    (r"\bpleadeth\b", "pleads"), (r"\bPleadeth\b", "Pleads"),
    (r"\bpleaseth\b", "pleases"), (r"\bPleaseth\b", "Pleases"),
    (r"\bplotteth\b", "plots"), (r"\bPlotteth\b", "Plots"),
    (r"\bploweth\b", "plows"), (r"\bPloweth\b", "Plows"),
    (r"\bplucketh\b", "plucks"), (r"\bPlucketh\b", "Plucks"),
    (r"\bpondereth\b", "ponders"), (r"\bPondereth\b", "Ponders"),
    (r"\bpossessest\b", "possess"), (r"\bPossessest\b", "Possess"),
    (r"\bpossesseth\b", "possesses"), (r"\bPossesseth\b", "Possesses"),
    (r"\bpouredst\b", "poured"), (r"\bPouredst\b", "Poured"),
    (r"\bprayest\b", "pray"), (r"\bPrayest\b", "Pray"),
    (r"\bprayeth\b", "prays"), (r"\bPrayeth\b", "Prays"),
    (r"\bpreachest\b", "preach"), (r"\bPreachest\b", "Preach"),
    (r"\bpreparedst\b", "prepared"), (r"\bPreparedst\b", "Prepared"),
    (r"\bpreparest\b", "prepare"), (r"\bPreparest\b", "Prepare"),
    (r"\bprepareth\b", "prepares"), (r"\bPrepareth\b", "Prepares"),
    (r"\bpreservest\b", "preserve"), (r"\bPreservest\b", "Preserve"),
    (r"\bpresseth\b", "presses"), (r"\bPresseth\b", "Presses"),
    (r"\bprevailest\b", "prevail"), (r"\bPrevailest\b", "Prevail"),
    (r"\bprevaileth\b", "prevails"), (r"\bPrevaileth\b", "Prevails"),
    (r"\bpreventest\b", "prevent"), (r"\bPreventest\b", "Prevent"),
    (r"\bproclaimeth\b", "proclaims"), (r"\bProclaimeth\b", "Proclaims"),
    (r"\bprocureth\b", "procures"), (r"\bProcureth\b", "Procures"),
    (r"\bprofaneth\b", "profanes"), (r"\bProfaneth\b", "Profanes"),
    (r"\bprofiteth\b", "profits"), (r"\bProfiteth\b", "Profits"),
    (r"\bprolongeth\b", "prolongs"), (r"\bProlongeth\b", "Prolongs"),
    (r"\bpromisedst\b", "promised"), (r"\bPromisedst\b", "Promised"),
    (r"\bprophesieth\b", "prophesies"), (r"\bProphesieth\b", "Prophesies"),
    (r"\bprospereth\b", "prospers"), (r"\bProspereth\b", "Prospers"),
    (r"\bprovokedst\b", "provoked"), (r"\bProvokedst\b", "Provoked"),
    (r"\bprovoketh\b", "provokes"), (r"\bProvoketh\b", "Provokes"),
    (r"\bpublisheth\b", "publishes"), (r"\bPublisheth\b", "Publishes"),
    (r"\bpuffeth\b", "puffs"), (r"\bPuffeth\b", "Puffs"),
    (r"\bpurgeth\b", "purges"), (r"\bPurgeth\b", "Purges"),
    (r"\bpurifieth\b", "purifies"), (r"\bPurifieth\b", "Purifies"),
    (r"\bpurposeth\b", "purposes"), (r"\bPurposeth\b", "Purposes"),
    (r"\bquieteth\b", "quiets"), (r"\bQuieteth\b", "Quiets"),
    (r"\brageth\b", "rages"), (r"\bRageth\b", "Rages"),
    (r"\brattleth\b", "rattles"), (r"\bRattleth\b", "Rattles"),
    (r"\breadest\b", "read"), (r"\bReadest\b", "Read"),
    (r"\breadeth\b", "reads"), (r"\bReadeth\b", "Reads"),
    (r"\breapest\b", "reap"), (r"\bReapest\b", "Reap"),
    (r"\brebellest\b", "rebel"), (r"\bRebellest\b", "Rebel"),
    (r"\brebuketh\b", "rebukes"), (r"\bRebuketh\b", "Rebukes"),
    (r"\breceivedst\b", "received"), (r"\bReceivedst\b", "Received"),
    (r"\breckoneth\b", "reckons"), (r"\bReckoneth\b", "Reckons"),
    (r"\brecompensest\b", "recompense"), (r"\bRecompensest\b", "Recompense"),
    (r"\bredeemedst\b", "redeemed"), (r"\bRedeemedst\b", "Redeemed"),
    (r"\bredeemeth\b", "redeems"), (r"\bRedeemeth\b", "Redeems"),
    (r"\brefresheth\b", "refreshes"), (r"\bRefresheth\b", "Refreshes"),
    (r"\brefusedst\b", "refused"), (r"\bRefusedst\b", "Refused"),
    (r"\brejecteth\b", "rejects"), (r"\bRejecteth\b", "Rejects"),
    (r"\brelieveth\b", "relieves"), (r"\bRelieveth\b", "Relieves"),
    (r"\bremainest\b", "remain"), (r"\bRemainest\b", "Remain"),
    (r"\bremembereth\b", "remembers"), (r"\bRemembereth\b", "Remembers"),
    (r"\bremoveth\b", "removes"), (r"\bRemoveth\b", "Removes"),
    (r"\brenderest\b", "render"), (r"\bRenderest\b", "Render"),
    (r"\brenewest\b", "renew"), (r"\bRenewest\b", "Renew"),
    (r"\brentest\b", "rent"), (r"\bRentest\b", "Rent"),
    (r"\brepayeth\b", "repays"), (r"\bRepayeth\b", "Repays"),
    (r"\brepeateth\b", "repeats"), (r"\bRepeateth\b", "Repeats"),
    (r"\brepentest\b", "repent"), (r"\bRepentest\b", "Repent"),
    (r"\brepenteth\b", "repents"), (r"\bRepenteth\b", "Repents"),
    (r"\brepliest\b", "reply"), (r"\bRepliest\b", "Reply"),
    (r"\breproachest\b", "reproach"), (r"\bReproachest\b", "Reproach"),
    (r"\breproacheth\b", "reproaches"), (r"\bReproacheth\b", "Reproaches"),
    (r"\breproveth\b", "reproves"), (r"\bReproveth\b", "Reproves"),
    (r"\brescueth\b", "rescues"), (r"\bRescueth\b", "Rescues"),
    (r"\breserveth\b", "reserves"), (r"\bReserveth\b", "Reserves"),
    (r"\bresisteth\b", "resists"), (r"\bResisteth\b", "Resists"),
    (r"\brespecteth\b", "respects"), (r"\bRespecteth\b", "Respects"),
    (r"\brestest\b", "rest"), (r"\bRestest\b", "Rest"),
    (r"\bresteth\b", "rests"), (r"\bResteth\b", "Rests"),
    (r"\brestoreth\b", "restores"), (r"\bRestoreth\b", "Restores"),
    (r"\brestrainest\b", "restrain"), (r"\bRestrainest\b", "Restrain"),
    (r"\bretaineth\b", "retains"), (r"\bRetaineth\b", "Retains"),
    (r"\brevealeth\b", "reveals"), (r"\bRevealeth\b", "Reveals"),
    (r"\brevengeth\b", "revenges"), (r"\bRevengeth\b", "Revenges"),
    (r"\brevilest\b", "revile"), (r"\bRevilest\b", "Revile"),
    (r"\brewardeth\b", "rewards"), (r"\bRewardeth\b", "Rewards"),
    (r"\brisest\b", "rise"), (r"\bRisest\b", "Rise"),
    (r"\broareth\b", "roars"), (r"\bRoareth\b", "Roars"),
    (r"\broasteth\b", "roasts"), (r"\bRoasteth\b", "Roasts"),
    (r"\brobbeth\b", "robs"), (r"\bRobbeth\b", "Robs"),
    (r"\brolleth\b", "rolls"), (r"\bRolleth\b", "Rolls"),
    (r"\brulest\b", "rule"), (r"\bRulest\b", "Rule"),
    (r"\brunnest\b", "run"), (r"\bRunnest\b", "Run"),
    (r"\bsacrificedst\b", "sacrificed"), (r"\bSacrificedst\b", "Sacrificed"),
    (r"\bsacrificeth\b", "sacrifices"), (r"\bSacrificeth\b", "Sacrifices"),
    (r"\bsaidst\b", "said"), (r"\bSaidst\b", "Said"),
    (r"\bsaluteth\b", "salutes"), (r"\bSaluteth\b", "Salutes"),
    (r"\bsatisfiest\b", "satisfy"), (r"\bSatisfiest\b", "Satisfy"),
    (r"\bsavest\b", "save"), (r"\bSavest\b", "Save"),
    (r"\bsavourest\b", "savour"), (r"\bSavourest\b", "Savour"),
    (r"\bscaleth\b", "scales"), (r"\bScaleth\b", "Scales"),
    (r"\bscarest\b", "scare"), (r"\bScarest\b", "Scare"),
    (r"\bscornest\b", "scorn"), (r"\bScornest\b", "Scorn"),
    (r"\bscorneth\b", "scorns"), (r"\bScorneth\b", "Scorns"),
    (r"\bscourgeth\b", "scourges"), (r"\bScourgeth\b", "Scourges"),
    (r"\bsealest\b", "seal"), (r"\bSealest\b", "Seal"),
    (r"\bsealeth\b", "seals"), (r"\bSealeth\b", "Seals"),
    (r"\bseduceth\b", "seduces"), (r"\bSeduceth\b", "Seduces"),
    (r"\bsellest\b", "sell"), (r"\bSellest\b", "Sell"),
    (r"\bselleth\b", "sells"), (r"\bSelleth\b", "Sells"),
    (r"\bseparateth\b", "separates"), (r"\bSeparateth\b", "Separates"),
    (r"\bservedst\b", "served"), (r"\bServedst\b", "Served"),
    (r"\bsewest\b", "sew"), (r"\bSewest\b", "Sew"),
    (r"\bseweth\b", "sews"), (r"\bSeweth\b", "Sews"),
    (r"\bshaketh\b", "shakes"), (r"\bShaketh\b", "Shakes"),
    (r"\bshameth\b", "shames"), (r"\bShameth\b", "Shames"),
    (r"\bsheddeth\b", "sheds"), (r"\bSheddeth\b", "Sheds"),
    (r"\bshewedst\b", "shewed"), (r"\bShewedst\b", "Shewed"),
    (r"\bshooteth\b", "shoots"), (r"\bShooteth\b", "Shoots"),
    (r"\bshouteth\b", "shouts"), (r"\bShouteth\b", "Shouts"),
    (r"\bsighest\b", "sigh"), (r"\bSighest\b", "Sigh"),
    (r"\bsignifieth\b", "signifies"), (r"\bSignifieth\b", "Signifies"),
    (r"\bsingeth\b", "sings"), (r"\bSingeth\b", "Sings"),
    (r"\bsinnest\b", "sin"), (r"\bSinnest\b", "Sin"),
    (r"\bskippedst\b", "skipped"), (r"\bSkippedst\b", "Skipped"),
    (r"\bslanderest\b", "slander"), (r"\bSlanderest\b", "Slander"),
    (r"\bslandereth\b", "slanders"), (r"\bSlandereth\b", "Slanders"),
    (r"\bslayeth\b", "slays"), (r"\bSlayeth\b", "Slays"),
    (r"\bslewest\b", "slew"), (r"\bSlewest\b", "Slew"),
    (r"\bslideth\b", "slides"), (r"\bSlideth\b", "Slides"),
    (r"\bslippeth\b", "slips"), (r"\bSlippeth\b", "Slips"),
    (r"\bslumbereth\b", "slumbers"), (r"\bSlumbereth\b", "Slumbers"),
    (r"\bsmelleth\b", "smells"), (r"\bSmelleth\b", "Smells"),
    (r"\bsmitest\b", "smite"), (r"\bSmitest\b", "Smite"),
    (r"\bsmootheth\b", "smooths"), (r"\bSmootheth\b", "Smooths"),
    (r"\bsnuffeth\b", "snuffs"), (r"\bSnuffeth\b", "Snuffs"),
    (r"\bsorroweth\b", "sorrows"), (r"\bSorroweth\b", "Sorrows"),
    (r"\bsoundeth\b", "sounds"), (r"\bSoundeth\b", "Sounds"),
    (r"\bsowedst\b", "sowed"), (r"\bSowedst\b", "Sowed"),
    (r"\bsowest\b", "sow"), (r"\bSowest\b", "Sow"),
    (r"\bspendest\b", "spend"), (r"\bSpendest\b", "Spend"),
    (r"\bspendeth\b", "spends"), (r"\bSpendeth\b", "Spends"),
    (r"\bspoilest\b", "spoil"), (r"\bSpoilest\b", "Spoil"),
    (r"\bspreadest\b", "spread"), (r"\bSpreadest\b", "Spread"),
    (r"\bspringeth\b", "springs"), (r"\bSpringeth\b", "Springs"),
    (r"\bsprinkleth\b", "sprinkles"), (r"\bSprinkleth\b", "Sprinkles"),
    (r"\bstablisheth\b", "stablishes"), (r"\bStablisheth\b", "Stablishes"),
    (r"\bstaggereth\b", "staggers"), (r"\bStaggereth\b", "Staggers"),
    (r"\bstayeth\b", "stays"), (r"\bStayeth\b", "Stays"),
    (r"\bstealeth\b", "steals"), (r"\bStealeth\b", "Steals"),
    (r"\bsteppeth\b", "steps"), (r"\bSteppeth\b", "Steps"),
    (r"\bsticketh\b", "sticks"), (r"\bSticketh\b", "Sticks"),
    (r"\bstillest\b", "still"), (r"\bStillest\b", "Still"),
    (r"\bstilleth\b", "stills"), (r"\bStilleth\b", "Stills"),
    (r"\bstingeth\b", "stings"), (r"\bStingeth\b", "Stings"),
    (r"\bstinketh\b", "stinks"), (r"\bStinketh\b", "Stinks"),
    (r"\bstonest\b", "stone"), (r"\bStonest\b", "Stone"),
    (r"\bstoodest\b", "stood"), (r"\bStoodest\b", "Stood"),
    (r"\bstoopeth\b", "stoops"), (r"\bStoopeth\b", "Stoops"),
    (r"\bstoppeth\b", "stops"), (r"\bStoppeth\b", "Stops"),
    (r"\bstraiteneth\b", "straitens"), (r"\bStraiteneth\b", "Straitens"),
    (r"\bstrengthenedst\b", "strengthened"), (r"\bStrengthenedst\b", "Strengthened"),
    (r"\bstrengtheneth\b", "strengthens"), (r"\bStrengtheneth\b", "Strengthens"),
    (r"\bstretchedst\b", "stretched"), (r"\bStretchedst\b", "Stretched"),
    (r"\bstretchest\b", "stretch"), (r"\bStretchest\b", "Stretch"),
    (r"\bstretcheth\b", "stretches"), (r"\bStretcheth\b", "Stretches"),
    (r"\bstriketh\b", "strikes"), (r"\bStriketh\b", "Strikes"),
    (r"\bstriveth\b", "strives"), (r"\bStriveth\b", "Strives"),
    (r"\bstudieth\b", "studies"), (r"\bStudieth\b", "Studies"),
    (r"\bstumbleth\b", "stumbles"), (r"\bStumbleth\b", "Stumbles"),
    (r"\bsubduedst\b", "subdued"), (r"\bSubduedst\b", "Subdued"),
    (r"\bsubdueth\b", "subdues"), (r"\bSubdueth\b", "Subdues"),
    (r"\bsucceedest\b", "succeed"), (r"\bSucceedest\b", "Succeed"),
    (r"\bsufferest\b", "suffer"), (r"\bSufferest\b", "Suffer"),
    (r"\bsufficeth\b", "suffices"), (r"\bSufficeth\b", "Suffices"),
    (r"\bsupplieth\b", "supplies"), (r"\bSupplieth\b", "Supplies"),
    (r"\bswalloweth\b", "swallows"), (r"\bSwalloweth\b", "Swallows"),
    (r"\bswimmest\b", "swim"), (r"\bSwimmest\b", "Swim"),
    (r"\bswimmeth\b", "swims"), (r"\bSwimmeth\b", "Swims"),
    (r"\btalkest\b", "talk"), (r"\bTalkest\b", "Talk"),
    (r"\btarriest\b", "tarry"), (r"\bTarriest\b", "Tarry"),
    (r"\btarrieth\b", "tarries"), (r"\bTarrieth\b", "Tarries"),
    (r"\btasteth\b", "tastes"), (r"\bTasteth\b", "Tastes"),
    (r"\btelleth\b", "tells"), (r"\bTelleth\b", "Tells"),
    (r"\btempteth\b", "tempts"), (r"\bTempteth\b", "Tempts"),
    (r"\btendeth\b", "tends"), (r"\bTendeth\b", "Tends"),
    (r"\bterrifiest\b", "terrify"), (r"\bTerrifiest\b", "Terrify"),
    (r"\btestifiedst\b", "testified"), (r"\bTestifiedst\b", "Testified"),
    (r"\btestifieth\b", "testifies"), (r"\bTestifieth\b", "Testifies"),
    (r"\bthinketh\b", "thinks"), (r"\bThinketh\b", "Thinks"),
    (r"\bthirsteth\b", "thirsts"), (r"\bThirsteth\b", "Thirsts"),
    (r"\bthoughtest\b", "thought"), (r"\bThoughtest\b", "Thought"),
    (r"\bthresheth\b", "threshes"), (r"\bThresheth\b", "Threshes"),
    (r"\bthrewest\b", "threw"), (r"\bThrewest\b", "Threw"),
    (r"\bthrusteth\b", "thrusts"), (r"\bThrusteth\b", "Thrusts"),
    (r"\bthundereth\b", "thunders"), (r"\bThundereth\b", "Thunders"),
    (r"\btillest\b", "till"), (r"\bTillest\b", "Till"),
    (r"\btilleth\b", "tills"), (r"\bTilleth\b", "Tills"),
    (r"\btookest\b", "took"), (r"\bTookest\b", "Took"),
    (r"\btransgressest\b", "transgress"), (r"\bTransgressest\b", "Transgress"),
    (r"\btransgresseth\b", "transgresses"), (r"\bTransgresseth\b", "Transgresses"),
    (r"\btravailest\b", "travail"), (r"\bTravailest\b", "Travail"),
    (r"\btravaileth\b", "travails"), (r"\bTravaileth\b", "Travails"),
    (r"\btravelleth\b", "travels"), (r"\bTravelleth\b", "Travels"),
    (r"\btreasurest\b", "treasure"), (r"\bTreasurest\b", "Treasure"),
    (r"\btrickleth\b", "trickles"), (r"\bTrickleth\b", "Trickles"),
    (r"\btriest\b", "try"), (r"\bTriest\b", "Try"),
    (r"\btrieth\b", "tries"), (r"\bTrieth\b", "Tries"),
    (r"\btrimmest\b", "trim"), (r"\bTrimmest\b", "Trim"),
    (r"\btroubledst\b", "troubled"), (r"\bTroubledst\b", "Troubled"),
    (r"\btroublest\b", "trouble"), (r"\bTroublest\b", "Trouble"),
    (r"\btrustedst\b", "trusted"), (r"\bTrustedst\b", "Trusted"),
    (r"\buncovereth\b", "uncovers"), (r"\bUncovereth\b", "Uncovers"),
    (r"\bupbraideth\b", "upbraids"), (r"\bUpbraideth\b", "Upbraids"),
    (r"\bupholdest\b", "uphold"), (r"\bUpholdest\b", "Uphold"),
    (r"\bupholdeth\b", "upholds"), (r"\bUpholdeth\b", "Upholds"),
    (r"\busest\b", "use"), (r"\bUsest\b", "Use"),
    (r"\buseth\b", "uses"), (r"\bUseth\b", "Uses"),
    (r"\bvaluest\b", "value"), (r"\bValuest\b", "Value"),
    (r"\bvisiteth\b", "visits"), (r"\bVisiteth\b", "Visits"),
    (r"\bvomiteth\b", "vomits"), (r"\bVomiteth\b", "Vomits"),
    (r"\bvowedst\b", "vowed"), (r"\bVowedst\b", "Vowed"),
    (r"\bvowest\b", "vow"), (r"\bVowest\b", "Vow"),
    (r"\bvoweth\b", "vows"), (r"\bVoweth\b", "Vows"),
    (r"\bwakeneth\b", "wakens"), (r"\bWakeneth\b", "Wakens"),
    (r"\bwaketh\b", "wakes"), (r"\bWaketh\b", "Wakes"),
    (r"\bwalkedst\b", "walked"), (r"\bWalkedst\b", "Walked"),
    (r"\bwanderest\b", "wander"), (r"\bWanderest\b", "Wander"),
    (r"\bwandereth\b", "wanders"), (r"\bWandereth\b", "Wanders"),
    (r"\bwanteth\b", "wants"), (r"\bWanteth\b", "Wants"),
    (r"\bwarmeth\b", "warms"), (r"\bWarmeth\b", "Warms"),
    (r"\bwarreth\b", "wars"), (r"\bWarreth\b", "Wars"),
    (r"\bwashest\b", "wash"), (r"\bWashest\b", "Wash"),
    (r"\bwasteth\b", "wastes"), (r"\bWasteth\b", "Wastes"),
    (r"\bwatcheth\b", "watches"), (r"\bWatcheth\b", "Watches"),
    (r"\bwateredst\b", "watered"), (r"\bWateredst\b", "Watered"),
    (r"\bwaterest\b", "water"), (r"\bWaterest\b", "Water"),
    (r"\bwatereth\b", "waters"), (r"\bWatereth\b", "Waters"),
    (r"\bwavereth\b", "wavers"), (r"\bWavereth\b", "Wavers"),
    (r"\bwaxeth\b", "waxes"), (r"\bWaxeth\b", "Waxes"),
    (r"\bweakeneth\b", "weakens"), (r"\bWeakeneth\b", "Weakens"),
    (r"\bwearieth\b", "wearies"), (r"\bWearieth\b", "Wearies"),
    (r"\bweavest\b", "weave"), (r"\bWeavest\b", "Weave"),
    (r"\bweepest\b", "weep"), (r"\bWeepest\b", "Weep"),
    (r"\bweigheth\b", "weighs"), (r"\bWeigheth\b", "Weighs"),
    (r"\bwhirleth\b", "whirls"), (r"\bWhirleth\b", "Whirls"),
    (r"\bwilleth\b", "wills"), (r"\bWilleth\b", "Wills"),
    (r"\bwinketh\b", "winks"), (r"\bWinketh\b", "Winks"),
    (r"\bwinneth\b", "wins"), (r"\bWinneth\b", "Wins"),
    (r"\bwinnoweth\b", "winnows"), (r"\bWinnoweth\b", "Winnows"),
    (r"\bwipeth\b", "wipes"), (r"\bWipeth\b", "Wipes"),
    (r"\bwithdrawest\b", "withdraw"), (r"\bWithdrawest\b", "Withdraw"),
    (r"\bwithheldest\b", "withheld"), (r"\bWithheldest\b", "Withheld"),
    (r"\bwithholdeth\b", "withholds"), (r"\bWithholdeth\b", "Withholds"),
    (r"\bwitnesseth\b", "witnesses"), (r"\bWitnesseth\b", "Witnesses"),
    (r"\bwotteth\b", "knows"), (r"\bWotteth\b", "Knows"),
    (r"\bwoundedst\b", "wounded"), (r"\bWoundedst\b", "Wounded"),
    (r"\bwoundeth\b", "wounds"), (r"\bWoundeth\b", "Wounds"),
    (r"\bwritest\b", "write"), (r"\bWritest\b", "Write"),
    (r"\bwriteth\b", "writes"), (r"\bWriteth\b", "Writes"),
    (r"\bwrongeth\b", "wrongs"), (r"\bWrongeth\b", "Wrongs"),
    (r"\byieldeth\b", "yields"), (r"\bYieldeth\b", "Yields"),
    (r"\b(you|You) meetest\b", r"\1 meet"),
]


ALL_PATTERN_GROUPS: list[list[tuple[str, str]]] = [
    PRONOUN_VERB_PAIRS,
    THINE_PREDICATE,
    THINE_BEFORE_VOWEL_OR_H,
    THINE_OWN,
    THINE_FALLTHROUGH,
    MINE_ATTRIBUTIVE,
    AUX_VERBS,
    ART_AFTER_2P_CONTEXT,
    VERB_ENDINGS,
    VERB_ENDINGS_S574,
]

# Precompile every pattern once so the per-verse hot loop only calls
# match objects, not the regex compiler.
_COMPILED_GROUPS: list[list[tuple[re.Pattern, str]]] = [
    [(re.compile(pat), rep) for pat, rep in group]
    for group in ALL_PATTERN_GROUPS
]

# Fast prefilter — a single regex that matches ANY archaic marker.
# If the prefilter doesn't fire on a verse, that verse has no archaic
# English, so we skip both the stash pass and the 250 pattern passes
# entirely. The KJV canon's archaic-density is ~30% of verses (the
# S148 audit numbers); the other 70% go through this prefilter and
# return unchanged. End-to-end runtime drops from ~48s to ~12s.
_FAST_PREFILTER = re.compile(
    r"\b(?:"
    r"thou|Thou|thee|Thee|thy|Thy|thine|Thine|ye|Ye|"
    r"hath|Hath|hast|Hast|hadst|Hadst|wast|Wast|wert|Wert|"
    r"dost|Dost|doth|Doth|didst|Didst|shalt|Shalt|"
    r"shouldst|Shouldst|shouldest|Shouldest|"
    r"wouldst|Wouldst|wouldest|Wouldest|"
    r"wilt|Wilt|mayst|Mayst|mayest|Mayest|"
    r"mightst|Mightst|mightest|Mightest|"
    r"canst|Canst|couldst|Couldst|couldest|Couldest|"
    r"mine|Mine|saith|Saith|art|Art|"
    r"\w+eth|\w+est"
    r")\b"
)
# "saith" carries an irregular pattern (ends in -aith not -eth) and is
# added to the prefilter explicitly. "art" was added then removed —
# the standalone-art modernization was rolled back after voice-gate
# (the "Our Father which art in heaven" Lord's Prayer case), so the
# prefilter no longer needs to fire on it. Verses containing "thou
# art" still match via the "thou" alternative.


def modernize_one(text: str) -> str:
    """Modernize a single verse's text. Idempotent: running twice
    produces the same result."""
    if not _FAST_PREFILTER.search(text):
        return text
    out, stash = stash_protected(text)
    for group in _COMPILED_GROUPS:
        for pat, rep in group:
            out = pat.sub(rep, out)
    out = unstash(out, stash)
    return out


# --------------------------------------------------------------------------
# Self-tests — locked in, run on import
# --------------------------------------------------------------------------
SELF_TESTS: list[tuple[str, str]] = [
    # Pronouns
    ("Thou art my Son", "You are my Son"),
    ("thou hast given", "you have given"),
    ("ye shall know", "you shall know"),
    ("Ye shall be", "You shall be"),
    ("thy God", "your God"),
    ("thee, O Yahuah", "you, O Yahuah"),
    # Thine
    ("thine eyes", "your eyes"),
    ("thine own heart", "your own heart"),
    ("thine is the kingdom", "yours is the kingdom"),
    ("Thine is the power", "Yours is the power"),
    # Mine
    ("mine eyes have seen", "my eyes have seen"),
    ("mine own heart", "my own heart"),
    # Verb endings
    ("the LORD cometh", "the LORD comes"),
    ("he that hath ears", "he that has ears"),
    ("the heaven and the earth doth declare",
     "the heaven and the earth does declare"),
    ("saith Yahuah", "says Yahuah"),
    ("falleth seven times", "falls seven times"),
    ("riseth up again", "rises up again"),
    # Aux verbs
    ("thou shalt not kill", "you shall not kill"),
    ("we shall behold", "we shall behold"),  # 'shall' is modern, untouched
    # art DELIBERATELY NOT MODERNIZED in 3rd-person-noun contexts
    # (the Lord's Prayer reads "Our Father which art in heaven" as a
    # learned KJV phrase; modernizing it produces broken English).
    ("Our Father which art in heaven", "Our Father which art in heaven"),
    # S573: every other verbal "art" reads "are", as the live text does.
    ("Lord, who art", "Lord, who are"),
    ("Where art thou?", "Where are you?"),
    ("Art thou he that should come", "Are you he that should come"),
    ("thou, Yahuah (LORD), art our father", "you, Yahuah (LORD), are our father"),
    # "art" the noun is never touched.
    ("he honoureth them that fear", "he honours them that fear"),
    ("after the art of the apothecary", "after the art of the apothecary"),
    ("prepared by the apothecaries’ art", "prepared by the apothecaries’ art"),
    ("graven by art and man’s device", "graven by art and man’s device"),
    # Sacred-name parenthetical PROTECTION (the critical case)
    (
        "I am Yahuah Rapha (the LORD that healeth thee).",
        "I am Yahuah Rapha (the LORD that healeth thee).",
    ),
    (
        "Yahuah Elohayka (the LORD thy God) brought it to me.",
        "Yahuah Elohayka (the LORD thy God) brought it to me.",
    ),
    # Genuine KJV body-text parenthetical (NOT protected — should modernize)
    (
        "(thou shalt eat unleavened bread seven days)",
        "(you shall eat unleavened bread seven days)",
    ),
    # S574: the rest of the old verb forms
    ("What aileth thee?", "What ails you?"),
    ("he that selleth corn", "he that sells corn"),
    ("Thou meetest him that rejoiceth", "You meet him that rejoices"),
    ("the best and meetest of your master's sons", "the best and meetest of your master's sons"),
    ("Japheth and Kir-haraseth and Pi-beseth", "Japheth and Kir-haraseth and Pi-beseth"),
    ("the priest gnasheth with his teeth", "the priest gnashes with his teeth"),
    ("thou fleddest", "you fled"),
    ("thou answeredst me", "you answered me"),
    ("the wind bloweth where it listeth", "the wind blows where it wills"),
    ("Considerest thou my servant", "Consider you my servant"),
    # Idempotency — already-modernized stays put
    ("you have given", "you have given"),
    ("Noah was a righteous man", "Noah was a righteous man"),
]


def run_self_tests() -> None:
    fails = []
    for src, expected in SELF_TESTS:
        actual = modernize_one(src)
        if actual != expected:
            fails.append((src, expected, actual))
    if fails:
        print(f"[selftest] FAIL ({len(fails)}/{len(SELF_TESTS)})")
        for src, exp, act in fails:
            print(f"  in:       {src!r}")
            print(f"  expected: {exp!r}")
            print(f"  actual:   {act!r}")
        sys.exit(1)
    print(f"[selftest] OK ({len(SELF_TESTS)}/{len(SELF_TESTS)})")


# --------------------------------------------------------------------------
# Main: run over canon.json
# --------------------------------------------------------------------------
def apply_tsaddiq_targets(books_by_id: dict, log: list) -> int:
    """Apply the named TSADDIQ_TARGETS verse-level edits after the
    bulk modernization pass. Returns the count of verses changed."""
    n = 0
    for book_id, ch_n, v_n, edits in TSADDIQ_TARGETS:
        book = books_by_id.get(book_id)
        if not book:
            log.append(f"[tsaddiq] MISSING book {book_id!r}")
            continue
        ch = next((c for c in book["chapters"] if c["number"] == ch_n), None)
        if not ch:
            log.append(f"[tsaddiq] MISSING {book_id} {ch_n}")
            continue
        v = next((x for x in ch["verses"] if x["number"] == v_n), None)
        if not v:
            log.append(f"[tsaddiq] MISSING {book_id} {ch_n}:{v_n}")
            continue
        before = v["text"]
        after = before
        for find, replace in edits:
            after = after.replace(find, replace)
        if after != before:
            v["text"] = after
            n += 1
            log.append(f"[tsaddiq] {book_id} {ch_n}:{v_n}")
    return n


def main() -> int:
    run_self_tests()

    print(f"[load]  {CANON_JSON_PATH}")
    with CANON_JSON_PATH.open("r", encoding="utf-8") as fh:
        doc = json.load(fh)

    books_by_id = {b["book_id"]: b for b in doc["books"]}

    # ----- bulk modernization pass --------------------------------------
    # We capture the original text per verse inside the main loop so we
    # don't need a second pass over the file to reconstruct diffs after
    # the tsaddiq pass. The tsaddiq pass runs in-place against the same
    # `v["text"]` and overwrites whatever the bulk pass produced for the
    # affected verses.
    n_books = 0
    n_chapters = 0
    n_verses = 0
    originals: dict[tuple[str, int, int], str] = {}  # (book_id, ch, vn) -> pre-modernization text

    for book in doc["books"]:
        n_books += 1
        for ch in book["chapters"]:
            n_chapters += 1
            for v in ch["verses"]:
                n_verses += 1
                before = v["text"]
                originals[(book["book_id"], ch["number"], v["number"])] = before
                after = modernize_one(before)
                if after != before:
                    v["text"] = after

    # ----- tsaddiq verse-level pass -------------------------------------
    tsaddiq_log: list[str] = []
    n_tsaddiq = apply_tsaddiq_targets(books_by_id, tsaddiq_log)

    # ----- finalize diff against captured originals ---------------------
    final_changes: list[dict] = []
    diff_samples: list[str] = []
    for book in doc["books"]:
        for ch in book["chapters"]:
            for v in ch["verses"]:
                key = (book["book_id"], ch["number"], v["number"])
                before = originals.get(key)
                if before is None or v["text"] == before:
                    continue
                final_changes.append(
                    {
                        "book_id":     book["book_id"],
                        "chapter":     ch["number"],
                        "verse":       v["number"],
                        "text_before": before,
                        "text_after":  v["text"],
                    }
                )
                if len(diff_samples) < 60:
                    diff_samples.append(
                        f"== {book['book_id']} {ch['number']}:{v['number']} ==\n"
                        f"  - {before}\n  + {v['text']}\n"
                    )
    n_changed = len(final_changes)

    # ----- write outputs ------------------------------------------------
    OUT_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUT_JSON_PATH.open("w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
    print(f"[write] {OUT_JSON_PATH}")

    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    with DIFF_PATH.open("w", encoding="utf-8") as fh:
        fh.write(
            f"S149 — Canon modernization diff (first {len(diff_samples)} of "
            f"{n_changed} changed verses)\n"
            f"Total verses scanned: {n_verses}\n"
            f"Changed verses:       {n_changed} ({100 * n_changed / n_verses:.1f}%)\n"
            f"Tsaddiq verse edits applied: {n_tsaddiq}\n"
            "\n"
        )
        if tsaddiq_log:
            fh.write("Tsaddiq pass log:\n")
            for line in tsaddiq_log:
                fh.write(f"  {line}\n")
            fh.write("\n")
        for s in diff_samples:
            fh.write(s + "\n")
    print(f"[write] {DIFF_PATH}")

    with CHANGES_PATH.open("w", encoding="utf-8") as fh:
        json.dump(
            {
                "n_books":     n_books,
                "n_chapters":  n_chapters,
                "n_verses":    n_verses,
                "n_changed":   n_changed,
                "n_tsaddiq":   n_tsaddiq,
                "changes":     final_changes,
            },
            fh,
            ensure_ascii=False,
            indent=2,
        )
    print(f"[write] {CHANGES_PATH}")

    # ----- residual scan ------------------------------------------------
    residual = {
        "-eth verbs":   re.compile(r"\b\w+eth\b"),
        "-est verbs":   re.compile(r"\b\w+est\b"),
        "thou":         re.compile(r"\b[Tt]hou\b"),
        "thee":         re.compile(r"\b[Tt]hee\b"),
        "thy":          re.compile(r"\b[Tt]hy\b"),
        "thine":        re.compile(r"\b[Tt]hine\b"),
        "ye (pronoun)": re.compile(r"\b[Yy]e\b"),
        "hath":         re.compile(r"\b[Hh]ath\b"),
        "saith":        re.compile(r"\b[Ss]aith\b"),
    }
    all_texts = [v["text"] for b in doc["books"] for c in b["chapters"] for v in c["verses"]]
    print()
    print("=== POST-MODERNIZATION RESIDUAL SCAN ===")
    for name, pat in residual.items():
        matches = []
        for t in all_texts:
            if pat.search(t):
                matches.append(t)
        cnt = len(matches)
        pct = 100 * cnt / max(1, len(all_texts))
        print(f"  {name:18s} {cnt:5d} verses ({pct:.2f}%)")
        # Sample residuals so we can audit them
        if cnt and cnt <= 10:
            for t in matches[:5]:
                m = pat.search(t)
                if m:
                    s = max(0, m.start() - 20)
                    e = min(len(t), m.end() + 20)
                    print(f"     sample: ...{t[s:e]}...")

    print()
    print("[done] modernization summary")
    print(f"  books:    {n_books}")
    print(f"  chapters: {n_chapters}")
    print(f"  verses:   {n_verses}")
    print(f"  changed:  {n_changed} ({100 * n_changed / n_verses:.1f}%)")
    print(f"  tsaddiq:  {n_tsaddiq}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

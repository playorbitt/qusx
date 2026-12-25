import json
import os

_DIR = os.path.dirname(os.path.abspath(__file__))

surah_index = json.load(open(os.path.join(_DIR, 'surah_index.json'), encoding='utf-8'))  # 114 entries: num, name, nameArabic, ayahCount
surah_index_json = json.dumps(surah_index, ensure_ascii=False)

# QPC V2 glyph data (Tarteel QUL, "QPC V2 Glyph - Word by Word"): for each
# surah:ayah, an array of per-word glyph characters in the KFGQPC V2 mushaf
# font's private-use-area encoding — position N is QUSX word position N,
# and the trailing extra entry (beyond QUSX's real word count) is the
# ornamental ayah-end number glyph baked into the font itself, matching a
# real mushaf page rather than our own drawn ayah-pin circle.
glyph_v2_json = open(os.path.join(_DIR, 'qpc_v2_glyphs.json'), encoding='utf-8').read()
# QPC V1 glyph codes (same shape as V2) — harvested from Quran.com API
# word_fields=code_v1; pairs with per-page QCF V1 fonts.
glyph_v1_json = open(os.path.join(_DIR, 'qpc_v1_glyphs.json'), encoding='utf-8').read()

# All 36 reciter configs available in the QUA dataset (hetchyy/quranic-
# universal-ayahs), with a readable display name for each — the raw HF
# config slugs are source-tagged machine names (e.g. "..._mp3quran",
# "..._tarteel", "..._qdc"), not meant for display.
reciters = json.load(open(os.path.join(_DIR, 'reciters.json'), encoding='utf-8'))
# Local Al-Hadr juz pack (canonical word alignments + offline opus) — tested
# against the OnX release; appears first in the picker.
# Word-timed local packs: ./local_alhadr/ (Al-Hadr) and ./local_para/ (Para recitation).
reciters = [["local_alhadr", "وِرْد"], ["local_para", "رِحْلَة"]] + reciters
reciters_json = json.dumps(reciters, ensure_ascii=False)

# Per-surah ayah-count deltas across qira'at/riwayah numbering traditions
# (Warsh, Qalun, Ad-Duri, Shu'bah — QUSX's "pilot" traditions; see usxv2's
# data/diff-report.json), only for the 55 surahs where a tradition's count
# actually differs from Hafs/Kufi. QUSX's own pilot text/audio isn't
# synced to this app's Hafs-indexed recitation timing, so this is a
# display-only numbering comparison, not a full alternate-tradition read.
tradition_diffs = json.load(open(os.path.join(_DIR, 'tradition_diffs.json'), encoding='utf-8'))
tradition_diffs_json = json.dumps(tradition_diffs, ensure_ascii=False)

html = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<script>
  if (/^\/p[1-9]\d{0,2}\/$/i.test(location.pathname)) {
    history.replaceState(history.state,'',location.pathname.slice(0,-1)+location.search+location.hash);
  }
</script>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>القرآن الكريم — Follow Along</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%230e7c86'/%3E%3Ctext x='32' y='45' font-size='34' text-anchor='middle' fill='white' font-family='serif'%3E%D9%82%3C/text%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Amiri+Quran&family=Harmattan:wght@400;500;600;700&family=Lateef:wght@400;500;600;700&family=Mirza:wght@400;500;600;700&family=Noto+Naskh+Arabic:wght@400;500;600&family=Noto+Nastaliq+Urdu:wght@400;500;600&family=Scheherazade+New:wght@400;700&display=swap" rel="stylesheet">
<script>
  // Applied before first paint: explicit localStorage choice wins; otherwise
  // default to light (Madani parchment). Dark is available via the toggle.
  (function () {
    var saved = localStorage.getItem('quran-theme');
    var theme = saved || 'light';
    document.documentElement.setAttribute('data-theme', theme);
  })();
</script>
<style>
  /* Madani mushaf system. Light = cream parchment; dark = dim parchment +
     light ink (not just a green room with the same cream page). */
  :root {
    --reader-size: 32px;
    --reader-leading: 1.42;
    --bg: #090b0d;
    --bg-mid: #101318;
    --surface: #15191e;
    --surface-2: #1b2026;
    --chrome: rgba(13, 16, 20, 0.94);
    --border: #2b323a;
    --text: #f0ede5;
    --text-muted: #9fa6ad;
    --accent: #d8b861;
    --accent-2: #b99338;
    --accent-soft: rgba(216, 184, 97, 0.16);
    --frame: #bfa253;
    --frame-inner: #657a70;
    --page: #111418;
    --page-edge: #1b2025;
    --ink: #f3f0e8;
    --ink-muted: #8f969d;
    --shadow: 0 18px 54px rgba(0,0,0,0.48);
    --bg-glow: rgba(216, 184, 97, 0.045);
    --page-grain: rgba(255,255,255,0.012);
    --page-sheen: rgba(255,255,255,0.022);
  }
  :root[data-theme="light"] {
    --bg: #d9c9a8;
    --bg-mid: #e2d4b6;
    --surface: #f4ecd8;
    --surface-2: #efe4cc;
    --chrome: rgba(244, 236, 216, 0.94);
    --border: #c9b88a;
    --text: #1c1810;
    --text-muted: #6a6254;
    --accent: #9a7a28;
    --accent-2: #7a5f1e;
    --accent-soft: rgba(154, 122, 40, 0.16);
    --frame: #a8872e;
    --frame-inner: #2f5d45;
    --page: #f4ecd8;
    --page-edge: #e5d7b8;
    --ink: #1c1810;
    --ink-muted: #6a6254;
    --shadow: 0 12px 36px rgba(40, 30, 12, 0.18);
    --bg-glow: rgba(154, 122, 40, 0.12);
    --page-grain: rgba(80, 60, 20, 0.015);
    --page-sheen: rgba(255,255,255,0.18);
  }
  /* UthmanicHafs (QPC) is kept for bismillah / morph tips, but Letter/Word
     mode prefers Scheherazade New: UthmanicHafs Ver18 paints U+06DF/U+06E0
     (small high rounded zero on silent alif, etc.) as a wide spacing
     dotted-circle tofu instead of a combining sifr above the base letter.
     Scheherazade shapes those marks correctly. QCF mushaf glyph fonts stay
     Mushaf-mode only — each "character" is a whole precomposed word. */
  @font-face {
    font-family: 'UthmanicHafs';
    src: url('https://verses.quran.foundation/fonts/quran/hafs/uthmanic_hafs/UthmanicHafs1Ver18.woff2') format('woff2');
    font-display: swap;
  }
  /* IndoPak / Nastaleeq print faces (Unicode — no per-page PUA glyph map). */
  @font-face {
    font-family: 'IndoPakNastaleeq';
    src: url('https://static-cdn.tarteel.ai/qul/fonts/nastaleeq/Hanafi/normal-v4.2.2/with-waqf-lazmi/font.woff2') format('woff2');
    font-display: swap;
  }
  @font-face {
    font-family: 'KFGQPCNastaleeq';
    src: url('https://static-cdn.tarteel.ai/qul/fonts/nastaleeq/KFGQPCNastaleeq-Regular.woff2') format('woff2');
    font-display: swap;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    background:
      radial-gradient(ellipse 1000px 560px at 50% -8%, var(--bg-glow), transparent),
      linear-gradient(180deg, var(--bg-mid) 0%, var(--bg) 55%, var(--bg) 100%);
    color: var(--text);
    font-family: "Segoe UI", "Traditional Arabic", Tahoma, sans-serif;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 16px 12px 108px;
    transition: background-color 0.25s, color 0.25s;
  }
  .brand {
    text-align: center;
    margin: 2px 0 12px;
  }
  .brand-ar {
    display: block;
    font-family: 'UthmanicHafs', "Traditional Arabic", "Scheherazade New", serif;
    font-size: 30px;
    color: var(--accent);
    line-height: 1.35;
    margin: 0;
    text-shadow: 0 1px 0 color-mix(in srgb, var(--frame) 25%, transparent);
  }
  .brand-en {
    display: block;
    font-size: 10px;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: var(--text-muted);
    margin-top: 3px;
    opacity: 0.9;
  }
  .about-wrap {
    margin: 2px 0 10px;
    text-align: center;
    max-width: 520px;
  }
  .about-wrap summary {
    cursor: pointer;
    list-style: none;
    font-size: 11px;
    color: var(--text-muted);
    letter-spacing: 0.06em;
  }
  .about-wrap summary::-webkit-details-marker { display: none; }
  .about-wrap summary:hover { color: var(--accent); }
  .about-wrap[open] summary { margin-bottom: 6px; color: var(--accent); }
  .subtitle {
    color: var(--text-muted);
    font-size: 12px;
    margin: 0;
    text-align: center;
    line-height: 1.55;
  }
  .subtitle a { color: var(--accent); text-decoration: none; }
  .verses {
    width: 100%;
    max-width: 820px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .verse {
    background: var(--page);
    color: var(--ink);
    border: 1px solid var(--page-edge);
    border-radius: 8px;
    padding: 22px 24px;
    box-shadow: var(--shadow);
    transition: border-color 0.2s;
    cursor: pointer;
    direction: rtl;
  }
  .verse:hover { border-color: var(--frame); }
  .verse.active { border-color: var(--frame); box-shadow: 0 0 0 1px var(--frame), var(--shadow); }
  .verse-num {
    display: inline-block;
    font-size: 11px;
    color: var(--ink-muted);
    font-family: "Scheherazade New", serif;
    margin-bottom: 10px;
    direction: ltr;
  }

  /* QUSX milestone-pin styling — matches usxv2/viewer/viewer.html's own
     visual convention (a rule + label marking where a boundary axis
     actually falls, and an inline circular pin for the ayah marker) rather
     than a flat text label bolted onto the verse number. juz/hizb/rub/page
     are boundary axes, not per-ayah facts, so they render as BREAKS between
     verses (only when the value actually changes), not repeated on every
     single verse. */
  .qusx-break {
    direction: ltr;
    display: flex;
    align-items: center;
    gap: 8px;
    margin: 4px 4px 10px;
    width: 100%;
    max-width: 820px;
  }
  .qusx-break .ln { flex: 1; height: 1px; background: var(--frame); opacity: 0.45; }
  .qusx-break .lbl {
    font-family: "Scheherazade New", serif;
    font-size: 11px;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--frame);
    white-space: nowrap;
  }
  .qusx-break.page .lbl { color: var(--accent); }
  .qusx-break.minor { margin: 2px 4px 6px; opacity: 0.55; }
  .qusx-break.minor .lbl { font-size: 10px; }
  .ayah-pin {
    display: inline-flex;
    flex: 0 0 auto;
    align-items: center;
    justify-content: center;
    min-width: 1.55em;
    height: 1.55em;
    margin: 0 0.28em;
    border: 1.5px solid var(--frame);
    border-radius: 50%;
    font-family: "Scheherazade New", "Traditional Arabic", serif;
    font-size: 0.42em;
    color: var(--ink);
    -webkit-text-fill-color: var(--ink);
    background:
      radial-gradient(circle at 50% 45%, transparent 55%, var(--accent-soft) 56%),
      var(--page);
    vertical-align: 0.18em;
    box-shadow: inset 0 0 0 1px rgba(184, 149, 58, 0.35);
  }
  .mushaf-num-glyph {
    display: inline-block;
    flex: 0 0 auto;
    color: var(--frame);
    -webkit-text-fill-color: var(--frame);
    margin: 0;
  }
  .qusx-ruku {
    direction: ltr;
    width: 100%;
    max-width: 820px;
    text-align: center;
    margin: 2px 4px 8px;
    font-family: "Scheherazade New", serif;
    font-size: 11px;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--frame-inner);
    opacity: 0.85;
  }
  .bismillah {
    width: 100%;
    text-align: center;
    font-family: 'UthmanicHafs', "Traditional Arabic", "Scheherazade New", serif;
    font-size: calc(var(--reader-size) * .88);
    line-height: 1.55;
    color: var(--frame);
    margin: 8px 4px 20px;
    padding: 10px 8px 14px;
    overflow: visible;
    border-bottom: 1px solid rgba(184, 149, 58, 0.28);
  }
  .bismillah .bismillah-word {
    display: inline;
    cursor: pointer;
    border-radius: 4px;
    padding: 2px 3px;
    transition: color 0.15s, background 0.15s, box-shadow 0.15s;
  }
  .qusx-line-break { flex-basis: 100%; height: 0; }
  .sajda-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-family: "Scheherazade New", serif;
    font-size: 11px;
    padding: 3px 10px;
    border-radius: 999px;
    border: 1px solid var(--frame);
    color: var(--frame);
    background: var(--accent-soft);
    margin-left: 8px;
    direction: ltr;
  }
  .verse-text {
    font-family: 'Scheherazade New', "Traditional Arabic", 'UthmanicHafs', serif;
    font-size: var(--reader-size);
    line-height: var(--reader-leading);
    letter-spacing: 0;
    word-spacing: 0;
    font-kerning: normal;
    font-variant-ligatures: common-ligatures contextual;
    font-feature-settings: "kern" 1, "liga" 1, "calt" 1, "rlig" 1;
    color: var(--ink);
  }
  /* Mushaf mode: real KFGQPC V2 mushaf font (one precomposed glyph per
     word, per-page font file — loaded dynamically per page number), the
     same edition QUSX's own `layout` attribute references — rendered as
     ONE CONTINUOUS FLOWING PAGE, not per-verse cards: a real mushaf has no
     visual break between verses, so words from consecutive ayahs share
     the same line right up to QUSX's actual line-break positions.
     Full lines are edge-to-edge via flex space-between so the visual left
     of the page aligns like a printed mushaf. True kashida shaping still
     isn't available; this only redistributes inter-word space. Single-token
     lines keep natural width (`.is-short`). */
  .mushaf-pages {
    display: none;
    width: 100%;
    max-width: 820px;
    flex-direction: column;
    gap: 18px;
  }
  .mushaf-pages.page-mode {
    gap: 0;
  }
  .mushaf-pages.page-mode .mushaf-page {
    display: none;
  }
  .mushaf-pages.page-mode .mushaf-page.is-visible {
    display: block;
    animation: pageIn 0.28s ease;
  }
  @keyframes pageIn {
    from { opacity: 0.55; transform: translateY(6px); }
    to { opacity: 1; transform: none; }
  }
  .page-nav {
    display: none;
    align-items: center;
    justify-content: center;
    gap: 12px;
    margin: 6px 0 10px;
    padding: 6px 12px;
    font-family: "Scheherazade New", "Traditional Arabic", serif;
    color: var(--frame);
    background: color-mix(in srgb, var(--chrome) 88%, transparent);
    border: 1px solid color-mix(in srgb, var(--frame) 28%, transparent);
    border-radius: 999px;
  }
  .page-nav.visible { display: flex; }
  .page-nav button {
    background: transparent;
    border: 1px solid color-mix(in srgb, var(--frame) 40%, transparent);
    color: var(--frame);
    border-radius: 50%;
    width: 30px;
    height: 30px;
    padding: 0;
    font-size: 18px;
    cursor: pointer;
    line-height: 1;
    transition: background 0.15s, border-color 0.15s, transform 0.12s;
  }
  .page-nav button:hover:not(:disabled) {
    background: color-mix(in srgb, var(--frame) 14%, transparent);
    transform: scale(1.04);
  }
  .page-nav button:disabled { opacity: 0.32; cursor: default; }
  .page-nav .page-label {
    font-size: 12px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    min-width: 8em;
    text-align: center;
    color: var(--ink-muted);
  }
  .mushaf-page {
    --page-ink: var(--ink);
    position: relative;
    /* visible: QCF / Uthmani glyphs (meem, nuun, etc.) overhang the em box */
    overflow: visible;
    background:
      linear-gradient(180deg, var(--page-sheen), transparent 40%),
      repeating-linear-gradient(
        0deg,
        transparent,
        transparent 2px,
        var(--page-grain) 2px,
        var(--page-grain) 3px
      ),
      linear-gradient(165deg, var(--page) 0%, var(--page-edge) 100%);
    color: var(--ink);
    border: 2px solid var(--frame);
    border-radius: 6px;
    padding: 22px 22px 28px;
    box-shadow:
      inset 0 0 0 1px var(--frame-inner),
      inset 0 0 0 4px var(--page),
      inset 0 0 0 5px color-mix(in srgb, var(--frame) 55%, transparent),
      var(--shadow);
  }
  .mushaf-page-header {
    direction: ltr;
    text-align: center;
    font-family: "Scheherazade New", "Traditional Arabic", serif;
    font-size: 12px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--frame);
    margin-bottom: 14px;
    padding-bottom: 8px;
    border-bottom: 1px solid color-mix(in srgb, var(--frame) 32%, transparent);
  }

  /* The opt-in DigitalKhatt comparison never replaces timed word elements. */
  .digital-khatt-preview {
    direction: ltr; font: 13px/1.45 "Segoe UI", sans-serif;
    color: var(--ink); margin: 0 0 14px; border: 1px solid var(--frame);
    border-radius: 8px; background: var(--page); overflow: visible;
  }
  .digital-khatt-preview > summary {
    cursor: pointer; padding: 10px 14px; color: var(--ink); font-weight: 600;
  }
  .digital-khatt-preview[open] > summary { border-bottom: 1px solid var(--frame); }
  .digital-khatt-preview > p { margin: 8px 14px; color: var(--ink-muted); }
  .digital-khatt-body {
    padding: 10px 12px 18px; direction: rtl; font-size: var(--reader-size);
    font-family: 'UthmanicHafs', 'Scheherazade New', serif;
    line-height: 1.75; color: var(--ink); overflow: visible;
  }
  .digital-khatt-body dk-text {
    display: block; box-sizing: border-box; width: 100%; max-width: 100%;
    margin-block: 0.12em; color: inherit;
  }
  .digital-khatt-body .dk-short { text-align: center; }
  .digital-khatt-preview[aria-busy="true"] .digital-khatt-body { display: none; }
  .mushaf-text {
    direction: rtl;
    font-size: var(--reader-size);
    line-height: var(--reader-leading);
    letter-spacing: 0;
    text-align: start;
    color: var(--ink);
    max-width: 100%;
    overflow: visible;
    padding-inline: 2px;
  }
  .mushaf-line {
    display: flex;
    flex-wrap: nowrap;
    align-items: baseline;
    justify-content: space-between;
    direction: rtl;
    width: 100%;
    max-width: 100%;
    overflow: visible;
    box-sizing: border-box;
    padding-block: 0.18em;
  }
  .mushaf-line.is-short {
    justify-content: flex-start;
    gap: 0.35em;
  }
  /* Letter/Word hybrid: same page/line shell as Mushaf, but real Unicode
     letters (Scheherazade) so phoneme highlighting + Quranic marks work. */
  .mushaf-text.with-letters {
    font-family: 'Scheherazade New', "Traditional Arabic", 'UthmanicHafs', serif;
  }
  .mushaf-text.is-nastaleeq {
    font-size: var(--reader-size);
    line-height: var(--reader-leading);
  }
  .mushaf-line .word {
    display: inline-block;
    flex: 0 1 auto;
    white-space: nowrap;
    /* Do not clip glyph overhang (meem bowls, nuun tails, dots). */
    overflow: visible;
    min-width: 0;
  }
  /* All reading modes inherit the selected QUSX layout's authentic
     line composition: exact word membership, full-line justification and
     short-line treatment. Do not centre or force-align Unicode text. */
  .mushaf-line .word .letter {
    display: inline;
    margin: 0;
    padding: 0;
    letter-spacing: 0;
    word-spacing: 0;
    font-kerning: normal;
    font-variant-ligatures: common-ligatures contextual;
    font-feature-settings: "kern" 1, "liga" 1, "calt" 1, "rlig" 1;
  }
  .letter.mark-only {
    display: inline-block;
    width: 0;
    height: 0;
    overflow: hidden;
    padding: 0;
    margin: 0;
    border: 0;
    font-size: 0;
    line-height: 0;
    vertical-align: baseline;
  }
  .mushaf-glyph {
    display: inline-block;
    flex: 0 0 auto;
    border-radius: .18em;
    padding: 0;
    margin: 0;
    overflow: visible;
    transition: color 0.15s, text-shadow 0.15s, background 0.15s, box-shadow 0.15s;
    cursor: pointer;
  }
  .letter {
    margin: 0;
    padding: 0;
    letter-spacing: 0;
    word-spacing: 0;
    transition: color 0.08s, text-shadow 0.1s;
  }
  /* Active phoneme (Letter mode): soft tint + light glow. */
  .letter.lit {
    color: var(--accent);
    background: transparent;
    border-radius: 0;
    text-shadow: 0 0 5px color-mix(in srgb, var(--accent) 50%, transparent);
    filter: none;
  }
  .word {
    display: inline; /* preserve Arabic shaping and immutable line metrics */
    border-radius: .18em;
    padding: 0;
    box-decoration-break: clone;
    -webkit-box-decoration-break: clone;
    transition: box-shadow 0.15s, text-shadow 0.15s, color 0.15s, background 0.15s;
  }
  .word:hover { box-shadow: 0 0 0 1px rgba(184, 149, 58, 0.35); }
  /* Defaults overridden per follow-mode-* on body. */
  .word.active-word,
  .mushaf-glyph.active-word,
  .bismillah .bismillah-word.active-word {
    filter: none;
    transition: background 0.18s ease, color 0.18s ease, box-shadow 0.18s ease, text-shadow 0.12s ease;
  }
  /* Word mode: light boxed highlight in the accent color. */
  body.follow-mode-word .word.active-word,
  body.follow-mode-word .mushaf-glyph.active-word,
  body.follow-mode-word .bismillah .bismillah-word.active-word {
    background: var(--accent-soft);
    color: var(--accent);
    text-shadow: none;
    box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--accent) 30%, transparent);
  }
  /* Letter mode: very light word wash; current letter keeps its glow. */
  body.follow-mode-letter .word.active-word,
  body.follow-mode-letter .bismillah .bismillah-word.active-word {
    background: color-mix(in srgb, var(--accent) 11%, transparent);
    color: inherit;
    text-shadow: none;
    box-shadow: none;
  }
  /* Mushaf: same light box as word mode for the active glyph. */
  body.follow-mode-mushaf .mushaf-glyph.active-word,
  body.follow-mode-mushaf .bismillah .bismillah-word.active-word {
    background: var(--accent-soft);
    color: var(--accent);
    text-shadow: none;
    box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--accent) 30%, transparent);
  }
  .controls {
    position: fixed;
    bottom: 12px;
    left: 50%;
    width: min(840px, calc(100% - 24px));
    transform: translateX(-50%);
    background: color-mix(in srgb, var(--chrome) 94%, transparent);
    backdrop-filter: blur(22px) saturate(1.15);
    border: 1px solid color-mix(in srgb, var(--border) 86%, transparent);
    border-radius: 18px;
    padding: 7px 10px 9px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
    z-index: 40;
    box-shadow: 0 14px 44px rgba(0,0,0,.22);
    transition: transform .32s cubic-bezier(.2,.8,.2,1), opacity .24s ease;
  }
  .controls.is-concealed {
    transform: translate(-50%, calc(100% + 28px));
    opacity: 0;
    pointer-events: none;
  }
  .controls-reveal {
    position: fixed;
    z-index: 39;
    bottom: 9px;
    left: 50%;
    transform: translateX(-50%) translateY(18px);
    width: 44px;
    height: 28px;
    border: 1px solid color-mix(in srgb, var(--border) 75%, transparent);
    border-radius: 999px;
    background: color-mix(in srgb, var(--chrome) 94%, transparent);
    color: var(--text-muted);
    opacity: 0;
    pointer-events: none;
    transition: opacity .2s, transform .25s;
    cursor: pointer;
  }
  .controls-reveal.show {
    opacity: .86;
    pointer-events: auto;
    transform: translateX(-50%) translateY(0);
  }
  .transport-btn {
    width: 30px;
    height: 30px;
    flex: 0 0 auto;
    border: 0;
    border-radius: 50%;
    background: transparent;
    color: var(--text-muted);
    font-size: 22px;
    line-height: 1;
    cursor: pointer;
  }
  .transport-btn:hover { color: var(--accent); background: var(--accent-soft); }
  .scrubber {
    display: flex;
    gap: 3px;
    width: 100%;
    max-width: 820px;
    overflow-x: auto;
    max-height: 28px;
    padding-bottom: 0;
  }
  .scrubber::-webkit-scrollbar { height: 2px; }
  .scrub-btn {
    flex: 1;
    min-width: 26px;
    background: color-mix(in srgb, var(--surface) 55%, transparent);
    border: 1px solid color-mix(in srgb, var(--border) 55%, transparent);
    color: var(--text);
    -webkit-text-fill-color: var(--text);
    border-radius: 3px;
    padding: 2px 2px;
    font-size: 11px;
    font-family: "Scheherazade New", serif;
    cursor: pointer;
    text-align: center;
    white-space: nowrap;
    line-height: 1.2;
    opacity: 0.92;
  }
  .scrub-btn:hover {
    border-color: var(--frame);
    color: var(--accent);
    -webkit-text-fill-color: var(--accent);
    opacity: 1;
  }
  .scrub-btn.active {
    border-color: var(--frame);
    color: var(--accent);
    -webkit-text-fill-color: var(--accent);
    background: var(--accent-soft);
    opacity: 1;
    font-weight: 600;
  }
  .controls-row { display: flex; align-items: center; gap: 8px; width: 100%; max-width: 820px; }
  .info-bar { display: flex; align-items: center; gap: 8px; min-width: 0; max-width: 140px; }
  .info-avatar {
    width: 24px; height: 24px; border-radius: 50%;
    background: var(--accent-soft); color: var(--accent);
    border: 1px solid var(--frame);
    display: flex; align-items: center; justify-content: center;
    font-size: 9px; font-weight: 700; flex-shrink: 0;
  }
  .info-text { line-height: 1.15; min-width: 0; overflow: hidden; }
  .info-name { font-size: 11px; font-weight: 600; color: var(--text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .info-meta { font-size: 9.5px; color: var(--text-muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  button.play-btn {
    background: linear-gradient(145deg, var(--accent), var(--accent-2));
    color: #1a1508;
    border: 1px solid var(--frame);
    border-radius: 50%;
    width: 34px; height: 34px;
    font-size: 13px;
    cursor: pointer;
    flex-shrink: 0;
    box-shadow: 0 2px 8px color-mix(in srgb, var(--accent) 35%, transparent);
    display: flex; align-items: center; justify-content: center;
    transition: transform 0.12s;
  }
  button.play-btn:hover { transform: scale(1.05); }
  button.play-btn:active { transform: scale(0.96); }
  .speed-select {
    flex-shrink: 0;
    background: var(--surface);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 4px 6px;
    font-size: 11px;
    font-family: "Scheherazade New", serif;
    cursor: pointer;
    max-width: 4.2rem;
  }
  .speed-select:hover, .speed-select:focus {
    border-color: var(--frame);
    outline: none;
  }
  input[type=range] { flex: 1; accent-color: var(--accent); height: 18px; }
  .time {
    font-family: "Scheherazade New", serif;
    font-size: 12px;
    color: var(--text);
    -webkit-text-fill-color: var(--text);
    min-width: 34px;
    text-align: center;
    opacity: 0.9;
  }
  .mode-toggle {
    display: flex;
    gap: 3px;
    font-size: 11px;
    flex-shrink: 0;
    border-bottom: none;
    flex-wrap: wrap;
    justify-content: center;
    padding: 2px;
    background: color-mix(in srgb, var(--surface) 70%, transparent);
    border-radius: 12px;
    border: 1px solid color-mix(in srgb, var(--border) 72%, transparent);
  }
  .mode-label {
    align-self: center;
    padding: 0 7px;
    color: var(--text-muted);
    font-size: 8px;
    font-weight: 700;
    letter-spacing: .14em;
    opacity: .72;
  }
  .mode-toggle button {
    background: transparent;
    border: none;
    border-bottom: none;
    margin-bottom: 0;
    color: var(--text-muted);
    border-radius: 9px;
    padding: 5px 11px 6px;
    cursor: pointer;
    transition: color 0.15s, background 0.15s;
  }
  .mode-toggle button:hover { color: var(--text); }
  .experience-toggle { width: min(330px, 100%); }
  .experience-toggle button { flex: 1; min-width: 0; }
  .legacy-mode-controls { display: none !important; }
  .settings-hidden { display: none !important; }
  .mode-toggle button.on {
    color: var(--accent);
    background: var(--accent-soft);
  }
  .tajweed-btn.on {
    color: #2f5d45;
    background: color-mix(in srgb, #2f5d45 14%, transparent);
  }
  :root:not([data-theme="light"]) .tajweed-btn.on {
    color: #7dba95;
    background: color-mix(in srgb, #7dba95 16%, transparent);
  }
  .tajweed-btn:disabled { opacity: 0.34; cursor: not-allowed; }
  .settings-action {
    width: 100%;
    margin-top: 3px;
    padding: 8px 10px;
    border: 1px solid var(--border);
    border-radius: 8px;
    color: var(--text-muted);
    background: transparent;
    cursor: pointer;
  }
  .settings-action:hover { color: var(--accent); border-color: var(--frame); }
  .script-row select { font-weight: 600; }
  .typography-panel {
    margin-top: 2px;
    padding: 11px 12px 12px;
    border: 1px solid color-mix(in srgb, var(--border) 82%, transparent);
    border-radius: 12px;
    background: color-mix(in srgb, var(--surface-2) 72%, transparent);
    direction: ltr;
  }
  .type-panel-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 9px;
    color: var(--text);
    font-size: 11px;
    font-weight: 650;
  }
  .type-panel-head button {
    border: 0;
    padding: 3px 6px;
    background: transparent;
    color: var(--text-muted);
    font-size: 10px;
    cursor: pointer;
  }
  .type-panel-head button:hover { color: var(--accent); }
  .type-control {
    display: grid;
    grid-template-columns: 48px minmax(100px, 1fr) 58px;
    align-items: center;
    gap: 9px;
    min-height: 34px;
    color: var(--text-muted);
    font-size: 10px;
  }
  .type-control > input[type=range] { width: 100%; margin: 0; }
  .type-control > strong { text-align: right; color: var(--accent); font-size: 10px; }
  .number-unit {
    display: flex;
    align-items: center;
    justify-content: flex-end;
    gap: 2px;
    color: var(--accent);
  }
  .number-unit input {
    width: 39px;
    padding: 3px 4px;
    border: 0;
    border-bottom: 1px solid var(--border);
    border-radius: 0;
    background: transparent;
    color: var(--accent);
    text-align: right;
    font: inherit;
    outline: none;
  }
  .number-unit input:focus { border-color: var(--accent); }
  .number-unit small { font-size: 9px; }
  .about-wrap, .credit { display: none; }
  .credit {
    color: var(--text-muted);
    font-size: 11px;
    margin-top: 18px;
    text-align: center;
    max-width: 560px;
    line-height: 1.55;
    opacity: 0.75;
  }
  .credit a { color: var(--accent); text-decoration: none; }

  .browse-bar {
    display: none;
    align-items: center;
    justify-content: center;
    gap: 16px;
    width: 100%;
    max-width: 820px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 10px 16px;
  }
  .browse-bar.on { display: flex; }
  .browse-step {
    background: transparent;
    border: 1px solid var(--border);
    color: var(--text);
    border-radius: 4px;
    width: 34px; height: 34px;
    font-size: 15px;
    cursor: pointer;
    flex-shrink: 0;
  }
  .browse-step:hover { border-color: var(--accent); color: var(--accent); }
  .browse-letter {
    font-family: 'UthmanicHafs', "Traditional Arabic", "Scheherazade New", serif;
    font-size: 40px;
    color: var(--accent);
    min-width: 60px;
    text-align: center;
  }
  .browse-meta { font-size: 11px; color: var(--text-muted); font-family: "Scheherazade New", serif; text-align: center; flex: 1; }

  .word.has-morph { cursor: help; }
  .morph-tip {
    position: fixed;
    z-index: 50;
    background: var(--page);
    color: var(--ink);
    border: 1px solid var(--frame);
    border-radius: 6px;
    padding: 10px 14px;
    font-size: 13px;
    pointer-events: none;
    opacity: 0;
    transition: opacity 0.12s;
    box-shadow: var(--shadow);
    max-width: 240px;
    direction: rtl;
  }
  .morph-tip.show { opacity: 1; }
  .morph-tip .mt-row { display: flex; justify-content: space-between; gap: 12px; margin-top: 4px; direction: ltr; }
  .morph-tip .mt-label { color: var(--ink-muted); font-size: 10.5px; text-transform: uppercase; letter-spacing: 0.04em; }
  .morph-tip .mt-arabic { font-family: 'UthmanicHafs', "Traditional Arabic", "Scheherazade New", serif; font-size: 18px; }

  /* Word inspector — a persistent panel (unlike the ephemeral hover tooltip
     above) that stays open until explicitly closed, so a learner can keep
     it visible while reading rather than re-hovering the same word. Docked
     bottom-right on wide screens; becomes a full-width bottom sheet under
     640px since there's no room for a floating corner panel there. */
  .word-inspector {
    position: fixed;
    z-index: 60;
    right: 20px;
    bottom: 100px;
    width: 280px;
    max-width: calc(100vw - 40px);
    background: var(--page);
    color: var(--ink);
    border: 1px solid var(--frame);
    border-radius: 8px;
    padding: 16px 18px;
    box-shadow: var(--shadow);
    direction: rtl;
    transform: translateY(12px);
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.15s, transform 0.15s;
  }
  .word-inspector.show { opacity: 1; transform: translateY(0); pointer-events: auto; }
  .word-inspector .wi-close {
    position: absolute;
    top: 8px; left: 8px;
    direction: ltr;
    background: transparent;
    border: none;
    color: var(--ink-muted);
    font-size: 18px;
    line-height: 1;
    cursor: pointer;
    padding: 4px;
  }
  .word-inspector .wi-close:hover { color: var(--accent); }
  .word-inspector .wi-arabic {
    font-family: 'UthmanicHafs', "Traditional Arabic", "Scheherazade New", serif;
    font-size: 32px;
    text-align: center;
    margin-bottom: 4px;
  }
  .word-inspector .wi-ref {
    direction: ltr;
    text-align: center;
    font-family: "Scheherazade New", serif;
    font-size: 11px;
    color: var(--ink-muted);
    margin-bottom: 12px;
  }
  .word-inspector .wi-row {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 12px;
    padding: 6px 0;
    border-top: 1px solid var(--page-edge);
    direction: ltr;
  }
  .word-inspector .wi-label {
    color: var(--ink-muted);
    font-size: 10.5px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    flex-shrink: 0;
  }
  .word-inspector .wi-value {
    font-family: 'UthmanicHafs', "Traditional Arabic", "Scheherazade New", serif;
    font-size: 17px;
    direction: rtl;
    text-align: right;
  }
  .word-inspector .wi-value.mono { font-family: monospace; font-size: 12px; direction: ltr; }
  .word.inspected { box-shadow: 0 0 0 2px var(--frame) !important; }
  .wi-gloss {
    direction: ltr;
    margin-top: 10px;
    padding-top: 10px;
    border-top: 1px solid var(--page-edge);
  }
  .wi-gloss-lang { display: flex; gap: 6px; margin-bottom: 8px; }
  .wi-lang-btn {
    background: transparent;
    border: 1px solid var(--page-edge);
    color: var(--ink-muted);
    border-radius: 4px;
    padding: 3px 10px;
    font-size: 11px;
    cursor: pointer;
  }
  .wi-lang-btn.on { color: var(--accent); border-color: var(--frame); background: var(--accent-soft); }
  .wi-gloss-body { font-size: 13px; color: var(--ink-muted); min-height: 18px; }
  .wi-gloss-text { color: var(--ink); font-size: 14px; margin-bottom: 4px; }
  .wi-gloss-spoken { font-size: 11px; font-style: italic; margin-bottom: 8px; }
  .wi-play-btn {
    background: var(--accent-soft);
    border: 1px solid var(--frame);
    color: var(--accent);
    border-radius: 4px;
    padding: 5px 12px;
    font-size: 12px;
    cursor: pointer;
  }
  .wi-play-btn:hover { background: var(--accent); color: var(--page); }
  @media (max-width: 640px) {
    .word-inspector {
      left: 10px; right: 10px; bottom: 96px; width: auto;
    }
    .mushaf-page {
      padding: 14px 10px 18px;
      border-width: 1.5px;
      box-shadow:
        inset 0 0 0 1px var(--frame-inner),
        inset 0 0 0 3px var(--page),
        inset 0 0 0 4px color-mix(in srgb, var(--frame) 50%, transparent),
        var(--shadow);
    }
    .mushaf-text,
    .mushaf-text.is-nastaleeq {
      font-size: var(--reader-size);
      line-height: var(--reader-leading);
    }
    .bismillah { font-size: 20px; margin: 4px 0 12px; line-height: 2.3; }
    .brand-ar { font-size: 22px; }
    .info-avatar { display: none; }
    .info-bar { max-width: 96px; }
    .surah-picker { max-width: 100%; }
    .chrome-primary { padding: 5px 6px; gap: 4px; }
    .chrome-primary select { padding: 5px 6px; font-size: 12px; }
    .chrome-primary #browseModeSelect { max-width: 4.6rem; font-size: 11px; }
    .chrome-icon-btn { width: 30px; height: 30px; }
    .controls { padding: 4px 8px 6px; gap: 3px; }
    .mode-toggle button { padding: 2px 6px 3px; font-size: 10px; }
    body { padding: 10px 8px 100px; }
  }

  @media (max-width: 420px) {
    .scrubber { display: none; }
    .info-bar { display: none; }
  }

  .surah-picker {
    display: flex;
    flex-direction: column;
    align-items: stretch;
    gap: 0;
    margin-bottom: 6px;
    max-width: 520px;
    width: 100%;
    padding: 0;
    background: transparent;
    border: none;
    border-radius: 0;
    backdrop-filter: none;
  }
  .chrome-primary {
    display: flex;
    flex-wrap: nowrap;
    align-items: center;
    justify-content: center;
    gap: 6px;
    padding: 6px 8px;
    background: var(--chrome);
    border: 1px solid var(--border);
    border-radius: 10px;
    backdrop-filter: blur(10px);
  }
  .chrome-primary select {
    background: transparent;
    color: var(--text);
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 6px 8px;
    font-size: 13px;
    font-family: "Scheherazade New", "Traditional Arabic", serif;
    max-width: none;
    min-width: 0;
    cursor: pointer;
    transition: border-color 0.15s, background 0.15s;
  }
  .chrome-primary #browseModeSelect {
    flex: 0 0 auto;
    max-width: 5.5rem;
    font-size: 12px;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: var(--text-muted);
  }
  .chrome-primary #surahSelect,
  .chrome-primary #juzSelect {
    flex: 1 1 auto;
    font-size: 14px;
    text-align: center;
  }
  .chrome-primary select:hover:not(:disabled),
  .chrome-primary select:focus:not(:disabled) {
    border-color: color-mix(in srgb, var(--frame) 45%, transparent);
    background: var(--surface);
    outline: none;
  }
  .chrome-primary select:disabled {
    opacity: 0.45;
    cursor: not-allowed;
  }
  .chrome-icon-btn {
    background: transparent;
    border: 1px solid transparent;
    color: var(--text-muted);
    border-radius: 6px;
    width: 32px;
    height: 32px;
    font-size: 14px;
    cursor: pointer;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: border-color 0.15s, color 0.15s, background 0.15s;
  }
  .chrome-icon-btn:hover {
    color: var(--text);
    border-color: color-mix(in srgb, var(--frame) 40%, transparent);
    background: var(--surface);
  }
  .chrome-more-btn[aria-expanded="true"] {
    color: var(--accent);
    border-color: color-mix(in srgb, var(--frame) 45%, transparent);
    background: var(--accent-soft);
  }
  .chrome-more {
    display: none;
    flex-direction: column;
    gap: 8px;
    margin-top: 6px;
    padding: 10px 12px 12px;
    background: var(--chrome);
    border: 1px solid var(--border);
    border-radius: 10px;
    backdrop-filter: blur(10px);
  }
  .chrome-more.open { display: flex; }
  .chrome-more-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px 10px;
  }
  .chrome-more-row label {
    flex: 0 0 4.5rem;
    font-size: 10px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--text-muted);
  }
  .chrome-more-row select {
    flex: 1 1 10rem;
    min-width: 0;
    background: var(--surface);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 12px;
    cursor: pointer;
  }
  .chrome-more-row select:hover:not(:disabled),
  .chrome-more-row select:focus:not(:disabled) {
    border-color: var(--frame);
    outline: none;
  }
  .chrome-more-row select:disabled {
    opacity: 0.45;
    cursor: not-allowed;
  }
  .chrome-toggle-row {
    display: flex;
    flex-wrap: wrap;
    gap: 10px 16px;
    padding-top: 2px;
  }
  .chrome-toggle-row label {
    flex: 0 1 auto;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
    letter-spacing: 0;
    text-transform: none;
    color: var(--text);
    cursor: pointer;
    user-select: none;
  }
  .chrome-toggle-row input {
    accent-color: var(--accent);
    width: 14px;
    height: 14px;
    margin: 0;
  }
  body:not(.grammar-hover-on) .word.has-morph { cursor: inherit; }
  body.grammar-click-on .word.has-morph { cursor: pointer; }
  .theme-toggle { /* class kept for existing JS / theme button */ }
  .load-status {
    color: var(--text-muted);
    font-size: 11px;
    min-height: 0;
    margin: 4px 0 0;
    text-align: center;
    opacity: 0.85;
    max-width: 520px;
    line-height: 1.35;
  }
  .load-status:empty { display: none; }
  .load-status.error { color: #c45a4a; opacity: 1; }
  .boot-hint {
    color: var(--accent);
    font-family: "Scheherazade New", "Traditional Arabic", serif;
    font-size: 15px;
    margin: 24px 0;
    text-align: center;
    letter-spacing: 0.04em;
  }
  .boot-hint.done { display: none; }
  .tradition-info {
    font-family: "Scheherazade New", serif;
    font-size: 10px;
    color: var(--text-muted);
    opacity: 0.65;
    margin: 4px 0 0;
    max-width: 520px;
    text-align: center;
    line-height: 1.4;
  }
  .tradition-info:empty { display: none; }
  .tradition-info.diverges { color: var(--accent); opacity: 0.9; }

  /* Quran.com-inspired reader chrome, independent implementation.
     Leave the page/word layout, glyph fonts and timing renderer intact. */
  :root { --reader-header: 64px; --reader-nav: 280px; }
  :root[data-theme="light"] {
    --bg:#fff; --bg-mid:#fff; --surface:#fff; --surface-2:#f5f7f8;
    --chrome:rgba(255,255,255,.98); --border:#e2e6e9;
    --text:#20282d; --text-muted:#657179; --accent:#237c72;
    --accent-2:#17645b; --accent-soft:#237c7218; --frame:#237c72;
    --frame-inner:#58746c; --shadow:0 2px 12px #0000000a; --bg-glow:transparent;
  }
  :root:not([data-theme="light"]) {
    --bg:#171d21; --bg-mid:#171d21; --surface:#20282d; --surface-2:#29343a;
    --chrome:rgba(32,40,45,.98); --border:#39434a; --text:#f1f4f5;
    --text-muted:#aab7be; --accent:#83d3c6; --accent-2:#65b9ad;
    --accent-soft:#83d3c620; --bg-glow:transparent;
  }
  body { background:var(--bg); padding:calc(var(--reader-header) + 20px) 24px 150px; }
  #readerHeader { position:fixed; top:0; left:0; right:0; height:var(--reader-header);
    z-index:60; display:flex; align-items:center; justify-content:space-between;
    gap:14px; padding:0 20px; background:var(--surface); border-bottom:1px solid var(--border); direction:ltr; }
  #readerHeader .brand { display:flex; flex-direction:column; align-items:flex-start; margin:0; flex-shrink:0; }
  #readerHeader .brand-ar { font-size:23px; line-height:1.15; text-shadow:none; }
  #readerHeader .brand-en { font-family:system-ui,sans-serif; font-size:10px; letter-spacing:.12em; }
  #readerHeader .surah-picker { width:min(560px,65%); max-width:none; margin:0; position:relative; direction:ltr; }
  #readerHeader .chrome-primary { background:none; border:none; padding:0; }
  #readerHeader .chrome-primary select { font-family:system-ui,sans-serif; font-size:13px; }
  #readerHeader .chrome-more { position:absolute; right:0; top:calc(100% + 12px);
    width:min(420px,calc(100vw - 28px)); max-height:calc(100dvh - 100px);
    overflow:auto; background:var(--surface); box-shadow:0 10px 40px #0003; }
  #readerHeader .chrome-more-row label { flex-basis:6rem; }
  .reader-nav-toggle, .reader-action, .reader-nav-tabs button {
    background:var(--surface); border:1px solid var(--border); border-radius:8px;
    color:var(--text); font:500 13px/1.3 system-ui,sans-serif; cursor:pointer; padding:9px 12px; }
  .reader-nav-toggle { min-width:40px; font-size:20px; padding:5px 10px; }
  .reader-nav-toggle:hover,.reader-action:hover,.reader-nav-tabs button:hover { border-color:var(--accent); color:var(--accent); }
  #readerSidebar { position:fixed; top:var(--reader-header); left:0; bottom:0; width:var(--reader-nav);
    background:var(--surface); border-right:1px solid var(--border); z-index:50;
    padding:18px 14px 150px; overflow:auto; direction:ltr; font:14px/1.5 system-ui,sans-serif; }
  #readerSidebar[hidden] { display:none; }
  #readerSidebar h2 { font-size:16px; margin:0 0 14px; }
  .reader-nav-tabs { display:flex; gap:5px; margin-bottom:12px; }
  .reader-nav-tabs button { flex:1; padding:8px 5px; }
  .reader-nav-tabs button[aria-pressed="true"] { color:var(--accent); background:var(--accent-soft); border-color:var(--accent); }
  #readerSearch { display:block; width:100%; padding:10px; border:1px solid var(--border);
    border-radius:8px; background:var(--surface-2); color:var(--text); font:inherit; margin-bottom:8px; }
  #readerNavList { display:flex; flex-direction:column; gap:2px; }
  #readerNavList button { display:flex; align-items:center; gap:10px; width:100%; border:none;
    border-radius:7px; padding:9px; background:transparent; color:var(--text); text-align:left; cursor:pointer; font:inherit; }
  #readerNavList button:hover,#readerNavList button[aria-current="true"] { background:var(--accent-soft); color:var(--accent); }
  #readerNavList button:disabled { opacity:.45; cursor:not-allowed; }
  .reader-nav-num { flex:0 0 28px; font-size:12px; color:var(--text-muted); }
  .reader-nav-ar { margin-left:auto; font:19px "Noto Naskh Arabic",serif; direction:rtl; }
  .reader-nav-help { color:var(--text-muted); font-size:12px; padding:8px; }
  #readerHeading { width:100%; max-width:820px; text-align:center; direction:ltr; padding:18px 0 20px; margin:0 0 8px; border-bottom:1px solid var(--border); }
  #readerHeading h1 { margin:4px 0; font:650 27px/1.3 system-ui,sans-serif; }
  #readerHeading .reader-ar-title { font:32px/1.6 "Noto Naskh Arabic",serif; color:var(--text); }
  #readerHeading p { margin:5px 0 16px; color:var(--text-muted); font:13px system-ui,sans-serif; }
  .reader-actions { display:flex; align-items:center; justify-content:center; flex-wrap:wrap; gap:8px; }
  .reader-actions a { text-decoration:none; }
  .reader-jump { display:flex; align-items:center; gap:5px; }
  #readerAyah { width:66px; padding:8px 5px; font:inherit; background:var(--surface-2); color:var(--text); border:1px solid var(--border); border-radius:7px; }
  #readerNotice { min-height:1.2em; color:var(--text-muted); font:12px system-ui,sans-serif; margin-top:8px; }
  .controls { left:50%; bottom:0; width:100%; max-width:none; border-radius:0; border-width:1px 0 0;
    background:var(--surface); padding:8px 18px 12px; box-shadow:0 -2px 12px #0000000d; }
  .controls .scrubber,.controls .controls-row { max-width:920px; }
  .controls-reveal { display:none!important; }
  :focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
  @media(max-width:899px) {
    #readerHeader { padding:0 10px; gap:7px; }
    #readerHeader .brand-ar { font-size:18px; }
    #readerHeader .brand-en { display:none; }
    #readerHeader .surah-picker { width:auto; flex:1; min-width:0; }
    #readerHeader .chrome-primary { gap:3px; }
    #readerHeader .chrome-primary #browseModeSelect { display:none; }
    #readerHeader .chrome-primary #surahSelect,#readerHeader .chrome-primary #juzSelect { min-width:0; width:100%; font-size:12px; padding:5px 2px; }
    #readerSidebar { width:min(320px,88vw); bottom:0; box-shadow:10px 0 30px #0002; }
    body { padding:calc(var(--reader-header) + 10px) 10px 150px; }
    #readerHeading { padding:12px 0; }
    #readerHeading h1 { font-size:22px; }
    .controls { padding:6px 8px 10px; }
  }
  @media(max-width:400px) { #readerHeader .brand { display:none; } }


  /* Reader v2: a distinct verse/translation view, not a reskinned printed page. */
  :root{--reader-header:56px;--reader-nav:245px}
  :root[data-theme="light"]{--bg:#fff;--surface:#fff;--surface-2:#f5f6f7;--border:#e6e8eb;--text:#1f2125;--text-muted:#666c75;--accent:#2ca4ab;--accent-soft:#2ca4ab12;--frame:#2ca4ab;--ink:#1f2125}
  :root:not([data-theme="light"]){--bg:#1b1b1d;--surface:#222225;--surface-2:#2b2b2e;--border:#39393e;--text:#f2f2f3;--text-muted:#a8a8af;--accent:#69cbd0;--accent-soft:#69cbd019}
  body{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;padding-top:var(--reader-header);padding-bottom:116px}
  #readerHeader{height:var(--reader-header);justify-content:flex-start;gap:12px;padding:0 16px}
  #readerHeader .brand{margin-right:auto;align-items:flex-start}
  #readerHeader .brand-ar{font:650 19px/1.2 system-ui,sans-serif;color:var(--text)}
  #readerHeader .brand-en{font-size:9px;letter-spacing:.08em}
  .reader-nav-toggle{border:0;min-width:32px;padding:5px 7px}
  #readerHeader .surah-picker{width:min(450px,56%);flex-shrink:1}
  #readerHeader .chrome-primary{justify-content:flex-end}
  #readerHeader .chrome-primary #surahSelect,#readerHeader .chrome-primary #juzSelect{flex:0 1 240px;text-align:left}
  #readerHeader .chrome-more{position:fixed;top:var(--reader-header);right:0;bottom:0;width:min(380px,100vw);max-height:none;margin:0;border-radius:0;padding:18px;z-index:70;box-shadow:-8px 0 24px #0002}
  .reader-settings-heading{font:650 19px system-ui,sans-serif;margin:0 0 8px;color:var(--text)}
  #readerSidebar{padding:16px 12px 120px;font-size:13px;overscroll-behavior:contain}
  #readerSidebar h2{font-size:14px;margin:0 4px 12px}
  .reader-nav-tabs{gap:4px}
  .reader-nav-tabs button{font-size:12px;padding:7px 4px}
  #readerSearch{padding:9px;font-size:13px}
  #readerNavList{gap:1px}
  #readerNavList button{padding:7px 6px;min-height:41px;gap:7px}
  .reader-nav-num{flex-basis:23px;font-size:11px}
  .reader-nav-ar{font-size:17px}
  #readerModeBar{position:sticky;top:var(--reader-header);z-index:29;direction:ltr;display:flex;justify-content:space-between;align-items:center;gap:8px;width:100%;max-width:1000px;padding:10px 4px;background:var(--bg);border-bottom:1px solid var(--border)}
  .reader-mode-switch{display:flex;background:var(--surface-2);border-radius:7px;padding:3px;gap:2px;flex-shrink:0}
  .reader-mode-switch button{border:0;border-radius:5px;background:transparent;color:var(--text-muted);padding:7px 13px;font:550 13px system-ui,sans-serif;cursor:pointer}
  .reader-mode-switch button[aria-pressed="true"]{background:var(--surface);color:var(--text);box-shadow:0 1px 4px #0001}
  .reader-mode-tools{display:flex;align-items:center;gap:6px}
  .reader-mode-tools button,.reader-mode-tools select{border:1px solid var(--border);border-radius:7px;background:var(--surface);color:var(--text);font:12px system-ui,sans-serif;padding:7px 9px;cursor:pointer}
  .reader-mode-tools button[aria-pressed="true"]{color:var(--accent);background:var(--accent-soft)}
  #readerHeading{max-width:1000px;padding:26px 0 12px;margin-bottom:0;border:0}
  #readerHeading h1{font-size:24px;font-weight:650;letter-spacing:-.4px}
  #readerHeading .reader-ar-title{font-size:30px;line-height:1.5}
  #readerHeading p{margin:4px 0 14px}
  #readerHeading .reader-actions{gap:6px}
  #readerHeading .reader-action{font-size:12px;padding:7px 10px}
  #readerMeanings{display:none}
  #readerNotice:empty{display:none}
  body.reader-translation .mushaf-pages{max-width:1000px;gap:0;display:flex}
  body.reader-translation .page-nav{display:none!important}
  body.reader-translation .mushaf-pages .bismillah{color:var(--text);font-size:32px;margin:8px 0 10px;border:0;padding:12px 0}
  .qv{width:100%;display:grid;grid-template-columns:66px minmax(0,1fr);gap:24px;border-top:1px solid var(--border);padding:32px 8px;direction:ltr;scroll-margin-top:120px}
  .qv-actions{display:flex;flex-direction:column;align-items:center;gap:9px;color:var(--text-muted)}
  .qv-ref{font:600 13px system-ui,sans-serif;color:var(--text);padding:4px 0 9px}
  .qv-action{border:0;background:transparent;color:var(--text-muted);width:34px;height:34px;border-radius:7px;display:grid;place-items:center;font:18px system-ui,sans-serif;cursor:pointer}
  .qv-action:hover,.qv-action[aria-pressed="true"]{color:var(--accent);background:var(--accent-soft)}
  .qv-content{min-width:0}
  .qv-arabic{font-family:'Scheherazade New','Traditional Arabic',serif;font-size:var(--reader-size);line-height:1.95;color:var(--text);direction:rtl;text-align:right;font-weight:400;margin:0 0 20px;overflow-wrap:anywhere}
  .qv-arabic .word{display:inline-block;color:inherit;max-width:100%;vertical-align:baseline}
  .qv-arabic .word.active-word{color:var(--accent);background:var(--accent-soft)}
  .qv-arabic .ayah-pin{color:var(--accent);background:transparent;box-shadow:none;border-color:var(--accent)}
  .qv-translation{font:17px/1.75 system-ui,sans-serif;color:var(--text);text-align:left;margin:0 0 8px;white-space:pre-wrap}
  .qv-credit{font:12px/1.5 system-ui,sans-serif;color:var(--text-muted);display:block}
  .qv-retry{border:0;background:none;color:var(--accent);font:13px system-ui,sans-serif;cursor:pointer;text-decoration:underline;padding:0}
  .qv-gloss{display:inline-flex;flex-direction:column;align-items:center;vertical-align:top;max-width:100%;margin:0 3px 10px}
  .qv-gloss button{font:12px/1.5 system-ui,sans-serif;color:var(--text-muted);background:none;border:0;max-width:160px;padding:4px 6px;white-space:normal;direction:ltr;cursor:pointer}
  .qv-gloss button:hover,.qv-gloss button[aria-pressed="true"]{color:var(--accent);background:var(--accent-soft);border-radius:5px}
  .qv-gloss button:disabled{cursor:default}
  body:not(.reader-translation) .mushaf-page{background:var(--surface);color:var(--text);--page-ink:var(--text);border:0;border-radius:0;box-shadow:none;padding:22px 10px}
  body:not(.reader-translation) .mushaf-page-header{color:var(--text-muted);border-color:var(--border)}
  body:not(.reader-translation) .mushaf-page .bismillah{border-color:var(--border)}
  .controls{direction:ltr;padding:7px 18px 9px;min-height:65px}
  .controls-row{max-width:1100px!important;gap:12px}
  .controls .scrubber{display:none}
  .controls .info-bar{min-width:0;flex:0 1 190px;direction:ltr}
  .controls .info-text{text-align:left;min-width:0}
  .controls .info-name,.controls .info-meta{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
  .controls #seek{flex:1;min-width:60px;accent-color:var(--accent)}
  .controls .play-btn{background:var(--accent);color:white;box-shadow:none}
  .reader-mode-tools .experience-toggle{display:flex;gap:3px;direction:ltr;margin:0}
  .reader-mode-tools .experience-toggle button{font-size:12px;white-space:nowrap}
  .reader-mode-tools .experience-toggle button.on{background:var(--accent-soft);color:var(--accent)}
  body.reader-translation .reader-reading-only{display:none}
  @media(max-width:899px){
    #readerHeader .surah-picker{width:auto;flex:1;min-width:0}
    #readerHeader .brand-ar{font-size:17px}
    #readerModeBar{padding:7px 0}
    .reader-mode-switch button{padding:7px 9px;font-size:12px}
    .reader-mode-tools{gap:3px}
    .reader-mode-tools button,.reader-mode-tools select{padding:6px;font-size:11px}
    .reader-mode-tools .experience-toggle{display:none}
    .qv{grid-template-columns:1fr;gap:8px;padding:19px 3px}
    .qv-actions{flex-direction:row;justify-content:flex-start}
    .qv-ref{margin-right:auto;padding:0}
    .qv-arabic{margin-bottom:15px;font-size:var(--reader-size)}
    .qv-translation{font-size:16px}
    .controls{padding:6px 9px}
    .controls-row{gap:6px}
  }
  @media(max-width:420px){#readerHeader .brand{display:none}.controls .info-bar{display:none}.reader-mode-tools select{max-width:80px}}


  /* Mobile overlap: never squeeze a word's layout box below its ink width. */
  :root { --reader-top-inset: 116px; --reader-bottom-inset: 100px; }
  html { scroll-padding-top:calc(var(--reader-top-inset) + 12px); scroll-padding-bottom:calc(var(--reader-bottom-inset) + 16px); }
  body { padding-bottom:calc(var(--reader-bottom-inset) + 24px); }
  .mushaf-pages,.mushaf-page,.mushaf-text,.qv,.qv-content { min-width:0; max-width:100%; }
  .mushaf-text { line-height:max(var(--reader-leading),1.65); }
  .mushaf-text.with-letters,.mushaf-text.is-nastaleeq { line-height:max(var(--reader-leading),1.85); }
  .mushaf-text.is-nastaleeq { line-height:max(var(--reader-leading),2.1); }
  .mushaf-line { gap:.12em; padding-block:.24em; }
  .mushaf-line.is-short { gap:.35em; }
  .mushaf-line > .word,.mushaf-line > .mushaf-num-glyph,.mushaf-line > .ayah-pin,.mushaf-line > .sajda-badge {
    flex:0 0 auto; min-width:max-content; white-space:nowrap;
  }
  .mushaf-line > .bismillah { flex:1 1 100%; min-width:0; }
  .qv-arabic { line-height:max(var(--reader-leading),2.05); overflow-wrap:normal; word-break:normal; padding:.22em .12em .35em; }
  .qv-arabic .word { white-space:nowrap; max-width:none; overflow:visible; padding-inline:.025em; }
  .qv-gloss { min-width:0; max-width:none; margin-inline:.08em; }
  .qv-gloss button { max-width:min(145px,40vw); overflow-wrap:break-word; }
  .qv-arabic .ayah-pin { white-space:nowrap; vertical-align:baseline; }
  #readerModeBar [hidden] { display:none!important; }
  .reader-mode-tools { min-width:0; }
  @media(max-width:899px) {
    :root { --reader-top-inset:56px; }
    #readerHeader { max-width:100vw; }
    #readerModeBar { position:static; flex-wrap:wrap; justify-content:space-between; gap:8px; padding:8px 0; }
    .reader-mode-tools { flex-wrap:wrap; justify-content:flex-end; gap:4px; }
    .reader-mode-tools .experience-toggle { display:flex; width:auto; }
    .reader-mode-tools .experience-toggle button { padding:5px 7px; }
    .reader-mode-switch { flex:0 0 auto; }
    .reader-mode-tools button { white-space:nowrap; }
    body { padding-left:12px; padding-right:12px; }
    body:not(.reader-translation) .mushaf-page { padding:10px 4px 18px; }
    .qv { padding:18px 0; }
    .qv-arabic { font-size:min(var(--reader-size),max(20px,8.5vw)); line-height:max(var(--reader-leading),2.15); overflow-x:auto; overflow-y:visible; }
    .qv-gloss { margin-bottom:12px; }
    .controls { padding:8px 10px calc(8px + env(safe-area-inset-bottom,0px)); }
    .controls-row { min-width:0; }
    .controls #seek { min-width:0; width:100%; margin:0; }
    .word-inspector { bottom:calc(var(--reader-bottom-inset) + 10px); max-height:calc(100dvh - var(--reader-top-inset) - var(--reader-bottom-inset) - 24px); overflow:auto; }
  }
  @media(max-width:480px) {
    .reader-mode-tools { flex:1 1 100%; justify-content:flex-start; }
    .reader-mode-tools .experience-toggle { margin-left:auto; }
    .controls .controls-row { display:grid; grid-template-columns: minmax(0,1fr) 30px 36px 30px minmax(0,1fr); grid-template-areas:"speed prev play next spare" "start seek seek seek end"; gap:5px 8px; }
    .controls .info-bar { display:none; }
    #prevAyahBtn{grid-area:prev} #playBtn{grid-area:play;justify-self:center} #nextAyahBtn{grid-area:next}
    #speedSelect{grid-area:speed;justify-self:start;max-width:100%}
    #curTime{grid-area:start;min-width:0} #seek{grid-area:seek} #totTime{grid-area:end;min-width:0}
    #readerHeading .reader-actions { flex-wrap:wrap; }
    .reader-mode-tools select { max-width:100px; }
  }


  /* Translation: keep each Quranic word as a single native shaping run.
     Timing ranges are painted independently of the actual text nodes. */
  .qv-arabic {
    direction:rtl; text-align:right; text-align-last:right;
    word-break:normal; overflow-wrap:normal; word-spacing:normal;
    letter-spacing:normal; font-kerning:normal;
    font-variant-ligatures:normal;
    font-feature-settings:normal;
    font-family:'Scheherazade New','Noto Naskh Arabic','Traditional Arabic',serif;
  }
  .qv-arabic .word {
    display:inline; white-space:nowrap; padding:0; margin:0;
    font:inherit; letter-spacing:normal; word-spacing:normal;
    font-feature-settings:normal; font-variant-ligatures:normal;
    unicode-bidi:normal;
  }
  .qv-gloss .word { display:block; text-align:center; }
  ::highlight(qusx-timed-letter) { color:var(--accent); }
  @media(max-width:899px){
    .qv-arabic { padding-block:.35em .45em; line-height:max(var(--reader-leading),2.05); }
  }


  /* Reading and Translation share native Unicode word shaping.
     Preserve exact printed line membership, but avoid artificial gaps
     between Unicode words when the line has spare space. */
  .mushaf-text.native-words .mushaf-line {
    justify-content:flex-start; gap:.24em;
    font-kerning:normal; font-variant-ligatures:normal;
    font-feature-settings:normal; letter-spacing:normal;
    word-spacing:normal;
  }
  .mushaf-text.native-words .mushaf-line > .word {
    display:inline-block; flex:0 0 auto; min-width:max-content;
    font:inherit; direction:rtl; unicode-bidi:normal;
    letter-spacing:normal; word-spacing:normal;
    font-feature-settings:normal; font-variant-ligatures:normal;
    white-space:nowrap; padding:0; margin:0;
  }
  .mushaf-text .mushaf-line.is-short { justify-content:flex-start; gap:.24em; }
  .mushaf-text .unicode-fallback {
    font-family:'Scheherazade New','UthmanicHafs','Noto Naskh Arabic','Traditional Arabic',serif;
    font-feature-settings:normal; font-variant-ligatures:normal;
    letter-spacing:normal; word-spacing:normal;
  }
  @media(max-width:899px){
    .mushaf-text.native-words .mushaf-line { gap:.22em; }
  }

  .word.active-ayah { background:var(--accent-soft); }

  /* ---- Decluttered chrome: one top bar, one view switch, compact heading ---- */
  #browseModeSelect, #readerHeader .brand-en, #readerQuickSettings, #readerModeBar .legacy-view { display:none !important; }
  .view-switch { display:inline-flex; gap:2px; padding:3px; border:1px solid var(--border); border-radius:999px; background:var(--bg-elev, transparent); }
  .view-switch button { border:0; background:transparent; color:var(--text-muted); font:600 14px system-ui,sans-serif; padding:6px 14px; border-radius:999px; cursor:pointer; }
  .view-switch button[aria-pressed="true"] { background:var(--accent-soft); color:var(--accent); }
  .view-switch button:focus-visible { outline:2px solid var(--accent); outline-offset:1px; }
  #readerModeBar { justify-content:center; }
  #readerModeBar .reader-mode-tools { display:contents; }
  /* Heading on one line: Arabic name · English name · verse ........ icons */
  #readerHeading { display:flex !important; flex-wrap:wrap; align-items:center; gap:4px 10px; text-align:left !important; padding:8px 0 !important; margin:0 !important; border-bottom:1px solid var(--border) !important; }
  #readerHeading .reader-ar-title { font-size:22px !important; line-height:1.3 !important; order:1; }
  #readerHeading h1 { font-size:16px !important; font-weight:650 !important; margin:0 !important; order:2; }
  #readerHeading p { margin:0 !important; order:3; font-size:13px !important; }
  #readerHeading .reader-actions { display:flex; flex-wrap:wrap; align-items:center; gap:4px; margin-left:auto; order:4; }
  #readerHeading #readerNotice { order:5; flex-basis:100%; font-size:12px; color:var(--text-muted); }
  #readerHeading #readerNotice:empty, .load-status:empty, .tradition-info:empty { display:none !important; }
  .page-nav.visible { width:auto; align-self:center; gap:6px !important; margin:6px auto !important; padding:2px 6px !important; font:13px system-ui,sans-serif !important; letter-spacing:0 !important; }
  .page-nav button { width:26px !important; height:26px !important; font-size:15px !important; }
  /* ---- Compact pass: thinner bars, one-row player ---- */
  :root { --reader-header:48px !important; }
  #readerHeader { height:48px !important; }
  @media(max-width:899px){ :root{ --reader-top-inset:48px !important; } }
  @media(max-width:560px){ #readerHeader .brand { display:none !important; } }
  #readerModeBar { padding:4px 0 !important; }
  .view-switch { padding:2px; }
  .view-switch button { padding:4px 11px; font-size:13px; }
  #readerHeading { padding:4px 0 !important; }
  #readerHeading .reader-ar-title { font-size:20px !important; }
  .page-nav.visible { margin:3px auto !important; }
  .page-nav button { width:22px !important; height:22px !important; }
  .controls { padding:4px 10px calc(4px + env(safe-area-inset-bottom,0px)) !important; min-height:0 !important; }
  .controls .info-bar { display:none !important; }
  /* Quran text centred: the page block sits in the middle under the header, each page shrinks to
     its widest line (full lines still span edge to edge), and single-word lines are centred. */
  body:not(.reader-translation) .mushaf-pages { max-width:860px !important; margin-inline:auto !important; align-self:center; }
  body:not(.reader-translation) .mushaf-page { margin-inline:auto; }
  body:not(.reader-translation) .mushaf-text { width:fit-content; max-width:100%; margin-inline:auto; }
  .mushaf-line.is-short { justify-content:center !important; }
  body:not(.reader-translation) .mushaf-text .mushaf-line { justify-content:center; }
  /* Pages 1 and 2 (Al-Fatiha, opening of Al-Baqarah) are set like the printed mushaf: their short
     block of verses sits in the vertical middle of a full page, with equal space above and below. */
  body:not(.reader-translation) .mushaf-page:is([data-page-num="1"],[data-page-num="2"]) {
    min-height:calc(100dvh - var(--reader-top-inset) - var(--reader-bottom-inset) - 96px);
    flex-direction:column; justify-content:center;
  }
  body:not(.reader-translation) .mushaf-pages:not(.page-mode) .mushaf-page:is([data-page-num="1"],[data-page-num="2"]),
  body:not(.reader-translation) .mushaf-pages.page-mode .mushaf-page.is-visible:is([data-page-num="1"],[data-page-num="2"]) { display:flex; }
  body.reader-translation .qv-arabic { text-align:center !important; text-align-last:center !important; }
  #readerHeading, #readerModeBar, .page-nav.visible { margin-inline:auto; }
  @media(min-width:381px) and (max-width:899px){
    .controls .controls-row { display:grid !important; grid-template-columns:auto 26px 36px 26px 28px auto minmax(50px,1fr) auto !important;
      grid-template-areas:"speed prev play next menu start seek end" !important; gap:6px !important; align-items:center; }
    #speedSelect{grid-area:speed} #prevAyahBtn{grid-area:prev} #playBtn{grid-area:play} #nextAyahBtn{grid-area:next}
    #curTime{grid-area:start} #seek{grid-area:seek} #totTime{grid-area:end}
  }
  .controls .play-btn { width:36px !important; height:36px !important; font-size:15px !important; }
  .controls .speed-select { padding:2px 4px !important; height:28px; font-size:12px; }
  .controls .time { font-size:12px; min-width:0; }
  .reader-icon { width:30px; height:30px; border:1px solid var(--border); border-radius:50%; background:transparent; color:var(--text-muted); font:15px/1 system-ui,sans-serif; cursor:pointer; display:inline-grid; place-items:center; }
  .reader-icon:hover, .reader-icon[aria-pressed="true"], .reader-icon[aria-expanded="true"] { color:var(--accent); border-color:var(--accent); }
  #readerJump { display:inline-flex; align-items:center; gap:6px; }
  #readerJump[hidden] { display:none; }
  #readerJump input { width:64px; }
  .tradition-info { display:none !important; }
  body.tradition-open .tradition-info { display:block !important; }
  body[data-view="follow"] .mushaf-page-header, .page-nav.visible ~ .mushaf-pages .mushaf-page-header { display:none; }
  .mushaf-page-header { letter-spacing:.04em; }
  .settings-advanced { margin-top:10px; border-top:1px solid var(--border); padding-top:8px; }
  .settings-advanced > summary { cursor:pointer; color:var(--text-muted); font:600 13px system-ui,sans-serif; padding:4px 0; }
  .settings-advanced[open] > summary { color:var(--accent); margin-bottom:6px; }

  /* ===== Experience layer: decluttered top, page arrows/swipe, player extras, full screen ===== */
  /* Top: one bar (menu · surah · full screen · settings) and one row (view switch · verse actions). */
  #readerHeader .brand, #readerHeading .reader-ar-title, #readerHeading #readerChapterName,
  #readerHeading #readerChapterMeta { display:none !important; }
  #readerHeading { border:0 !important; padding:0 !important; min-height:0 !important; }
  #readerHeading:not(:has(#readerNotice:not(:empty))) { display:none !important; }
  #readerModeBar { justify-content:space-between !important; flex-wrap:wrap; gap:6px; }
  #readerModeBar .reader-actions { display:flex; flex-wrap:nowrap !important; flex-shrink:0; align-items:center; gap:4px; margin-left:auto; }
  #readerModeBar .view-switch { flex-shrink:1; min-width:0; }
  #readerModeBar .reader-icon { width:28px; height:28px; font-size:13px; }
  #readerModeBar { flex-wrap:nowrap !important; }
  @media(max-width:480px){
    #readerModeBar { gap:4px !important; }
    .view-switch { padding:1px; gap:0; }
    .view-switch button { padding:4px 7px; font-size:12px; }
    #readerModeBar .reader-actions { gap:2px; }
    #readerModeBar .reader-icon { width:25px; height:25px; font-size:12px; }
  }
  @media(max-width:360px){ #readerInfoToggle { display:none; } }
  .xp-row-btn { border:1px solid var(--border); background:transparent; color:var(--text); border-radius:8px; padding:4px 10px; font:13px system-ui,sans-serif; cursor:pointer; }
  /* Pager: the page label stays as an indicator; paging happens with the floating arrows and swipes. */
  .page-nav.visible #pagePrev, .page-nav.visible #pageNext { display:none !important; }
  .page-float { position:fixed; top:50%; transform:translateY(-50%); z-index:28; width:40px; height:64px; border-radius:12px;
    border:1px solid color-mix(in srgb, var(--border) 80%, transparent); background:color-mix(in srgb, var(--surface, var(--bg)) 82%, transparent);
    color:var(--accent); font:28px/1 system-ui,sans-serif; cursor:pointer; display:none; place-items:center; backdrop-filter:blur(6px);
    box-shadow:0 2px 10px #0000001a; opacity:.75; transition:opacity .15s; }
  .page-float:hover, .page-float:focus-visible { opacity:1; }
  .page-float:disabled { opacity:.2; cursor:default; }
  body.xp-paging .page-float { display:grid; }
  /* Horizontal swipes on the page are page turns; vertical scrolling and pinch-zoom stay native. */
  body.xp-paging .mushaf-pages { touch-action:pan-y pinch-zoom; }
  .page-float.next { left:max(8px, calc(var(--xp-content-left, 0px) - 52px)); }   /* RTL mushaf: next page is to the left */
  .page-float.prev { right:8px; }
  @media(max-width:899px){ .page-float{ width:34px; height:54px; font-size:24px; opacity:.55; } }
  /* Player extras: loading spinner, repeat / sleep menu. */
  .play-btn.is-loading { position:relative; color:transparent !important; }
  .play-btn.is-loading::after { content:""; position:absolute; inset:9px; border-radius:50%; border:3px solid #fff; border-right-color:transparent; animation:xpSpin .8s linear infinite; }
  @keyframes xpSpin { to { transform:rotate(360deg); } }
  #xpMenuBtn { border:0; background:transparent; color:var(--text-muted); font:17px/1 system-ui,sans-serif; width:30px; height:30px; border-radius:50%; cursor:pointer; }
  #xpMenuBtn.active { color:var(--accent); background:var(--accent-soft); }
  .xp-menu { position:fixed; z-index:60; bottom:calc(var(--reader-bottom-inset, 64px) + 8px); left:50%; transform:translateX(-50%); width:min(340px, calc(100vw - 24px));
    background:var(--surface, var(--bg)); color:var(--text); border:1px solid var(--border); border-radius:14px; box-shadow:0 10px 30px #00000029; padding:12px 14px; font:13px system-ui,sans-serif; }
  .xp-menu[hidden] { display:none; }
  .xp-menu h3 { margin:6px 0; font:600 12px system-ui,sans-serif; color:var(--text-muted); text-transform:uppercase; letter-spacing:.05em; }
  .xp-chips { display:flex; flex-wrap:wrap; gap:6px; margin-bottom:8px; }
  .xp-chips button { border:1px solid var(--border); background:transparent; color:var(--text); border-radius:999px; padding:4px 10px; cursor:pointer; font:13px system-ui,sans-serif; }
  .xp-chips button[aria-pressed="true"] { background:var(--accent-soft); color:var(--accent); border-color:var(--accent); }
  .xp-range { display:flex; align-items:center; gap:6px; margin-bottom:8px; }
  .xp-range input { width:58px; }
  .xp-status { color:var(--text-muted); font-size:12px; min-height:16px; }
  /* Toasts, continue card, error help. */
  .xp-toast, .xp-card { position:fixed; z-index:55; left:50%; transform:translateX(-50%); bottom:calc(var(--reader-bottom-inset, 64px) + 10px);
    background:var(--surface, var(--bg)); color:var(--text); border:1px solid var(--border); border-radius:12px; box-shadow:0 8px 24px #00000024;
    padding:9px 12px; font:13px system-ui,sans-serif; display:flex; align-items:center; gap:10px; max-width:calc(100vw - 24px); }
  .xp-card[hidden], .xp-toast[hidden] { display:none; }
  .xp-card strong { font-weight:650; }
  .xp-card .xp-go { border:0; background:var(--accent); color:#fff; border-radius:999px; width:32px; height:32px; cursor:pointer; font-size:14px; }
  .xp-card .xp-x { border:0; background:transparent; color:var(--text-muted); cursor:pointer; font-size:16px; }
  .xp-help { display:flex; flex-wrap:wrap; justify-content:center; gap:8px; margin:4px auto 6px; font:13px system-ui,sans-serif; }
  .xp-help[hidden] { display:none; }
  /* Ayahs that play without word highlighting carry a muted number. */
  .untimed { opacity:.45; filter:grayscale(1); }
  /* Full-screen reading: everything but the Quran text hides; a small play and exit stay. */
  body.immersive #readerHeader, body.immersive #readerModeBar, body.immersive #readerHeading, body.immersive .page-nav,
  body.immersive .controls, body.immersive #readerSidebar, body.immersive .load-status { display:none !important; }
  body.immersive { padding-top:12px !important; }
  /* The new controls read left to right even though the page is right to left. */
  .xp-menu, .xp-toast, .xp-card, .xp-help, .page-float, .xp-immersive-bar { direction:ltr; }
  #xpMenuBtn { grid-area:menu; }
  @media(max-width:899px){ .page-float { width:26px; height:48px; font-size:20px; opacity:.45; border-radius:8px; }
    .page-float.next { left:2px; } .page-float.prev { right:2px; } }
  .xp-immersive-bar { position:fixed; z-index:60; right:12px; bottom:14px; display:none; gap:8px; }
  body.immersive .xp-immersive-bar { display:flex; }
  .xp-immersive-bar button { width:42px; height:42px; border-radius:50%; border:1px solid var(--border); background:color-mix(in srgb, var(--surface, var(--bg)) 88%, transparent);
    color:var(--text); font:17px/1 system-ui,sans-serif; cursor:pointer; box-shadow:0 2px 10px #0000002a; opacity:.8; }
  #xpImmersiveBtn { font-size:16px; }
__HADHR_TRACKER_CSS__
__HADHR_SHELL_CSS__
</style>
<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#0e7c86">
<link rel="apple-touch-icon" href="icon-192.png">
</head>
<body>

<div id="readerHeader">
<button type="button" class="reader-nav-toggle" id="readerNavToggle" aria-controls="readerSidebar" aria-haspopup="dialog" aria-expanded="false">Browse</button>
<span id="hadhrShellTitle">Mushaf</span>
<div class="surah-picker">
  <div class="chrome-primary">
    <button type="button" class="chrome-icon-btn chrome-more-btn" id="chromeMoreBtn" title="Settings" aria-label="Settings" aria-expanded="false" aria-controls="chromeMore"><svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><path d="M4 7h7m4 0h5M4 12h3m4 0h9M4 17h11m4 0h1M11 5v4m-4 1v4m8 1v4"/></svg></button>
    <button type="button" class="chrome-icon-btn theme-toggle" id="themeToggle" title="Toggle light/dark" aria-label="Toggle light/dark theme">&#9789;</button>
  </div>
  <div class="chrome-more" id="chromeMore" hidden><h2 class="reader-settings-heading">Reading settings</h2><details id="readerStudyTools" class="settings-advanced"><summary>Study tools</summary></details>
    <div class="chrome-more-row">
      <label for="reciterSelect">Recording</label>
      <select id="reciterSelect"></select>
    </div>
    <details id="recordingCredits" class="settings-advanced"><summary>About sources</summary>
      <p><bdi lang="ar">وِرْد</bdi> · <a href="https://archive.org/details/QuranicRecitationAlHadr" target="_blank" rel="noopener">Al-Hadr recording</a></p>
      <p><bdi lang="ar">رِحْلَة</bdi> · <a href="https://archive.org/details/para-07" target="_blank" rel="noopener">Para recording</a></p>
    </details>
    <div class="chrome-more-row" id="fontRow">
      <label for="fontSelect">Font</label>
      <select id="fontSelect" title="Unicode text font for Letter/Word modes"></select>
    </div>
    <details id="readerProgressTools" class="settings-advanced"><summary>Listening progress</summary>
  <div id="juzProgressCard" aria-label="Juz progress" hidden>
    <span id="juzProgressLabel"></span>
    <div class="juz-progress-actions">
      <button type="button" id="juzProgressContinue">Continue</button>
      <button type="button" id="juzProgressGap" hidden>Play missed passage</button>
      <details id="juzProgressOverview"><summary>All 30 juz</summary><div id="juzProgressPanel">
        <div id="juzProgressSummary"></div><div id="juzProgressList"></div>
        <button type="button" id="juzProgressRead">Mark current ayah read</button>
        <button type="button" id="juzProgressExport">Export</button>
        <button type="button" id="juzProgressImport">Import</button>
        <input id="juzProgressFile" type="file" accept="application/json,.json" hidden>
        <p id="juzProgressStatus" role="status"></p>
      </div></details>
    </div>
  </div>
    </details>
    <button type="button" id="xpImmersiveBtn" class="settings-action">Full-screen reading</button>
    <details class="settings-advanced"><summary>Advanced</summary>
    <div class="chrome-more-row">
      <label>Jump to</label>
      <select id="browseModeSelect" title="Browse by surah or by juz" aria-label="Browse mode"><option value="surah">Surah</option><option value="juz">Juz</option></select>
      <select id="surahSelect" aria-label="Surah"></select>
      <select id="juzSelect" style="display:none" title="Juz" aria-label="Juz"></select>
    </div>
    <div class="chrome-more-row">
      <label for="layoutSelect">Edition</label>
      <select id="layoutSelect" title="Print edition — authentic page and line composition"></select>
    </div>
    <div class="chrome-more-row">
      <label for="readingStyleSelect">Reading</label>
      <select id="readingStyleSelect">
        <option value="authentic">Authentic Mushaf</option>
        <option value="reflow">Reflow Reader</option>
      </select>
    </div>
    <div class="chrome-more-row">
      <label for="followModeSelect">Following</label>
      <select id="followModeSelect">
        <option value="word">Highlight words</option>
        <option value="letter">Highlight letters</option>
      </select>
    </div>
    <div class="chrome-more-row">
      <label for="highlightDelaySelect">Wird highlight delay</label>
      <select id="highlightDelaySelect" title="If highlighting runs ahead of the voice, increase the delay. Does not change audio seek positions.">
        <option value="0">Off (original timing)</option>
        <option value="100">100 ms later</option>
        <option value="200">200 ms later</option>
        <option value="300">300 ms later</option>
        <option value="400">400 ms later</option>
        <option value="500">500 ms later</option>
        <option value="600">600 ms later</option>
        <option value="700">700 ms later</option>
        <option value="800">800 ms later</option>
        <option value="900">900 ms later</option>
        <option value="1000">1000 ms later</option>
        <option value="1250">1250 ms later</option>
        <option value="1500">1500 ms later</option>
        <option value="1750">1750 ms later</option>
        <option value="2000">2000 ms later</option>
        <option value="2500">2500 ms later</option>
        <option value="3000">3000 ms later</option>
      </select>
    </div>
    <div class="chrome-more-row script-row">
      <label for="scriptSelect">Arabic text</label>
      <select id="scriptSelect" title="Fully vocalized Uthmani or Quran Foundation Uthmani Simple">
        <option value="uthmani">Uthmani · with a‘rāb</option>
        <option value="uthmani-simple">Uthmani Simple · no a‘rāb</option>
      </select>
    </div>
    <div class="typography-panel" id="typographyPanel">
      <div class="type-panel-head">
        <span>Typography</span>
        <button type="button" id="typeReset">Reset</button>
      </div>
      <label class="type-control" for="textSizeRange">
        <span>Size</span>
        <input id="textSizeRange" type="range" min="18" max="72" step="1" value="32" aria-label="Quran text size">
        <span class="number-unit"><input id="textSizeNumber" type="number" min="12" max="120" step="1" value="32" inputmode="numeric" aria-label="Exact Quran text size"><small>px</small></span>
      </label>
      <label class="type-control" for="lineHeightRange">
        <span>Spacing</span>
        <input id="lineHeightRange" type="range" min="1.1" max="2.1" step="0.02" value="1.42" aria-label="Quran line spacing">
        <strong id="lineHeightValue">1.42</strong>
      </label>
    </div>
    <div class="chrome-more-row">
      <label for="pageViewSelect">Pages</label>
      <select id="pageViewSelect" title="Browse one mushaf page at a time, or scroll the whole reading">
        <option value="page">Browse page by page</option>
        <option value="scroll">Scroll all pages</option>
      </select>
    </div>
    <div class="chrome-more-row">
      <label for="followScrollSelect">Follow</label>
      <select id="followScrollSelect" title="How the view tracks the recited word">
        <option value="keep-up">Keep word up (above player)</option>
        <option value="nearest">Only if off-screen</option>
        <option value="off">Don't auto-scroll</option>
      </select>
    </div>
    <div class="chrome-toggle-row">
      <label title="Show root/lemma tip on hover"><input type="checkbox" id="grammarHoverToggle"> Hover grammar</label>
      <label title="Open grammar panel on word click (click still seeks audio)"><input type="checkbox" id="grammarClickToggle"> Click grammar</label>
    </div>
    <button type="button" id="modeBrowse" class="settings-action">Browse timed letters</button>
    </details>
  </div>
</div>
</div>
<dialog id="readerSidebar" aria-labelledby="readerBrowseTitle" hidden>
  <div class="reader-browse-head"><h2 id="readerBrowseTitle">Browse Quran</h2><button type="button" id="readerBrowseClose" aria-label="Close browse" autofocus>&#215;</button></div>
  <input type="search" id="readerSearch" placeholder="Search surah" aria-label="Search navigation">
  <div class="reader-nav-tabs"><button type="button" id="readerSurahs" aria-pressed="true"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 5c-3-2-6-2-9-1v15c3-1 6-1 9 1 3-2 6-2 9-1V4c-3-1-6-1-9 1zm0 0v15"/></svg>Surahs</button><button type="button" id="readerJuz" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8m-8 4h8m-8 4h5"/></svg>Juz</button><button type="button" id="readerSaved" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M6 4h12v16l-6-4-6 4z"/></svg>Saved</button></div>
  <nav id="readerNavList" aria-label="Reader locations"></nav>
</dialog>
<section id="hadhrJuzAlbum" hidden aria-labelledby="hadhrAlbumTitle">
  <button type="button" id="hadhrAlbumBack" aria-label="Back to Mushaf">&#8249; Mushaf</button>
  <div class="hadhr-album-lead">
    <div class="hadhr-album-art" aria-hidden="true"><span>JUZ</span><strong id="hadhrAlbumArtNumber"></strong></div>
    <div class="hadhr-album-detail">
      <h1 id="hadhrAlbumTitle" tabindex="-1"></h1>
      <div id="hadhrAlbumReciter"></div>
      <p id="hadhrAlbumCount"></p>
      <button type="button" id="hadhrAlbumPlay">&#9654; Play Juz</button>
    </div>
  </div>
  <ol id="hadhrAlbumTracks" aria-label="Surah portions in this juz"></ol>
  <p id="hadhrAlbumStatus" role="status"></p>
</section>
<div id="readerModeBar" class="quiet-reader">
  <div class="view-switch" id="viewSwitch" role="group" aria-label="View"><button type="button" data-view="read" aria-pressed="false" title="Uninterrupted Quran reading">Read</button><button type="button" data-view="follow" aria-pressed="false" title="Follow the recitation word by word">Follow</button><button type="button" data-view="explore" aria-pressed="false" title="Tap a word to study it">Explore</button><button type="button" data-view="translate" aria-pressed="false" title="Verse by verse with translation">Translate</button></div><div class="reader-mode-switch legacy-view" role="group" aria-label="Reading view"><button type="button" id="readerTranslationMode" aria-pressed="false">Translation</button><button type="button" id="readerReadingMode" aria-pressed="true">Reading</button></div><div class="reader-mode-tools"><button type="button" id="readerGlossToggle" aria-pressed="false">Word meanings</button><select id="readerGlossLanguage" aria-label="Spoken meaning language" hidden><option value="en">English</option><option value="hi">Hindi</option></select><button type="button" id="readerQuickSettings" aria-label="Reader settings">⚙</button><div class="mode-toggle experience-toggle legacy-view" aria-label="Reading experience">
    <button id="experienceRead" class="on" title="Uninterrupted Quran reading">Read</button>
    <button id="experienceFollow" title="Follow the recitation">Follow</button>
    <button id="experienceExplore" title="Tap and study individual words">Explore</button>
  </div></div></div>
<section id="readerHeading" aria-label="Current reading">
  <div class="reader-ar-title" id="readerArabicName" lang="ar" dir="rtl"></div>
  <h1 id="readerChapterName">The Quran</h1><p id="readerChapterMeta">Read, listen and explore</p>
  <div class="reader-actions">
    <button type="button" class="reader-icon" id="readerJumpToggle" aria-expanded="false" aria-controls="readerJump" title="Go to ayah" aria-label="Go to ayah">#</button>
    <button type="button" class="reader-icon" id="readerBookmark" aria-pressed="false" title="Save verse" aria-label="Save verse">☆</button>
    <button type="button" class="reader-icon" id="readerShare" title="Copy link to verse" aria-label="Copy link to verse">&#128279;</button>
    <button type="button" class="reader-icon" id="readerInfoToggle" aria-expanded="false" aria-controls="traditionInfo" title="Ayah numbering across traditions" aria-label="Ayah numbering info">&#9432;</button>
    <span class="reader-jump" id="readerJump" hidden><label>Ayah <input type="number" id="readerAyah" min="1" value="1" aria-label="Verse number"></label><button type="button" class="reader-action" id="readerGo">Go</button></span>
    <a class="reader-action" id="readerMeanings" href="https://dfordev1.github.io/qusx-audio/" target="_blank" rel="noopener">Spoken meanings ↗</a>
  </div>
  <div id="readerNotice" role="status"></div>
</section>
<div class="load-status" id="loadStatus"></div>
<div class="tradition-info" id="traditionInfo"></div>
<details class="about-wrap">
  <summary>About sources</summary>
  <div class="subtitle">data from <a href="https://huggingface.co/datasets/hetchyy/quranic-universal-ayahs" target="_blank">Qur'anic Universal Audio</a> (36 reciters) &middot; text &amp; word morphology from <a href="https://github.com/dfordev1/usxv2" target="_blank">QUSX</a> &middot; Mushaf glyphs &amp; tajweed colors from <a href="https://qul.tarteel.ai" target="_blank">Tarteel QUL</a></div>
</details>

<div class="verses" id="verses"></div>
<div class="page-nav" id="pageNav">
  <button type="button" id="pageNext" aria-label="Next page" title="Next page (left arrow)"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.5 3.5 6 8l4.5 4.5"/></svg></button>
  <button class="page-label" id="pageLabel" type="button" aria-label="Copy Madina page link">Page 1</button>
  <button type="button" id="pagePrev" aria-label="Previous page" title="Previous page (right arrow)"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5.5 3.5 10 8l-4.5 4.5"/></svg></button>
</div>
<div class="mushaf-pages" id="mushafPages"></div>
<div class="boot-hint" id="bootHint">Loading mushaf…</div>
<div class="morph-tip" id="morphTip"></div>
<div class="word-inspector" id="wordInspector">
  <button class="wi-close" id="wiClose" aria-label="Close word inspector">&times;</button>
  <div class="wi-body" id="wiBody"></div>
</div>

<div class="controls" role="region" aria-label="Quran audio player">
  <div class="scrubber" id="scrubber"></div>
  <div class="browse-bar" id="browseBar">
    <button class="browse-step" id="browsePrev">&#8592;</button>
    <span class="browse-letter" id="browseLetter">&nbsp;</span>
    <span class="browse-meta" id="browseMeta">letter 1 / 1</span>
    <button class="browse-step" id="browseNext">&#8594;</button>
  </div>
  <div class="controls-row" data-dock="compact">
    <div class="hadhr-transport" role="group" aria-label="Playback controls">
      <button type="button" class="hadhr-skip" id="skipBack10" title="Back 10 seconds" aria-label="Back 10 seconds"><svg viewBox="0 0 24 24" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"><path d="M5 11H2V8m.7 2.5A9 9 0 1 1 3 16"/></g><text x="12" y="16" text-anchor="middle" fill="currentColor" font-size="8" font-weight="700">10</text></svg></button>
      <button class="play-btn" id="playBtn" aria-label="Play">&#9658;</button>
      <button type="button" class="hadhr-skip" id="skipForward10" title="Forward 10 seconds" aria-label="Forward 10 seconds"><svg viewBox="0 0 24 24" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"><path d="M19 11h3V8m-.7 2.5A9 9 0 1 0 21 16"/></g><text x="12" y="16" text-anchor="middle" fill="currentColor" font-size="8" font-weight="700">10</text></svg></button>
    </div>
    <div class="hadhr-now">
      <div id="recordingIdentity"><bdi id="recordingName"></bdi><bdi id="recordingJuz" lang="ar" dir="rtl" hidden></bdi></div>
      <div class="hadhr-timeline">
        <span class="time" id="curTime">0:00</span>
        <input type="range" id="seek" min="0" max="1000" value="0" aria-label="Playback position">
        <span class="time" id="totTime">0:00</span>
      </div>
    </div>
    <div class="hadhr-actions" role="group" aria-label="Playback settings">
      <button type="button" id="playerSpeedBtn" title="Playback speed" aria-label="Playback speed" aria-controls="xpMenu">1×</button>
      <button type="button" id="juzFollowToggle" aria-pressed="false">Follow</button>
    </div>
    <div class="info-bar">
      <div class="info-avatar" id="infoAvatar">AS</div>
      <div class="info-text">
        <div class="info-name" id="infoName">Abu Bakr Al-Shatri</div>
        <div class="info-meta" id="infoMeta">Al-Fatiha 1</div>
      </div>
    </div>
    <button class="transport-btn" id="prevAyahBtn" title="Previous ayah" aria-label="Previous ayah">&#8249;</button>
    <button class="transport-btn" id="nextAyahBtn" title="Next ayah" aria-label="Next ayah">&#8250;</button>
    <select id="speedSelect" class="speed-select" title="Playback speed" aria-label="Playback speed">
      <option value="0.75">0.75×</option>
      <option value="1" selected>1×</option>
      <option value="1.25">1.25×</option>
    </select>
  </div>

  <div class="legacy-mode-controls" aria-hidden="true">
    <button id="modeLetter">Letters</button>
    <button id="modeWord">Words</button>
    <button id="modeMushaf">Mushaf</button>
    <button id="tapWordToggle">Tap words</button>
    <button id="tajweedToggle" class="tajweed-btn" disabled>Tajweed</button>
  </div>
</div>
<button type="button" id="controlsReveal" class="controls-reveal" aria-label="Show playback controls">&#9650;</button>

<div class="credit">Open timings &amp; audio · <a href="https://github.com/Wider-Community/quranic-universal-audio" target="_blank">QUA</a> · <a href="https://github.com/dfordev1/usxv2" target="_blank">QUSX</a> · Hafs &#39;an &#39;Asim</div>

<audio id="player" preload="metadata"></audio>

<script>
const MADANI_PAGE_INDEX = __MADANI_PAGE_INDEX_JSON__;
const MADANI_JUZ_INDEX = __MADANI_JUZ_INDEX_JSON__;
function currentMadaniPageRoute(){ const m=location.pathname.match(/^\/p([1-9]\d{0,2})\/?$/i); return m && +m[1]<=MADANI_PAGE_INDEX.length ? +m[1] : 0; }
const pageRouteNumber = currentMadaniPageRoute();
const SURAH_INDEX = __SURAH_INDEX_JSON__; // 114 entries: {num, name, nameArabic, ayahCount}, from QUSX (github.com/dfordev1/usxv2)

// QPC glyph data: surah -> ayah -> string of PUA glyph chars (one per word
// position + trailing ayah-number glyph). V2 from Tarteel QUL; V1 from
// Quran.com API code_v1. Paired at render time with the matching per-page
// QCF font files from Quran Foundation's CDN.
const GLYPH_V2 = __GLYPH_V2_JSON__;
const GLYPH_V1 = __GLYPH_V1_JSON__;

// Per-page QCF fonts: key = "v1:50" / "v2:50" / "v4:50".
const loadedPageFonts = new Set();
const loadingPageFonts = new Map();
const failedPageFonts = new Set();
let mushafFontRepaint = 0;
const QCF_FONT_URL = {
  v1: (p) => 'https://verses.quran.foundation/fonts/quran/hafs/v1/woff2/p' + p + '.woff2',
  v2: (p) => 'https://verses.quran.foundation/fonts/quran/hafs/v2/woff2/p' + p + '.woff2',
  v4: (p) => 'https://verses.quran.foundation/fonts/quran/hafs/v4/colrv1/woff2/p' + p + '.woff2',
};
const QCF_FAMILY_PREFIX = { v1: 'QCF1P', v2: 'QCFP', v4: 'QCFT' };
async function ensurePageFont(edition,page){
  if(!page||!QCF_FONT_URL[edition])return false;
  const key=edition+':'+page;
  if(loadedPageFonts.has(key))return true;
  if(failedPageFonts.has(key))return false;
  if(loadingPageFonts.has(key))return loadingPageFonts.get(key);
  const job=(async()=>{
    try{
      const font=new FontFace(QCF_FAMILY_PREFIX[edition]+page,'url('+QCF_FONT_URL[edition](page)+')');
      await font.load();
      document.fonts.add(font);loadedPageFonts.add(key);
      return true;
    }catch(_){failedPageFonts.add(key);return false;}
  })();
  loadingPageFonts.set(key,job);
  try{return await job;}finally{loadingPageFonts.delete(key);}
}

// A late font can still replace the readable fallback.
function mushafFallbackNotice(page, message) {
  page.removeAttribute('aria-busy');
  const notice=page.querySelector('.mushaf-font-status');
  if(notice){
    notice.classList.remove('mushaf-font-placeholder');
    notice.textContent=message;
  }
  requestAnimationFrame(markShortMushafLines);
}
function watchMushafPageFont(page) {
  if(!page?.dataset.fontPending||page.dataset.fontWaiting)return;
  page.dataset.fontWaiting='true';
  const grace=setTimeout(()=>{
    if(page.isConnected)mushafFallbackNotice(page,'Showing readable Arabic while the Madani font loads.');
  },4000);
  ensurePageFont(page.dataset.fontPending,+page.dataset.pageNum).then(ready=>{
    clearTimeout(grace);
    if(!page.isConnected)return;
    delete page.dataset.fontWaiting;
    if(!ready){
      delete page.dataset.fontPending;
      mushafFallbackNotice(page,'Madani font unavailable. Showing readable Arabic.');
      return;
    }
    if(!page.classList.contains('is-visible')||mushafFontRepaint)return;
    mushafFontRepaint=requestAnimationFrame(()=>{
      mushafFontRepaint=0;
      if(!page.isConnected||readerPresentation!=='reading')return;
      renderMushafPages(currentPageIdx);updateHighlight();
    });
  });
}

async function ensureTajweedFont(page) {
  return ensurePageFont('v4', page);
}

const RECITERS = __RECITERS_JSON__; // local packs first (ids start with "local_"); rest are QUA HF configs
let RECITER_CONFIG = RECITERS[0][0]; // may fall back after probing the local pack
const LOCAL_RECITER_ID = 'local_alhadr';
// Local reciters use a small timing index and load the requested surah or juz on demand.
// (local_alhadr = Al-Hadr, local_para = Para recitation). ?pack=<folder> still works: a listed pack id
// selects that reciter; any other folder (a preview such as local_alhadr_m4a) stands in for Al-Hadr.
const LOCAL_PACK_OVERRIDE = (()=>{try{const v=new URLSearchParams(location.search).get('pack');return v&&/^[a-z0-9_-]+$/i.test(v)?v:'';}catch(_){return '';}})();
if (LOCAL_PACK_OVERRIDE && RECITERS.some(r => r[0] === LOCAL_PACK_OVERRIDE)) RECITER_CONFIG = LOCAL_PACK_OVERRIDE;
function localPackDirFor(id) {
  if (id === LOCAL_RECITER_ID && LOCAL_PACK_OVERRIDE && !RECITERS.some(r => r[0] === LOCAL_PACK_OVERRIDE)) return LOCAL_PACK_OVERRIDE;
  return id;
}
let LOCAL_PACK_DIR = localPackDirFor(RECITER_CONFIG.startsWith('local_') ? RECITER_CONFIG : LOCAL_RECITER_ID);
const LOCAL_MANIFESTS = {};      // pack dir -> normalized manifest
const LOCAL_PACK_STATE = {};     // pack dir -> true (loaded) / false (missing)
let LOCAL_MANIFEST = null;       // the current local reciter's manifest
let LOCAL_ALHADR_AVAILABLE = null; // availability of the current local pack (null = not probed)
function selectLocalPack(id) {   // point LOCAL_* at the pack of local reciter `id`
  LOCAL_PACK_DIR = localPackDirFor(id);
  LOCAL_MANIFEST = LOCAL_MANIFESTS[LOCAL_PACK_DIR] || null;
  LOCAL_ALHADR_AVAILABLE = LOCAL_PACK_DIR in LOCAL_PACK_STATE ? LOCAL_PACK_STATE[LOCAL_PACK_DIR] : null;
}
let currentAudioKey = null; // actual audio file identity, not just a timestamp
let audioSeekToken=0, pendingAudioSeek=null, readerLoadToken=0, readerLoading=false;
function readerAudioUrl(url){
  try{return new URL(url,document.baseURI).href;}catch(_){return String(url||'');}
}
function readerAudioMatches(url){
  return !!url && readerAudioUrl(audio.currentSrc||audio.src)===readerAudioUrl(url);
}
function cancelPendingAudioSeek(){
  audioSeekToken++;
  if(pendingAudioSeek?.cleanup)pendingAudioSeek.cleanup();
  pendingAudioSeek=null;
}

function isLocalReciter() { return String(RECITER_CONFIG).startsWith('local_'); }

function firstOnlineReciter() {
  const hit = RECITERS.find(r => !String(r[0]).startsWith('local_'));
  return hit ? hit[0] : RECITERS[0][0];
}

const localManifestLoads = new Map(), localFullLoads = new Map();
const localTimingLoads = new Map();
const SPLIT_TIMING_DIR = 'timings-v1';
async function readLocalJson(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(url + ' (' + response.status + ')');
  return response.json();
}
function shareLocalLoad(cache, key, load) {
  if (!cache.has(key)) cache.set(key, load().catch(err => {
    cache.delete(key);
    throw err;
  }));
  return cache.get(key);
}
function localFullManifest(dir) {
  return shareLocalLoad(localFullLoads,dir,async () => {
    const m=await readLocalJson(dir+'/manifest.json');
    if (!m.surahs || !Array.isArray(m.tracks) || !Array.isArray(m.surahNumbers)) throw new Error('Invalid timing manifest for '+dir);
    return normalizeLocalManifest(m);
  });
}
function syncLocalPack(dir) {
  if (LOCAL_PACK_DIR === dir) {
    LOCAL_MANIFEST = LOCAL_MANIFESTS[dir] || null;
    LOCAL_ALHADR_AVAILABLE = LOCAL_PACK_STATE[dir];
  }
}
async function ensureLocalManifest() {
  if (isLocalReciter()) selectLocalPack(RECITER_CONFIG);
  const dir=LOCAL_PACK_DIR;
  if (LOCAL_MANIFEST) return LOCAL_MANIFEST;
  return shareLocalLoad(localManifestLoads,dir,async () => {
    let manifest;
    try {
      if (['local_alhadr','local_para'].includes(dir)) {
        try {
          const index = await readLocalJson(dir+'/'+SPLIT_TIMING_DIR+'/index.json');
          if (!Array.isArray(index.tracks) || !Array.isArray(index.surahNumbers) || !index.juzRefs) throw new Error('Invalid timing index');
          manifest = normalizeLocalManifest(index);
        } catch (_) { /* Previous releases and local installs still have the full pack. */ }
      }
      manifest ||= await localFullManifest(dir);
    } catch (err) {
      LOCAL_PACK_STATE[dir] = false;
      syncLocalPack(dir);
      throw err;
    }
    LOCAL_MANIFESTS[dir] = manifest;
    LOCAL_PACK_STATE[dir] = true;
    syncLocalPack(dir);
    return manifest;
  });
}
async function loadLocalTiming(manifest, dir, kind, num) {
  if (!manifest.juzRefs) {
    return kind === 'juz' ? collectLocalJuzAyahs(manifest, num) : manifest.surahs[String(num)];
  }
  return shareLocalLoad(localTimingLoads,dir+'/'+kind+'-'+num,async () => {
    try {
      const shard = await readLocalJson(dir+'/'+SPLIT_TIMING_DIR+'/'+kind+'-'+num+'.json');
      if (!shard.ayahs?.length) throw new Error('Empty timing data');
      const rows = shard.ayahs;
      if (kind === 'surah') {
        if (rows.some(a => +a.surah !== num)) throw new Error('Wrong surah timings');
        return normalizeLocalManifest({...manifest,tracks:[],surahs:{[num]:shard}}).surahs[num];
      }
      const refs = manifest.juzRefs[num];
      if (rows.length !== refs?.length || rows.some((a,i) =>
          +a.juz !== num || +a.surah !== refs[i][0] || +a.ayah !== refs[i][1])) throw new Error('Wrong juz timings');
      return normalizeLocalManifest({...manifest,tracks:[],surahs:{[num]:shard}}).surahs[num].ayahs;
    } catch (_) {
      const full = await localFullManifest(dir);
      return kind === 'juz' ? collectLocalJuzAyahs(full,num) : full.surahs[String(num)];
    }
  });
}

/** Soft probe of the current local reciter's pack — never throws. */
async function probeLocalAlhadr() {
  selectLocalPack(isLocalReciter() ? RECITER_CONFIG : LOCAL_RECITER_ID);
  if (LOCAL_ALHADR_AVAILABLE === true && LOCAL_MANIFEST) return true;
  if (LOCAL_ALHADR_AVAILABLE === false) return false;
  try { await ensureLocalManifest(); return true; }
  catch (_) { return false; }
}

function applyLocalAlhadrAvailability() {
  for (const opt of (reciterSelect ? reciterSelect.querySelectorAll('option[value^="local_"]') : [])) {
    const dir = localPackDirFor(opt.value), state = LOCAL_PACK_STATE[dir];
    opt.hidden = false;
    opt.disabled = state === false;
    const name=RECITERS.find(row=>row[0]===opt.value)?.[1]||opt.value;
    opt.textContent=name+(state===false?' (unavailable)':'');
  }
  if (!LOCAL_ALHADR_AVAILABLE && isLocalReciter()) {
    RECITER_CONFIG = firstOnlineReciter();
    if (reciterSelect) reciterSelect.value = RECITER_CONFIG;
    refreshReciterInfo();
    browseMode = 'surah';
    if (browseModeSelect) browseModeSelect.value = 'surah';
    if (surahSelect) surahSelect.style.display = '';
    if (juzSelect) juzSelect.style.display = 'none';
  }
  if (browseModeSelect) {
    const juzOpt = browseModeSelect.querySelector('option[value="juz"]');
    if (juzOpt) juzOpt.disabled = !isLocalReciter();
  }
}

// Optional manifest.audioBase (Internet Archive) rewrites relative juz paths
// to absolute URLs so GitHub Pages can run Al-Hadr without shipping audio.
// Set preferLocalAudio: true in the manifest to keep relative paths for offline.
// Juz 1–3 MP3 files were independently downloaded and probed in audit run
// 45358930585. Their durations match the manifest within 0.0005 seconds, but they are
// VBR: Chrome seeks VBR MP3 by estimate. Recording Chrome's real output after seeks in
// juz-01.mp3 put the sound up to 5.5 s away from audio.currentTime (so highlights land on
// the wrong word), while juz-01.ogg stayed within 0.008 s. Use the exact-seeking OGG/Opus
// wherever the browser plays it; the MP3 is only for browsers without OGG (older Safari/iOS).
function readerAuditedAudioUrl(url,base,canPlayOgg=readerCanPlayOgg()){
  const auditedBase='https://archive.org/download/quran-al-hadr-recitation/juz';
  if(base!==auditedBase||typeof url!=='string'||!url.startsWith(auditedBase+'/'))return url;
  if(canPlayOgg)return url;
  return url.replace(/\/juz-(0[123])\.(ogg|opus)$/i,'/juz-$1.mp3');
}
function readerCanPlayOgg(){
  try{return !!(typeof Audio!=='undefined'&&new Audio().canPlayType('audio/ogg; codecs="vorbis"'));}catch(_){return false;}
}
const LOCAL_AUDIO_RELEASES = [
  { pack:'al-hadr', archive:'https://archive.org/download/QuranicRecitationAlHadr', file:/^juz-(0[1-9]|[12]\d|30)\.m4a$/ },
  { pack:'para', archive:'https://archive.org/download/para-07', file:/^para-(0[1-9]|[12]\d|30)\.m4a$/ }
];
function hadhrMirrorAudio(url,host=globalThis.location?.hostname||'',origin=globalThis.location?.origin||'') {
  if(host!=='hadhr.pages.dev'&&!host.endsWith('.hadhr.pages.dev'))return url;
  for(const item of LOCAL_AUDIO_RELEASES){
    const name=url.slice(item.archive.length+1);
    if(url===item.archive+'/'+name&&item.file.test(name))return origin+'/recitation/v1/'+item.pack+'/'+name;
  }
  return url;
}
function hadhrArchiveAudio(url,origin=globalThis.location?.origin||'') {
  for(const item of LOCAL_AUDIO_RELEASES){
    const root=origin+'/recitation/v1/'+item.pack+'/';
    if(url.startsWith(root)&&item.file.test(url.slice(root.length)))return item.archive+'/'+url.slice(root.length);
  }
  return null;
}
function normalizeLocalManifest(m) {
  const base = (m.audioBase || '').replace(/\/$/, '');
  m._remoteAudioBase = base || '';
  const preferLocal = m.preferLocalAudio === true;
  if (!base || preferLocal) return m;
  const canPlayOgg = readerCanPlayOgg();
  const fix = (p) => {
    if (!p) return p;
    const url=/^https?:\/\//i.test(p)?p:base+'/'+p.split('/').pop();
    return hadhrMirrorAudio(readerAuditedAudioUrl(url,base,canPlayOgg));
  };
  for (const t of (m.tracks || [])) t.audio = fix(t.audio);
  for (const sn of Object.keys(m.surahs || {})) {
    for (const a of (m.surahs[sn].ayahs || [])) a.audio = fix(a.audio);
  }
  return m;
}

// Archive.org ships ogg for juz 1–21 and 23, but juz 22 and 25–30 are opus-only.
// Exact-seeking containers first; VBR MP3 last (its seeks drift, see readerAuditedAudioUrl).
const AUDIO_EXT_FALLBACKS = ['.ogg', '.opus', '.mp3'];

function audioBasename(path) {
  if (!path) return null;
  const name = path.split('/').pop();
  return name || null;
}

function audioUrlWithExt(path, ext) {
  const name = audioBasename(path);
  if (!name) return null;
  const stem = name.replace(/\.(ogg|opus|mp3|m4a)$/i, '');
  const newName = stem + ext;
  if (/^https?:\/\//i.test(path)) {
    const parts = path.split('/');
    parts[parts.length - 1] = newName;
    return parts.join('/');
  }
  const base = LOCAL_MANIFEST && LOCAL_MANIFEST._remoteAudioBase;
  if (base) return base + '/' + newName;
  const parts = path.split('/');
  parts[parts.length - 1] = newName;
  return parts.join('/');
}

function nextAudioFallback(failedUrl, triedSet) {
  const name = audioBasename(failedUrl);
  if (!name) return null;
  const original = hadhrArchiveAudio(failedUrl);
  if (original && !triedSet.has(original)) return original;
  const currentExt = (name.match(/\.(ogg|opus|mp3|m4a)$/i) || [])[0] || '.ogg';
  if (!/^https?:\/\//i.test(failedUrl)) {
    const base = LOCAL_MANIFEST && LOCAL_MANIFEST._remoteAudioBase;
    if (base) {
      const remote = base + '/' + name;
      if (!triedSet.has(remote)) return remote;
    }
  }
  // Mirror hosts first (manifest.audioFallbackBases): when a whole archive.org storage server is
  // unreachable (e.g. a DNS resolver that cannot see a new host), the same recording elsewhere still
  // plays. Exact-seeking containers first; VBR MP3 only as the last resort.
  const stem = name.replace(/\.(ogg|opus|mp3|m4a)$/i, '');
  for (const fb of (LOCAL_MANIFEST && LOCAL_MANIFEST.audioFallbackBases) || []) {
    for (const ext of ['.m4a', '.ogg', '.opus', '.mp3']) {
      const alt = String(fb).replace(/\/$/, '') + '/' + stem + ext;
      if (!triedSet.has(alt)) return alt;
    }
  }
  for (const ext of AUDIO_EXT_FALLBACKS) {
    if (ext === currentExt.toLowerCase()) continue;
    const alt = audioUrlWithExt(failedUrl, ext);
    if (alt && !triedSet.has(alt)) return alt;
  }
  return null;
}

function readerLocalDurationIssue(expected,actual,requiredEnd=0){
  if(!Number.isFinite(expected)||expected<=0)return 'Missing expected recording duration';
  if(!Number.isFinite(actual)||actual<=0)return 'Recording duration unavailable';
  if(Number.isFinite(requiredEnd)&&requiredEnd>actual+.075)return 'Recording ends before the requested ayah (required '+requiredEnd.toFixed(2)+'s, received '+actual.toFixed(2)+'s)';
  if(Math.abs(expected-actual)>Math.max(2,expected*.005))return 'Al-Hadr duration mismatch (expected '+expected.toFixed(2)+'s, received '+actual.toFixed(2)+'s)';
  return null;
}
function readerRetryLocalAudio(v,idx,ms,autoplay,reason){
  if(!isLocalReciter()||!LOCAL_MANIFEST||VERSES[idx]!==v||!v.audio)return false;
  const from=v.audio;
  const tried=new Set((audio.dataset.audioTriedUrls||'').split('|').filter(Boolean));
  tried.add(from);
  const next=nextAudioFallback(from,tried);
  if(!next){audio.dataset.audioTriedUrls=[...tried].join('|');return false;}
  cancelPendingAudioSeek();
  audio.dataset.audioTriedUrls=[...tried,next].join('|');
  VERSES.forEach(x=>{if(x.audio===from)x.audio=next;});
  currentAudioKey=next;
  loadStatusEl.classList.remove('error');
  loadStatusEl.textContent=reason+' — trying '+audioBasename(next)+'…';
  seekToWordMs(ms,idx,autoplay);
  return true;
}
function audioIsReadyFor(url) {
  if (!url || !audio.src) return false;
  if (currentAudioKey !== url) return false;
  // HAVE_METADATA or better — safe to seek/play.
  return audio.readyState >= 1 && readerAudioMatches(url);
}

function refreshSurahAvailability() {
  const localNums = isLocalReciter() && LOCAL_MANIFEST
    ? new Set(LOCAL_MANIFEST.surahNumbers)
    : null;
  for (const opt of surahSelect.options) {
    const n = +opt.value;
    if (!localNums) {
      opt.disabled = false;
      opt.textContent = opt.textContent.replace(/ — no local timing$/, '');
      continue;
    }
    const base = SURAH_INDEX.find(s => s.num === n);
    const label = n + '. ' + base.name + ' (' + base.nameArabic + ')';
    if (localNums.has(n)) {
      opt.disabled = false;
      opt.textContent = label;
    } else {
      opt.disabled = true;
      opt.textContent = label + ' — no local timing';
    }
  }
}

function seekVerseStart(idx, autoplay) {
  const v = VERSES[idx];
  if (!v) return;
  seekToWordMs(v.source_offset_ms, idx, autoplay);
}

// Seek to an absolute ms position in the current (or target) verse's audio file.
function readerWordTapTarget(v,wIdx,verses){
  const idx=verses.indexOf(v);
  if(idx<0||!Number.isInteger(wIdx)||wIdx<1||wIdx>(v.qusxWords||[]).length)return null;
  const rows=getWordWindows(v).filter(w=>w[0]===wIdx&&readerContainsTime(v,Number(v.source_offset_ms)+w[1]));
  return {idx,ms:v.alignmentVerified!==false&&rows.length?Number(v.source_offset_ms)+Number(rows[0][1]):Number(v.source_offset_ms)};
}
function handleWordTap(v, wIdx, verseIdx, absStart) {
  if(readerLoading)return;
  const target=readerWordTapTarget(v,wIdx,VERSES);
  if(!target)return;
  verseIdx=target.idx;absStart=target.ms;
  cancelTapWordStop();
  if (!tapWordMode) {
    seekToWordMs(absStart, verseIdx, true);
    return;
  }

  // Standalone playback uses the same measured interval as highlighting.
  const rows=getWordWindows(v);
  const rowIndex = rows.findIndex(row => row[0] === wIdx);
  const row = rowIndex >= 0 ? rows[rowIndex] : null;
  if(!row||v.alignmentVerified===false||!readerContainsTime(v,absStart)){seekVerseStart(verseIdx,true);return;}
  const nextStart = rows[rowIndex + 1]?.[1];
  const endRel = Math.min(row[2], nextStart ?? row[2]);
  playMeasuredInterval(v, verseIdx, absStart, Number(v.source_offset_ms) + endRel);
}

function playMeasuredInterval(v, verseIdx, absStart, stopAt) {
  cancelTapWordStop();
  const token = tapPlaybackToken;
  seekToWordMs(absStart, verseIdx, true);
  const watchFrame = () => {
    if (token !== tapPlaybackToken) return;
    if(pendingAudioSeek){tapFrameId=requestAnimationFrame(watchFrame);return;}
    if(readerLoading||VERSES[verseIdx]!==v||currentVerseIdx!==verseIdx||!readerAudioMatches(v.audio)||loadStatusEl.classList.contains('error')){cancelTapWordStop();return;}
    const now = audio.currentTime * 1000;
    if (now >= stopAt) {
      audio.pause();
      tapFrameId = 0;
      return;
    }
    tapFrameId = requestAnimationFrame(watchFrame);
  };
  tapFrameId = requestAnimationFrame(watchFrame);
}

function seekToWordMs(absMs,verseIdx,autoplay){
  const v=VERSES[verseIdx];if(!v)return;
  cancelPendingAudioSeek();
  if(!v.audio||!readerValidSpan(v.source_offset_ms,v.duration_ms)){audio.pause();currentAudioKey=null;currentVerseIdx=verseIdx;clearHighlights();refreshScrubber(verseIdx);refreshInfoBar(verseIdx);scrollToPlayback(verseIdx,true);loadStatusEl.textContent='No aligned audio for '+v.surah+':'+v.ayah+' in this reciter.';loadStatusEl.classList.add('error');return;}
  if(!readerContainsTime(v,absMs))absMs=Number(v.source_offset_ms);
  readerVisualIdx=verseIdx;readerVisualSeekFloor=absMs;
  const token=audioSeekToken,request={token,verse:v,idx:verseIdx,ms:absMs,autoplay:!!autoplay};
  pendingAudioSeek=request;
  currentVerseIdx=verseIdx;lastScrollKey='';clearHighlights();
  refreshScrubber(verseIdx);refreshInfoBar(verseIdx);syncPageToVerse(verseIdx,true);
  const ready=audioIsReadyFor(v.audio);
  audio.pause();
  const current=()=>pendingAudioSeek===request&&audioSeekToken===token&&VERSES[verseIdx]===v;
  const cleanup=()=>{
    clearTimeout(timer);audio.removeEventListener('loadedmetadata',apply);
    audio.removeEventListener('durationchange',apply);audio.removeEventListener('canplay',apply);
    audio.removeEventListener('seeked',verify);audio.removeEventListener('canplay',verify);audio.removeEventListener('durationchange',verify);
  };
  request.cleanup=cleanup;
  const fail=message=>{
    if(!current())return;
    cleanup();pendingAudioSeek=null;cancelTapWordStop();audio.pause();clearHighlights();
    loadStatusEl.textContent=message;loadStatusEl.classList.add('error');
  };
  const verify=()=>{
    if(!current()||!request.seekIssued||audio.seeking||!readerAudioMatches(v.audio))return;
    if(!v.clipRelative&&isLocalReciter()){
      const track=LOCAL_MANIFEST?.tracks?.find(t=>Number(t.juz)===Number(v.localJuz));
      const issue=readerLocalDurationIssue(Number(track?.durationSeconds),audio.duration,(Number(v.source_offset_ms)+Number(v.duration_ms))/1000);
      if(issue){if(audio.readyState<3)return;if(readerRetryLocalAudio(v,verseIdx,absMs,request.autoplay,issue))return;fail(issue+'. No matching format available. Recitation stopped.');return;}
    }
    // absMs was already clamped inside this ayah, so landing within 75 ms of it confirms the seek.
    // (Checking currentTime against the ayah span failed when the browser reported 1027.599999 for
    // a seek to 1027.600: the seek never confirmed and playback never started, e.g. at 18:10.)
    if(Math.abs(audio.currentTime-absMs/1000)>.075)return;
    cleanup();pendingAudioSeek=null;currentVerseIdx=verseIdx;
    loadStatusEl.classList.remove('error');
    refreshScrubber(verseIdx);refreshInfoBar(verseIdx);syncPageToVerse(verseIdx,true);
    scrollToPlayback(verseIdx,true);updateHighlight();
    if(request.autoplay)audio.play().catch(()=>{if(audioSeekToken!==token)return;cancelTapWordStop();loadStatusEl.textContent='Tap Play to continue recitation.';});
    saveResumeState();
  };
  const apply=()=>{
    if(!current()||request.seekIssued||!readerAudioMatches(v.audio)||audio.readyState<1)return;
    const duration=audio.duration;
    if(!v.clipRelative&&isLocalReciter()){
      const track=LOCAL_MANIFEST?.tracks?.find(t=>Number(t.juz)===Number(v.localJuz));
      const expected=Number(track?.durationSeconds);
      const issue=readerLocalDurationIssue(expected,duration,(Number(v.source_offset_ms)+Number(v.duration_ms))/1000);
      if(issue){
        // Streaming metadata can be provisional until the browser has buffered media.
        if(audio.readyState<3)return;
        if(readerRetryLocalAudio(v,verseIdx,absMs,request.autoplay,issue))return;
        fail(issue+'. No matching format available. Recitation stopped.');return;
      }
    }
    if(Number.isFinite(duration)){
      if(absMs/1000>duration+.15){fail('Audio does not contain the requested ayah. Recitation stopped.');return;}
      if(v.clipRelative&&Math.abs(duration-v.duration_ms/1000)>Math.max(.75,v.duration_ms/1000*.03)){fail('Audio clip duration differs from its timing data. Recitation stopped.');return;}
    }
    request.seekIssued=true;
    try{audio.currentTime=absMs/1000;}catch(e){fail('Could not seek recitation: '+e.message);return;}
    verify();
  };
  const timer=setTimeout(()=>{
    if(!current())return;
    const track=LOCAL_MANIFEST?.tracks?.find(t=>Number(t.juz)===Number(v.localJuz));
    const issue=!v.clipRelative&&isLocalReciter()?readerLocalDurationIssue(Number(track?.durationSeconds),audio.duration,(Number(v.source_offset_ms)+Number(v.duration_ms))/1000):null;
    if(!v.clipRelative&&isLocalReciter()&&readerRetryLocalAudio(v,verseIdx,absMs,request.autoplay,issue||'Could not confirm audio position'))return;
    fail(issue?issue+'. No matching format available. Recitation stopped.':'Could not confirm the audio position. Tap Play to retry.');
  },15000);
  audio.addEventListener('loadedmetadata',apply);
  audio.addEventListener('durationchange',apply);
  audio.addEventListener('canplay',apply);
  audio.addEventListener('seeked',verify);
  audio.addEventListener('canplay',verify);audio.addEventListener('durationchange',verify);
  if(!ready){
    if(currentAudioKey!==v.audio)audio.dataset.audioTriedUrls='';
    currentAudioKey=v.audio;
    audio.src=v.audio;audio.load();
  }else apply();
}

// Extend each word's end to the next word's start so gaps between ASR words
// still keep the previous word highlighted (e.g. pause after ٱللَّهِ).
// Also repair zero-duration ASR stamps (start===end) which otherwise never
// satisfy `ms < end` and appear as missing mid-ayah highlights.
// Keep measured word intervals, not guessed gap-fill windows.
function getWordWindows(v) {
  if (v._wordWindows) return v._wordWindows;
  const duration=Number(v.duration_ms);
  v._wordWindows=(v.words||[]).filter(row=>Array.isArray(row)&&Number.isInteger(row[0])&&Number.isFinite(row[1])&&Number.isFinite(row[2])&&row[1]>=0&&row[2]>row[1]&&row[1]<duration).map(([w,s,e])=>[w,s,Math.min(e,duration)]).sort((a,b)=>a[1]-b[1]||a[0]-b[0]);
  return v._wordWindows;
}
function readerVisualClockMs(mediaMs,delayMs){
  if(!Number.isFinite(mediaMs))return NaN;
  const delay=Number(delayMs);
  return mediaMs-(Number.isFinite(delay)?Math.min(3000,Math.max(0,delay)):0);
}
function activeWordAtMs(v,ms){
  if(v.alignmentVerified===false||!readerContainsTime(v,ms))return null;
  const rel=ms-Number(v.source_offset_ms);
  // If measured words overlap, use the most recent onset. In silence,
  // highlight no word instead of holding a stale word indefinitely.
  let active=null;
  for(const [w,s,e] of getWordWindows(v)){
    if(s>rel)break;
    if(rel<e)active=w;
  }
  return active;
}

function ensureAudioForVerse(idx, autoplay) {
  const v=VERSES[idx];if(!v)return;
  if(!v.audio){seekVerseStart(idx,autoplay);return;}
  if(pendingAudioSeek?.verse===v){pendingAudioSeek.autoplay=!!autoplay;return;}
  if(audioIsReadyFor(v.audio)&&currentVerseIdx===idx&&!audio.seeking&&readerContainsTime(v,audio.currentTime*1000)&&!loadStatusEl.classList.contains('error')){
    if(autoplay&&audio.paused)audio.play().catch(()=>{loadStatusEl.textContent='Tap Play to continue recitation.';});
    return;
  }
  seekVerseStart(idx,autoplay);
}

// Per-surah ayah-count deltas across qira'at numbering traditions (Warsh,
// Qalun, Ad-Duri, Shu'bah vs Hafs/Kufi) — only the 55 surahs where they
// actually diverge; a surah absent from this map counts identically in
// every tradition. From QUSX's own data/diff-report.json.
const TRADITION_DIFFS = __TRADITION_DIFFS_JSON__;
const TRADITION_DIFFS_BY_SURAH = {};
for (const entry of TRADITION_DIFFS) TRADITION_DIFFS_BY_SURAH[entry.surah] = entry;

// cumulative row offset per surah, for jumping straight to any surah's rows
// in the HF datasets-server API without paging through the whole dataset
let cum = 0;
const SURAH_OFFSET = {};
for (const s of SURAH_INDEX) { SURAH_OFFSET[s.num] = cum; cum += s.ayahCount; }

let VERSES = [];        // current surah's verses, fetched live
let MORPHOLOGY = {};    // 'ayah:position' -> {root,stem,lemma,text}, fetched live from QUSX
let currentSurah = 1;

// QUSX ships the SAME word text/morphology across all print layouts —
// only page/line placement differs. Script faces:
//   madani-v1/v2/v4 → per-page QCF PUA glyph fonts (+ glyph maps)
//   qatar           → UthmanicHafs Unicode
//   indopak-*       → IndoPak Nastaleeq Unicode
//   nastaleeq       → KFGQPC Nastaleeq Unicode
const LAYOUTS = [
  ['madani-v2', 'Madani V2 (KFGQPC glyphs)'],
  ['madani-v1', 'Madani V1 (KFGQPC glyphs)'],
  ['madani-v4-tajweed', 'Madani V4 Tajweed (glyphs)'],
  ['qatar', 'Mushaf Qatar (Uthmani)'],
  ['indopak-15', 'IndoPak 15-line (Nastaleeq)'],
  ['indopak-9-gaba', 'IndoPak 9-line (Gaba)'],
  ['indopak-13-qudratullah', 'IndoPak 13-line (Qudratullah)'],
  ['indopak-13-taj', 'IndoPak 13-line (Taj Co.)'],
  ['indopak-16-taj', 'IndoPak 16-line (Taj Co.)'],
  ['nastaleeq', 'KFGQPC Nastaleeq 15-line'],
];
let currentLayout = 'madani-v2';

function layoutProfile() {
  switch (currentLayout) {
    case 'madani-v1':
      return { kind: 'glyph', glyph: 'v1', pageFont: 'v1', tajweedCapable: false, unicodeFamily: null };
    case 'madani-v4-tajweed':
      return { kind: 'glyph', glyph: 'v2', pageFont: 'v4', tajweedCapable: true, tajweedForced: true, unicodeFamily: null };
    case 'madani-v2':
      return { kind: 'glyph', glyph: 'v2', pageFont: 'v2', tajweedCapable: true, unicodeFamily: null };
    case 'qatar':
      return { kind: 'unicode', glyph: null, pageFont: null, tajweedCapable: false, unicodeFamily: 'UthmanicHafs' };
    case 'nastaleeq':
      return { kind: 'unicode', glyph: null, pageFont: null, tajweedCapable: false, unicodeFamily: 'KFGQPCNastaleeq' };
    default:
      // All IndoPak line-count variants share the IndoPak Nastaleeq face;
      // QUSX still supplies each edition's own page/line pins.
      return { kind: 'unicode', glyph: null, pageFont: null, tajweedCapable: false, unicodeFamily: 'IndoPakNastaleeq' };
  }
}
function activeGlyphMap() {
  const g = layoutProfile().glyph;
  if (g === 'v1') return GLYPH_V1;
  if (g === 'v2') return GLYPH_V2;
  return null;
}
function mushafSupportsTajweed() {
  return layoutProfile().tajweedCapable === true;
}

// Unicode faces for Letter/Word modes. Mushaf Madani layouts still use QCF
// per-page glyph fonts; this picker only affects letter/word highlighting.
const TEXT_FONTS = [
  ['auto', 'Automatic · match the reading mode'],
  ['uthmanic', 'Uthmanic Hafs · Madani'],
  ['scheherazade', 'Scheherazade New · classical'],
  ['amiri-quran', 'Amiri Quran · literary'],
  ['noto-naskh', 'Noto Naskh Arabic · clean'],
  ['lateef', 'Lateef · open and elegant'],
  ['harmattan', 'Harmattan · compact Naskh'],
  ['mirza', 'Mirza · calligraphic'],
  ['indopak', 'IndoPak Nastaleeq'],
  ['kfgqpc-nastaleeq', 'KFGQPC Nastaleeq'],
  ['noto-nastaliq', 'Noto Nastaliq Urdu'],
];
const TEXT_FONT_CSS = {
  scheherazade: "'Scheherazade New', 'UthmanicHafs', 'Traditional Arabic', serif",
  uthmanic: "'UthmanicHafs', 'Scheherazade New', 'Traditional Arabic', serif",
  'amiri-quran': "'Amiri Quran', 'UthmanicHafs', 'Scheherazade New', serif",
  'noto-naskh': "'Noto Naskh Arabic', 'Scheherazade New', serif",
  lateef: "'Lateef', 'Scheherazade New', serif",
  harmattan: "'Harmattan', 'Scheherazade New', serif",
  mirza: "'Mirza', 'Scheherazade New', serif",
  'noto-nastaliq': "'Noto Nastaliq Urdu', 'KFGQPCNastaleeq', serif",
  indopak: "'IndoPakNastaleeq', 'KFGQPCNastaleeq', 'Traditional Arabic', serif",
  'kfgqpc-nastaleeq': "'KFGQPCNastaleeq', 'IndoPakNastaleeq', 'Traditional Arabic', serif",
};
let currentTextFont = localStorage.getItem('quran-text-font') || 'auto';
if (!TEXT_FONTS.some(([k]) => k === currentTextFont)) currentTextFont = 'auto';

function resolveTextFontKey() {
  if (currentTextFont !== 'auto') return currentTextFont;
  // Letter mode needs safe combining marks; Word can take the mushaf-like face.
  if (mode === 'letter') return 'scheherazade';
  const family = layoutProfile().unicodeFamily;
  if (family === 'UthmanicHafs') return 'uthmanic';
  if (family === 'IndoPakNastaleeq') return 'indopak';
  if (family === 'KFGQPCNastaleeq') return 'kfgqpc-nastaleeq';
  // Madani glyph layouts have no Unicode family — use QPC Uthmani for Word.
  if (layoutProfile().kind === 'glyph') return 'uthmanic';
  return 'scheherazade';
}
function textFontCss() {
  return TEXT_FONT_CSS[resolveTextFontKey()] || TEXT_FONT_CSS.scheherazade;
}
function textFontIsNastaleeq() {
  const k = resolveTextFontKey();
  return k === 'indopak' || k === 'kfgqpc-nastaleeq' || k === 'noto-nastaliq';
}

let mode = 'letter'; // internal renderer: 'letter' | 'word' | 'mushaf'
// Hadhr opens as a Mushaf. Translation is an on-demand study view, never a startup preference.
let readerPresentation='reading';
let readerGlossEnabled=false, readerGlossLanguage='en';
const readerLetterRanges=new WeakMap();
let experience = localStorage.getItem('quran-experience') || 'read';
if (pageRouteNumber && experience==='explore') experience='read';
if (!['read', 'follow', 'explore'].includes(experience)) experience = 'read';
let readingStyle = pageRouteNumber ? 'authentic' : (localStorage.getItem('quran-reading-style') || 'authentic');
if (!['authentic', 'reflow'].includes(readingStyle)) readingStyle = 'authentic';
let followPreference = localStorage.getItem('quran-follow-mode') || 'word';
if (!['word', 'letter'].includes(followPreference)) followPreference = 'word';
document.body.classList.add('follow-mode-' + mode);
let textScript = pageRouteNumber ? 'uthmani' : (localStorage.getItem('quran-text-script') || 'uthmani');
if (!['uthmani', 'uthmani-simple'].includes(textScript)) textScript = 'uthmani';
let tapWordMode = localStorage.getItem('quran-tap-word-audio') === '1';
let tapFrameId = 0;
let tapPlaybackToken = 0;
function cancelTapWordStop() {
  tapPlaybackToken++;
  if (tapFrameId) cancelAnimationFrame(tapFrameId);
  tapFrameId = 0;
}
let tajweedOn = false; // Mushaf-mode-only: colored tajweed rules via QCF V4
let currentVerseIdx = 0;
// Transport and delayed visual position are independent.
let readerVisualIdx=-1,readerVisualSeekFloor=-Infinity;
let userSeeking = false;

const versesEl = document.getElementById('verses');
const mushafPagesEl = document.getElementById('mushafPages');
const audio = document.getElementById('player');
const playBtn = document.getElementById('playBtn');
const prevAyahBtn = document.getElementById('prevAyahBtn');
const nextAyahBtn = document.getElementById('nextAyahBtn');
const controlsEl = document.querySelector('.controls');
const controlsRevealBtn = document.getElementById('controlsReveal');
const seek = document.getElementById('seek');
const curTimeEl = document.getElementById('curTime');
const totTimeEl = document.getElementById('totTime');
const surahSelect = document.getElementById('surahSelect');
const juzSelect = document.getElementById('juzSelect');
const browseModeSelect = document.getElementById('browseModeSelect');
const reciterSelect = document.getElementById('reciterSelect');
const scriptSelect = document.getElementById('scriptSelect');
if (scriptSelect) scriptSelect.value = textScript;
const readingStyleSelect = document.getElementById('readingStyleSelect');
const followModeSelect = document.getElementById('followModeSelect');
const highlightDelaySelect=document.getElementById('highlightDelaySelect');
let highlightDelayMs=0;
try{
  const stored=localStorage.getItem('qusx-alhadr-highlight-delay-ms');
  if(highlightDelaySelect&&[...highlightDelaySelect.options].some(o=>o.value===stored))highlightDelayMs=Number(stored);
}catch(_){}
if(highlightDelaySelect){
  highlightDelaySelect.value=String(highlightDelayMs);
  highlightDelaySelect.addEventListener('change',()=>{
    highlightDelayMs=Number(highlightDelaySelect.value)||0;
    try{localStorage.setItem('qusx-alhadr-highlight-delay-ms',String(highlightDelayMs));}catch(_){}
    lastScrollKey='';updateHighlight();
  });
}
function readerHighlightTimeMs(){
  return readerVisualClockMs(audio.currentTime*1000,isLocalReciter()?highlightDelayMs:0);
}
const typographyPanel = document.getElementById('typographyPanel');
const fontRow = document.getElementById('fontRow');
if (readingStyleSelect) readingStyleSelect.value = readingStyle;
if (followModeSelect) followModeSelect.value = followPreference;
const textSizeRange = document.getElementById('textSizeRange');
const textSizeNumber = document.getElementById('textSizeNumber');
const lineHeightRange = document.getElementById('lineHeightRange');
const lineHeightValue = document.getElementById('lineHeightValue');
const typeReset = document.getElementById('typeReset');
const TYPOGRAPHY_VERSION = '3';
if (localStorage.getItem('quran-typography-version') !== TYPOGRAPHY_VERSION) {
  localStorage.setItem('quran-text-size-px', '32');
  localStorage.setItem('quran-line-height', '1.42');
  localStorage.setItem('quran-typography-version', TYPOGRAPHY_VERSION);
}
let textSize = Number(localStorage.getItem('quran-text-size-px')) || 32;
let lineHeight = Number(localStorage.getItem('quran-line-height')) || 1.42;
function clampTypography() {
  textSize = Math.max(12, Math.min(120, Math.round(textSize)));
  lineHeight = Math.max(1.1, Math.min(2.1, Math.round(lineHeight * 100) / 100));
}
function applyTypography() {
  clampTypography();
  document.documentElement.style.setProperty('--reader-size', textSize + 'px');
  document.documentElement.style.setProperty('--reader-leading', String(lineHeight));
  if (textSizeRange) textSizeRange.value = String(Math.max(18, Math.min(72, textSize)));
  if (textSizeNumber) textSizeNumber.value = String(textSize);
  if (lineHeightRange) lineHeightRange.value = String(lineHeight);
  if (lineHeightValue) lineHeightValue.textContent = lineHeight.toFixed(2);
  requestAnimationFrame(markShortMushafLines);
}
function saveTypography() {
  localStorage.setItem('quran-text-size-px', String(textSize));
  localStorage.setItem('quran-line-height', String(lineHeight));
}
applyTypography();
textSizeRange.addEventListener('input', () => { textSize = Number(textSizeRange.value); saveTypography(); applyTypography(); });
textSizeNumber.addEventListener('input', () => { textSize = Number(textSizeNumber.value) || 32; saveTypography(); applyTypography(); });
lineHeightRange.addEventListener('input', () => { lineHeight = Number(lineHeightRange.value); saveTypography(); applyTypography(); });
typeReset.addEventListener('click', () => { textSize = 32; lineHeight = 1.42; saveTypography(); applyTypography(); });
const loadStatusEl = document.getElementById('loadStatus');
const infoAvatar = document.getElementById('infoAvatar');
const infoName = document.getElementById('infoName');

// Local juz 404 → Archive.org; ogg 404 → opus/mp3 (juz 22+ on IA are opus-only).
audio.addEventListener('error', () => {
  cancelTapWordStop();
  if(readerLoading&&!pendingAudioSeek)return;
  if(!isLocalReciter()||!LOCAL_MANIFEST){cancelPendingAudioSeek();clearHighlights();loadStatusEl.textContent='Recitation audio unavailable. Select another reciter or retry Play.';loadStatusEl.classList.add('error');return;}
  const v = VERSES[currentVerseIdx] || VERSES[0];
  if (!v) return;
  const from = currentAudioKey || v.audio;
  if (!from) return;
  const triedSet = new Set((audio.dataset.audioTriedUrls || '').split('|').filter(Boolean));
  triedSet.add(from);
  const next = nextAudioFallback(from, triedSet);
  if (!next) {
    if (loadStatusEl) {
      cancelPendingAudioSeek();clearHighlights();
      loadStatusEl.textContent = 'Audio failed to load for this juz';
      loadStatusEl.classList.add('error');
    }
    return;
  }
  audio.dataset.audioTriedUrls = [...triedSet, next].join('|');
  VERSES.forEach(x => { if (x.audio === from) x.audio = next; });
  currentAudioKey = next;
  if (loadStatusEl) {
    const msg = /^https?:\/\//i.test(from)
      ? 'Trying alternate audio format…'
      : 'Local audio missing — trying Archive.org…';
    loadStatusEl.textContent = msg;
    loadStatusEl.classList.remove('error');
  }
  const idx = currentVerseIdx || 0;
  const resumePlay=pendingAudioSeek?pendingAudioSeek.autoplay:!audio.paused;
  const resumeMs=pendingAudioSeek?.ms??(audio.currentTime*1000);
  cancelPendingAudioSeek();
  const target=VERSES[idx];
  const start=Number(target.source_offset_ms),end=start+Number(target.duration_ms);
  seekToWordMs(resumeMs>=start&&resumeMs<end?resumeMs:start,idx,resumePlay);
});

let browseMode = 'surah'; // 'surah' | 'juz'
let currentJuz = null;
let pageViewMode = localStorage.getItem('quran-page-view') || 'page'; // 'page' | 'scroll'
let followScrollMode = localStorage.getItem('quran-follow-scroll') || 'keep-up'; // 'keep-up' | 'nearest' | 'off'
let grammarHoverOn = localStorage.getItem('quran-grammar-hover') === '1';
let grammarClickOn = localStorage.getItem('quran-grammar-click') === '1';
let currentPageIdx = 0;
// Manual browsing is not a seek. Keep the selected sheet until audio leaves its current sheet.
let followManualAudioPage = null;
let mushafPageCount = 0;

const pageViewSelect = document.getElementById('pageViewSelect');
const followScrollSelect = document.getElementById('followScrollSelect');
const grammarHoverToggle = document.getElementById('grammarHoverToggle');
const grammarClickToggle = document.getElementById('grammarClickToggle');
const pageNavEl = document.getElementById('pageNav');
const pagePrevBtn = document.getElementById('pagePrev');
const pageNextBtn = document.getElementById('pageNext');
const pageLabelEl = document.getElementById('pageLabel');
async function openMadaniPage(n){
  const row=MADANI_PAGE_INDEX[n-1];
  if(!row)return;
  const [juz,surah,ayah,tail]=row;
  currentLayout='madani-v2';
  if(layoutSelect)layoutSelect.value=currentLayout;
  pageViewMode='page';
  pageViewSelect.value='page';
  const opts={resumeSurah:surah,resumeAyah:ayah,keepPlaying:false,openPage:n,pageTailJuz:tail};
  if(isLocalReciter()&&LOCAL_ALHADR_AVAILABLE)await loadJuz(juz,opts);
  else await loadSurah(surah,opts);
}
function madaniPageUrl() {
  const page=mushafPagesEl.querySelectorAll('.mushaf-page')[currentPageIdx];
  if(!page||!['madani-v1','madani-v2','madani-v4-tajweed'].includes(currentLayout))return null;
  const n=+page.dataset.pageNum;
  if(!(n>=1&&n<=MADANI_PAGE_INDEX.length))return null;
  const url=new URL(location.href);
  url.pathname='/p'+n;
  url.hash='';
  return url;
}
function updateMadaniPageRoute(){
  if(currentLayout!=='madani-v2'||(!currentMadaniPageRoute()&&location.pathname!=='/'))return;
  const url=madaniPageUrl();
  if(url&&url.href!==location.href)history.replaceState(history.state,'',url);
}
if(pageLabelEl)pageLabelEl.addEventListener('click',async()=>{
  const url=madaniPageUrl();
  if(!url)return;
  try{await navigator.clipboard.writeText(url.href);xpToast('Page link copied');}
  catch(_){history.replaceState(history.state,'',url);xpToast('Page link is in the address bar');}
});
if (pageViewSelect) pageViewSelect.value = pageViewMode;
if (followScrollSelect) followScrollSelect.value = followScrollMode;
if (grammarHoverToggle) grammarHoverToggle.checked = grammarHoverOn;
if (grammarClickToggle) grammarClickToggle.checked = grammarClickOn;

function applyGrammarSettings(hidePanels) {
  document.body.classList.toggle('grammar-hover-on', grammarHoverOn);
  document.body.classList.toggle('grammar-click-on', grammarClickOn);
  if (hidePanels) {
    if (!grammarHoverOn) hideMorphTip();
    if (!grammarClickOn) hideInspector();
  }
}
applyGrammarSettings(false);

function bindGrammarHandlers(wordSpan, morph, v, wIdx) {
  if (!morph) return;
  wordSpan.classList.add('has-morph');
  wordSpan.tabIndex = 0;
  wordSpan.addEventListener('mouseenter', () => {
    if (grammarHoverOn) showMorphTip(wordSpan, morph);
  });
  wordSpan.addEventListener('mouseleave', hideMorphTip);
  wordSpan.addEventListener('focus', () => {
    if (grammarHoverOn) showMorphTip(wordSpan, morph);
  });
  wordSpan.addEventListener('blur', hideMorphTip);
  wordSpan.addEventListener('click', () => {
    if (grammarClickOn || experience === 'explore') showInspector(wordSpan, morph, v, wIdx);
  });
}

function verseDomScope(v) {
  return '[data-surah="' + v.surah + '"][data-ayah="' + v.ayah + '"]';
}

function applyPageViewMode() {
  if(readerPresentation==='translation'){mushafPagesEl.classList.remove('page-mode');pageNavEl?.classList.remove('visible');return;}
  if (!mushafPagesEl) return;
  mushafPagesEl.classList.toggle('page-mode', pageViewMode === 'page');
  if (pageNavEl) pageNavEl.classList.toggle('visible', pageViewMode === 'page' && mushafPageCount > 0);
  if (pageViewMode === 'page') showMushafPage(currentPageIdx);
  else {
    mushafPagesEl.querySelectorAll('.mushaf-page').forEach(p => {p.classList.add('is-visible');watchMushafPageFont(p);});
  }
}

function showMushafPage(i) {
  const pages = mushafPagesEl.querySelectorAll('.mushaf-page');
  mushafPageCount = pages.length;
  if (!mushafPageCount) {
    if (pageNavEl) pageNavEl.classList.remove('visible');
    return;
  }
  currentPageIdx = Math.max(0, Math.min(i, mushafPageCount - 1));
  pages.forEach((p, pi) => p.classList.toggle('is-visible', pageViewMode !== 'page' || pi === currentPageIdx));
  const visible = pages[currentPageIdx];
  watchMushafPageFont(visible);
  const adjacent=pages[currentPageIdx+1];
  if(visible?.dataset.fontPending&&adjacent?.dataset.fontPending){
    ensurePageFont(visible.dataset.fontPending,+visible.dataset.pageNum).then(()=>{
      if(visible.isConnected&&adjacent.isConnected&&adjacent.dataset.fontPending)ensurePageFont(adjacent.dataset.fontPending,+adjacent.dataset.pageNum);
    });
  }else if(adjacent?.dataset.fontPending)ensurePageFont(adjacent.dataset.fontPending,+adjacent.dataset.pageNum);
  requestAnimationFrame(markShortMushafLines);
  const pageNum = visible && visible.dataset.pageNum ? visible.dataset.pageNum : (currentPageIdx + 1);
  if (pageLabelEl) {
    // One page indicator: the pager carries page + juz; the in-page header is hidden in this mode.
    const juzText = (visible?.querySelector('.mushaf-page-header')?.textContent.match(/Juz \d+/) || [''])[0];
    pageLabelEl.textContent = 'Page ' + pageNum + (juzText ? ' · ' + juzText : '');
    const supported=['madani-v1','madani-v2','madani-v4-tajweed'].includes(currentLayout) && +pageNum>=1 && +pageNum<=MADANI_PAGE_INDEX.length;
    pageLabelEl.disabled=!supported;
    pageLabelEl.title=supported?'Copy Madina page link':'Short page links are for the Madina Mushaf';
    pageLabelEl.setAttribute('aria-label',supported?'Copy link to Madina page '+pageNum:'Page '+pageNum);
  }
  refreshPageNavButtons();
  if (pageNavEl) pageNavEl.classList.toggle('visible', pageViewMode === 'page' && mushafPageCount > 0);
}

function canGoPrevMushafPage() {
  if (currentPageIdx > 0) return true;
  if (browseMode === 'juz') return prevLocalJuz(currentJuz || 0) != null;
  if (isLocalReciter()) return prevLocalSurah(currentSurah) != null;
  return currentSurah > 1;
}
function canGoNextMushafPage() {
  if (currentPageIdx < mushafPageCount - 1) return true;
  if (browseMode === 'juz') return nextLocalJuz(currentJuz || 0) != null;
  if (isLocalReciter()) return nextLocalSurah(currentSurah) != null;
  return currentSurah < 114;
}
function refreshPageNavButtons() {
  if (pagePrevBtn) pagePrevBtn.disabled = !canGoPrevMushafPage();
  if (pageNextBtn) pageNextBtn.disabled = !canGoNextMushafPage();
}

function seekToFirstVerseOnVisiblePage(autoplay) {
  const page = mushafPagesEl.querySelectorAll('.mushaf-page')[currentPageIdx];
  const first = page && page.querySelector('.word[data-surah][data-ayah]');
  if (!first) return;
  const s = +first.dataset.surah, a = +first.dataset.ayah;
  const vi = VERSES.findIndex(v => v.surah === s && v.ayah === a);
  if(vi>=0){
    const v=VERSES[vi],wi=Number(first.dataset.word);
    const row=(v.words||[]).find(r=>r[0]===wi);
    seekToWordMs(Number(v.source_offset_ms)+(row?Number(row[1]):0),vi,!!autoplay);
  }
}

let pageNavBusy = false;
async function goMushafPage(delta) {
  if (pageNavBusy || pageViewMode !== 'page') return;
  const target = currentPageIdx + delta;
  if (target >= 0 && target < mushafPageCount) {
    // Cancel an in-flight follow scroll from the previous printed page.
    window.scrollTo({top:window.scrollY,behavior:'instant'});
    followManualAudioPage = !audio.paused && readerVisualIdx >= 0
      ? pageIndexForVerse(readerVisualIdx,readerActiveWordForVerse(VERSES[readerVisualIdx])) : null;
    showMushafPage(target);
    lastScrollKey='';
    clearHighlights();
    if(audio.paused && browseMode!=='juz'){seekToFirstVerseOnVisiblePage(false);saveResumeState();}
    else updateHighlight();
    updateMadaniPageRoute();
    return;
  }
  if(!audio.paused && browseMode==='juz')return;
  // Cross surah / juz boundary (Madani page 1 → 2 often means Fatiha → Baqarah).
  pageNavBusy = true;
  try {
    if(currentMadaniPageRoute()&&currentLayout==='madani-v2'&&isLocalReciter()&&LOCAL_ALHADR_AVAILABLE){
      const n=+mushafPagesEl.querySelectorAll('.mushaf-page')[currentPageIdx]?.dataset.pageNum+delta;
      if(n>=1&&n<=MADANI_PAGE_INDEX.length)await openMadaniPage(n);
      return;
    }
    if (delta > 0) {
      if (browseMode === 'juz') {
        const next = nextLocalJuz(currentJuz || 0);
        if (next == null) return;
        await loadJuz(next, { openPage: 'first' });
      } else {
        const next = isLocalReciter()
          ? nextLocalSurah(currentSurah)
          : (currentSurah < 114 ? currentSurah + 1 : null);
        if (next == null) return;
        await loadSurah(next, { openPage: 'first' });
      }
    } else {
      if (browseMode === 'juz') {
        const prev = prevLocalJuz(currentJuz || 0);
        if (prev == null) return;
        await loadJuz(prev, { openPage: 'last' });
      } else {
        const prev = isLocalReciter()
          ? prevLocalSurah(currentSurah)
          : (currentSurah > 1 ? currentSurah - 1 : null);
        if (prev == null) return;
        await loadSurah(prev, { openPage: 'last' });
      }
    }
  } finally {
    pageNavBusy = false;
    updateMadaniPageRoute();
  }
}

function pageIndexForVerse(idx,wordIdx){
  const v=VERSES[idx];if(!v)return 0;
  const pages=mushafPagesEl.querySelectorAll('.mushaf-page');
  const scope=verseDomScope(v);
  if(wordIdx!=null){
    for(let i=0;i<pages.length;i++)if(pages[i].querySelector('.word'+scope+'[data-word="'+wordIdx+'"]'))return i;
  }
  // Keep a visible page if the current ayah crosses a page boundary and
  // there is no timed word yet. Otherwise use the first page of the ayah.
  if(pages[currentPageIdx]?.querySelector('.word'+scope))return currentPageIdx;
  for(let i=0;i<pages.length;i++)if(pages[i].querySelector('.word'+scope))return i;
  if(v.page!=null)for(let i=0;i<pages.length;i++)if(String(pages[i].dataset.pageNum)===String(v.page))return i;
  return currentPageIdx;
}
function readerActiveWordForVerse(v){
  if(!v)return null;
  if(pendingAudioSeek?.verse===v)return activeWordAtMs(v,pendingAudioSeek.ms)??1;
  if(v.audio!==currentAudioKey||!readerAudioMatches(v.audio))return null;
  return activeWordAtMs(v,readerHighlightTimeMs());
}
function syncPageToVerse(idx, explicit=false){
  if(!explicit)return;
  followManualAudioPage=null;
  if(readerPresentation==='translation'||pageViewMode!=='page')return;
  const v=VERSES[idx];if(!v)return;
  const pi=pageIndexForVerse(idx,readerActiveWordForVerse(v));
  const pages=mushafPagesEl.querySelectorAll('.mushaf-page');
  if(pi!==currentPageIdx||!pages[pi]?.classList.contains('is-visible')){showMushafPage(pi);lastScrollKey='';}
}

if (pageViewSelect) {
  pageViewSelect.addEventListener('change', () => {
    pageViewMode = pageViewSelect.value;
    localStorage.setItem('quran-page-view', pageViewMode);
    applyPageViewMode();
    if (VERSES[currentVerseIdx]) scrollToPlayback(currentVerseIdx, true);
  });
}
if (followScrollSelect) {
  followScrollSelect.addEventListener('change', () => {
    followScrollMode = followScrollSelect.value;
    localStorage.setItem('quran-follow-scroll', followScrollMode);
    if (followScrollMode !== 'off' && VERSES[currentVerseIdx]) {
      scrollToPlayback(currentVerseIdx, true);
    }
  });
}
if (grammarHoverToggle) {
  grammarHoverToggle.addEventListener('change', () => {
    grammarHoverOn = grammarHoverToggle.checked;
    localStorage.setItem('quran-grammar-hover', grammarHoverOn ? '1' : '0');
    applyGrammarSettings(true);
  });
}
if (grammarClickToggle) {
  grammarClickToggle.addEventListener('change', () => {
    grammarClickOn = grammarClickToggle.checked;
    localStorage.setItem('quran-grammar-click', grammarClickOn ? '1' : '0');
    applyGrammarSettings(true);
  });
}
if (pagePrevBtn) pagePrevBtn.addEventListener('click', () => goMushafPage(-1));
if (pageNextBtn) pageNextBtn.addEventListener('click', () => goMushafPage(1));

SURAH_INDEX.forEach(s => {
  const opt = document.createElement('option');
  opt.value = s.num;
  opt.textContent = s.num + '. ' + s.name + ' (' + s.nameArabic + ')';
  surahSelect.appendChild(opt);
});
surahSelect.addEventListener('change', () => {
  browseMode = 'surah';
  currentJuz = null;
  loadSurah(+surahSelect.value);
});

function refreshJuzSelect() {
  juzSelect.innerHTML = '';
  if (!LOCAL_MANIFEST || !LOCAL_MANIFEST.tracks) return;
  const juzes = [...new Set(LOCAL_MANIFEST.tracks.map(t => t.juz))].sort((a, b) => a - b);
  juzes.forEach(j => {
    const opt = document.createElement('option');
    opt.value = j;
    const tr = LOCAL_MANIFEST.tracks.find(t => t.juz === j);
    const obs = tr && tr.observed
      ? (tr.observed.start[0] + ':' + tr.observed.start[1] + '–' + tr.observed.end[0] + ':' + tr.observed.end[1])
      : '';
    opt.textContent = 'Juz ' + j + (obs ? ' (' + obs + ')' : '');
    if (currentJuz === j) opt.selected = true;
    juzSelect.appendChild(opt);
  });
}

browseModeSelect.addEventListener('change', async () => {
  browseMode = browseModeSelect.value;
  if (browseMode === 'juz') {
    if (!isLocalReciter()) {
      loadStatusEl.textContent = 'Juz mode needs the Al-Hadr (local alignments) reciter';
      loadStatusEl.classList.add('error');
      browseModeSelect.value = 'surah';
      browseMode = 'surah';
      return;
    }
    await ensureLocalManifest();
    refreshJuzSelect();
    surahSelect.style.display = 'none';
    juzSelect.style.display = '';
    const j = currentJuz || +juzSelect.value || (LOCAL_MANIFEST.tracks[0] && LOCAL_MANIFEST.tracks[0].juz) || 1;
    juzSelect.value = String(j);
    await loadJuz(j);
  } else {
    surahSelect.style.display = '';
    juzSelect.style.display = 'none';
    currentJuz = null;
    await loadSurah(currentSurah || 1);
  }
});
juzSelect.addEventListener('change', () => loadJuz(+juzSelect.value));

RECITERS.forEach(([config, name]) => {
  const opt = document.createElement('option');
  opt.value = config;
  opt.textContent = name;
  if (config === RECITER_CONFIG) opt.selected = true;
  reciterSelect.appendChild(opt);
});
function reciterInitials(name) {
  return name.split(/[\s(]/).filter(Boolean).slice(0, 2).map(w => w[0]).join('').toUpperCase();
}
const hadhrJuzFormatter=new Intl.NumberFormat('ar',{numberingSystem:'arab',useGrouping:false});
function syncHadhrRecordingIdentity(v){
  const name=RECITERS.find(row=>row[0]===RECITER_CONFIG)?.[1]||'Quran recitation';
  const local=isLocalReciter();
  const n=document.getElementById('recordingName'), j=document.getElementById('recordingJuz');
  if(n.textContent!==name)n.textContent=name;
  n.lang=local?'ar':'';
  const juz=local&&(browseMode==='juz'?currentJuz:(v?.localJuz||v?.juz));
  j.hidden=!juz;
  const part=juz ? (Number(juz)===1?'الجزء الأول':'الجزء '+hadhrJuzFormatter.format(juz)) : '';
  if(j.textContent!==part)j.textContent=part;
}
function refreshReciterInfo() {
  const name = RECITERS.find(r => r[0] === RECITER_CONFIG)?.[1] || RECITER_CONFIG;
  infoName.textContent = name;
  infoAvatar.textContent = reciterInitials(name);
  syncHadhrRecordingIdentity();
}
reciterSelect.addEventListener('change', async () => {
  const switchFrom=VERSES[currentVerseIdx];
  saveResumeState(); // keep the outgoing reciter's own position before switching
  RECITER_CONFIG = reciterSelect.value;
  refreshReciterInfo();
  if (!isLocalReciter() && browseMode === 'juz') {
    browseMode = 'surah';
    browseModeSelect.value = 'surah';
    surahSelect.style.display = '';
    juzSelect.style.display = 'none';
  }
  browseModeSelect.querySelector('option[value="juz"]').disabled = !isLocalReciter();
  if (isLocalReciter()) {
    try {
      await ensureLocalManifest();
      refreshSurahAvailability();
      refreshJuzSelect();
      // Prefer Fatiha (always in juz 1 pack); else first available local surah.
      const want = LOCAL_MANIFEST.surahNumbers.includes(currentSurah) ? currentSurah : LOCAL_MANIFEST.surahNumbers[0];
      surahSelect.value = String(want);
      if (browseMode === 'juz') await loadJuz(currentJuz || LOCAL_MANIFEST.tracks[0].juz, {resumeSurah:switchFrom?.surah,resumeAyah:switchFrom?.ayah});
      else await loadSurah(want);
    } catch (err) {
      LOCAL_ALHADR_AVAILABLE = false;
      applyLocalAlhadrAvailability();
      loadStatusEl.textContent = err.message + ' — switched to an online reciter.';
      loadStatusEl.classList.add('error');
      refreshSurahAvailability();
      await loadSurah(currentSurah || 1);
    }
  } else {
    refreshSurahAvailability();
    loadSurah(currentSurah);
  }
});
refreshReciterInfo();
browseModeSelect.querySelector('option[value="juz"]').disabled = !isLocalReciter();

const layoutSelect = document.getElementById('layoutSelect');
LAYOUTS.forEach(([key, name]) => {
  const opt = document.createElement('option');
  opt.value = key;
  opt.textContent = name;
  if (key === currentLayout) opt.selected = true;
  layoutSelect.appendChild(opt);
});
layoutSelect.addEventListener('change', () => {
  currentLayout = layoutSelect.value;
  loadedPageFonts.clear();
  const profile = layoutProfile();
  if (profile.tajweedForced) {
    tajweedOn = true;
    tajweedBtn.classList.add('on');
  } else if (!profile.tajweedCapable) {
    tajweedOn = false;
    tajweedBtn.classList.remove('on');
  }
  tajweedBtn.disabled = mode !== 'mushaf' || !mushafSupportsTajweed() || !!profile.tajweedForced;
  // Reloads QUSX pins for this layout — keep audio position/play state.
  const resume = {
    continuePlayback: true,
    keepPlaying: !audio.paused,
    resumeAt: audio.currentTime,
    resumeVerseIdx: currentVerseIdx,
  };
  if (browseMode === 'juz' && currentJuz != null) loadJuz(currentJuz, resume);
  else loadSurah(currentSurah, resume);
});

const fontSelect = document.getElementById('fontSelect');
TEXT_FONTS.forEach(([key, name]) => {
  const opt = document.createElement('option');
  opt.value = key;
  opt.textContent = name;
  if (key === currentTextFont) opt.selected = true;
  fontSelect.appendChild(opt);
});
fontSelect.disabled = mode === 'mushaf';
fontSelect.addEventListener('change', () => {
  currentTextFont = fontSelect.value;
  localStorage.setItem('quran-text-font', currentTextFont);
  if (!VERSES.length) return;
  // Re-paint only — never pause or seek the recitation.
  const playing = !audio.paused;
  const t = audio.currentTime;
  const idx = currentVerseIdx;
  renderMushafPages();
  lastScrollKey = '';
  currentVerseIdx = idx;
  refreshScrubber(idx);
  refreshInfoBar(idx);
  updateHighlight();
  scrollToPlayback(idx, true);
  if (Math.abs(audio.currentTime - t) > 0.05) {
    try { audio.currentTime = t; } catch (_) {}
  }
  if (playing && audio.paused) audio.play().catch(() => {});
});

// Theme toggle — the actual data-theme attribute was already set pre-paint
// by the inline script in <head>; this just wires up the button and
// persists explicit user choices, which always beat the OS preference.
const themeToggleBtn = document.getElementById('themeToggle');
const chromeMoreBtn = document.getElementById('chromeMoreBtn');
const chromeMoreEl = document.getElementById('chromeMore');
if (chromeMoreBtn && chromeMoreEl) {
  chromeMoreBtn.addEventListener('click', () => {
    const open = chromeMoreEl.classList.toggle('open');
    chromeMoreEl.hidden = !open;
    chromeMoreBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
}
function refreshThemeIcon() {
  const isLight = document.documentElement.getAttribute('data-theme') === 'light';
  themeToggleBtn.innerHTML = isLight ? '&#9788;' : '&#9789;'; // sun : moon
  themeToggleBtn.title = isLight ? 'Switch to dark mode' : 'Switch to light mode';
}
themeToggleBtn.addEventListener('click', () => {
  const next = document.documentElement.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
  document.documentElement.setAttribute('data-theme', next);
  localStorage.setItem('quran-theme', next);
  refreshThemeIcon();
});
refreshThemeIcon();

function fmtTime(ms) {
  const s = Math.floor(ms / 1000);
  const m = Math.floor(s / 60);
  const r = s % 60;
  return m + ':' + String(r).padStart(2, '0');
}

// Split full-tashkeel Uthmani text into display "clusters": a base letter plus
// any trailing combining marks (harakat, shadda, sukun, tanwin, tatweel,
// superscript alef). Timing may still treat some marks as their own step —
// those are attached back onto the previous letter at render time so the
// browser never paints the dotted-circle placeholder (◌).
const COMBINING_RANGES = [
  [0x064B, 0x0652], // fathatan..sukun
  [0x0653, 0x065F], // maddah/hamza-above-below variants, small marks
  [0x0670, 0x0670], // superscript alef (madd) — combining for display
  [0x06D6, 0x06ED],  // quranic annotation signs
  [0x0610, 0x061A],  // honorific/quranic signs
  [0x0640, 0x0640],  // tatweel
];
function isCombining(cp) {
  for (const [a, b] of COMBINING_RANGES) if (cp >= a && cp <= b) return true;
  return false;
}
function isMarkOnly(text) {
  if (!text) return false;
  for (const ch of text) {
    if (!isCombining(ch.codePointAt(0))) return false;
  }
  return true;
}
// Silent-letter zeros (U+06DF/U+06E0) and empty-centre stop (U+06EB): in
// Letter/Word spans these read as "unknown circle" glyphs even when the
// font shapes them. Mushaf/QCF word glyphs still show the orthographic mark.
const HIDDEN_ORTHO_MARKS_RE = /[\u06DF\u06E0\u06EB]/g;
const ARABIC_RECITATION_MARKS_RE = /[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]/g;
function stripArabicRecitationMarks(text) {
  return String(text || '').replace(ARABIC_RECITATION_MARKS_RE, '').replace(/\u0640/g, '');
}
function displayLetterText(text) {
  const clean = String(text || '').replace(HIDDEN_ORTHO_MARKS_RE, '');
  return textScript === 'uthmani-simple' ? stripArabicRecitationMarks(clean) : clean;
}

// Quran Foundation word-level Uthmani Simple sidecar. QUSX stays authoritative
// for identity, page/line layout and timing; this changes display text only.
const SIMPLE_WORDS = {};
const SIMPLE_WORD_LOADS = {};
function simpleWordKey(v, wIdx) { return v.surah + ':' + v.ayah + ':' + wIdx; }
function visualWordText(v, wIdx, fallback) {
  if (textScript !== 'uthmani-simple') return fallback || '';
  return (SIMPLE_WORDS[v.surah] || {})[simpleWordKey(v, wIdx)]
    || stripArabicRecitationMarks(fallback || '');
}
async function ensureUthmaniSimple(surah) {
  if (SIMPLE_WORDS[surah]) return SIMPLE_WORDS[surah];
  if (SIMPLE_WORD_LOADS[surah]) return SIMPLE_WORD_LOADS[surah];
  SIMPLE_WORD_LOADS[surah] = (async () => {
    const out = {};
    let page = 1, totalPages = 1;
    do {
      const url = 'https://api.quran.com/api/v4/verses/by_chapter/' + surah
        + '?words=true&word_fields=text_uthmani_simple,text_uthmani'
        + '&fields=text_uthmani_simple&per_page=50&page=' + page;
      const res = await fetch(url);
      if (!res.ok) throw new Error('Uthmani Simple request failed: ' + res.status);
      const data = await res.json();
      for (const verse of (data.verses || [])) {
        for (const word of (verse.words || [])) {
          if (word.char_type_name && word.char_type_name !== 'word') continue;
          const pos = Number(word.position);
          if (!pos) continue;
          const value = word.text_uthmani_simple
            || (word.text_uthmani ? stripArabicRecitationMarks(word.text_uthmani) : '');
          if (value) out[verse.verse_key + ':' + pos] = value;
        }
      }
      totalPages = Number(data.pagination && data.pagination.total_pages) || 1;
      page++;
    } while (page <= totalPages);
    SIMPLE_WORDS[surah] = out;
    return out;
  })().catch((err) => {
    console.warn(err);
    SIMPLE_WORDS[surah] = {};
    return SIMPLE_WORDS[surah];
  });
  return SIMPLE_WORD_LOADS[surah];
}
function hydrateSimpleTextForVisibleVerses() {
  if (textScript !== 'uthmani-simple' || !VERSES.length) return;
  const missing = [...new Set(VERSES.map(v => v.surah))].filter(s => !SIMPLE_WORDS[s]);
  if (!missing.length) return;
  Promise.all(missing.map(ensureUthmaniSimple)).then(() => {
    if (textScript === 'uthmani-simple') renderMushafPages();
  });
}
function buildClusters(text) {
  const clusters = [];
  for (const ch of text) {
    if (ch === ' ') continue;
    const cp = ch.codePointAt(0);
    if (isCombining(cp) && clusters.length) {
      clusters[clusters.length - 1] += ch;
    } else {
      clusters.push(ch);
    }
  }
  return clusters;
}

let flatLetters = []; // built up across all verses while rendering, for letter-browse mode; reset per surah load

// Build one timed word span with per-letter children (Letter/Word hybrid).
// Shared by the mushaf-page letter layout so phoneme highlighting works
// inside a continuous page, not only inside classic verse cards.
function getVerseLetterRuns(v) {
  if (v._letterRuns) return v._letterRuns;
  const letters = v.letters;
  const n = letters.word_idx.length;
  const firstRunByWord = new Map();
  const extraWindowsByWord = new Map();
  let i = 0;
  while (i < n) {
    const wIdx = letters.word_idx[i];
    const start = i;
    while (i < n && letters.word_idx[i] === wIdx) i++;
    const run = { wIdx, start, end: i };
    if (!firstRunByWord.has(wIdx)) {
      firstRunByWord.set(wIdx, run);
    } else {
      const absStart = v.source_offset_ms + letters.start_ms[run.start];
      const absEnd = v.source_offset_ms + letters.end_ms[run.end - 1];
      if (!extraWindowsByWord.has(wIdx)) extraWindowsByWord.set(wIdx, []);
      extraWindowsByWord.get(wIdx).push([absStart, absEnd]);
    }
  }
  v._letterRuns = { firstRunByWord, extraWindowsByWord };
  return v._letterRuns;
}

function buildTimedWordSpan(v, wIdx, verseIdx) {
  const letters = v.letters;
  const qusxWords = v.qusxWords || [];
  const wordRow = (v.words || []).find(w => w[0] === wIdx);
  const { firstRunByWord, extraWindowsByWord } = getVerseLetterRuns(v);
  const run = firstRunByWord.get(wIdx);

  // QUSX may expose more words than letter runs — still render with word-level timing.
  if (!run) {
    if (!wordRow) return null;
    const absStart = v.source_offset_ms + wordRow[1];
    const wordSpan = document.createElement('span');
    wordSpan.className = 'word';
    wordSpan.dataset.word = wIdx;
    wordSpan.dataset.ayah = v.ayah;
    wordSpan.dataset.surah = v.surah;
    wordSpan.textContent = visualWordText(v, wIdx, qusxWords[wIdx - 1] || '');
    wordSpan.dataset.startMs = absStart;
    wordSpan.addEventListener('click', (e) => {
      e.stopPropagation();
      handleWordTap(v, wIdx, verseIdx, absStart);
    });
    bindGrammarHandlers(wordSpan, morphFor(v, wIdx), v, wIdx);
    return wordSpan;
  }

  // Always paint ONE visual word from QUSX text. Letter timestamps sometimes
  // contain the same word twice in one contiguous word_idx run when the
  // reciter repeats it — using letters.char naively then shows قالقال etc.
  const wordClusters = buildClusters(visualWordText(v, wIdx, qusxWords[wIdx - 1] || ''));
  const nClusters = wordClusters.length;
  if (!nClusters) return null;

  const runLen = run.end - run.start;
  const extras = [...(extraWindowsByWord.get(wIdx) || [])];
  // Contiguous re-recitation: N full copies of the word under one word_idx.
  let passLen = runLen;
  if (runLen > nClusters && runLen % nClusters === 0) {
    const passes = runLen / nClusters;
    passLen = nClusters;
    for (let p = 1; p < passes; p++) {
      const a = v.source_offset_ms + letters.start_ms[run.start + p * passLen];
      const b = v.source_offset_ms + letters.end_ms[run.start + p * passLen + passLen - 1];
      extras.push([a, b]);
    }
  }

  const wordSpan = document.createElement('span');
  wordSpan.className = 'word';
  wordSpan.dataset.word = wIdx;
  wordSpan.dataset.ayah = v.ayah;
  wordSpan.dataset.surah = v.surah;
  let wordStart = null;

  const appendLetter = (text, absStart, absEnd) => {
    if (wordStart === null) wordStart = absStart;
    const prevVisible = [...wordSpan.children].reverse().find(el => !el.classList.contains('mark-only'));
    // Timing often isolates a combining mark as its own step — attach to
    // previous visible letter for display, keep a zero-width timing ghost.
    if (isMarkOnly(text) && prevVisible) {
      prevVisible.textContent = displayLetterText(prevVisible.textContent + text);
      if (absEnd > +prevVisible.dataset.end) prevVisible.dataset.end = String(absEnd);
      const ghost = document.createElement('span');
      ghost.className = 'letter mark-only';
      ghost.dataset.start = absStart;
      ghost.dataset.end = absEnd;
      ghost.dataset.word = wIdx;
      ghost.dataset.ayah = v.ayah;
      ghost.dataset.surah = v.surah;
      ghost.dataset.gidx = flatLetters.length;
      ghost.dataset.attachPrev = '1';
      ghost.textContent = '';
      flatLetters.push({ verseIdx, verse: v, startMs: absStart, endMs: absEnd, char: text });
      wordSpan.appendChild(ghost);
      return;
    }
    const ch = document.createElement('span');
    ch.className = 'letter';
    ch.dataset.start = absStart;
    ch.dataset.end = absEnd;
    ch.dataset.word = wIdx;
    ch.dataset.ayah = v.ayah;
    ch.dataset.surah = v.surah;
    ch.dataset.gidx = flatLetters.length;
    const raw = isMarkOnly(text) ? ('\u0640' + text) : text;
    ch.textContent = displayLetterText(raw);
    if (!ch.textContent) ch.classList.add('mark-only');
    flatLetters.push({ verseIdx, verse: v, startMs: absStart, endMs: absEnd, char: text });
    wordSpan.appendChild(ch);
  };

  if (nClusters === passLen) {
    for (let c = 0; c < nClusters; c++) {
      const j = run.start + c;
      appendLetter(
        wordClusters[c],
        v.source_offset_ms + letters.start_ms[j],
        v.source_offset_ms + letters.end_ms[j]
      );
    }
  } else {
    // Timed segmentation differs from QUSX clusters (e.g. dagger-alif alone).
    // Still show clusters once; stretch timing across the first pass.
    for (let c = 0; c < nClusters; c++) {
      const j0 = run.start + Math.floor(c * passLen / nClusters);
      const j1 = run.start + Math.max(j0, Math.floor((c + 1) * passLen / nClusters) - 1);
      const jEnd = Math.min(j1, run.start + passLen - 1);
      appendLetter(
        wordClusters[c],
        v.source_offset_ms + letters.start_ms[j0],
        v.source_offset_ms + letters.end_ms[jEnd]
      );
    }
  }

  if (extras.length) {
    const json = JSON.stringify(extras);
    wordSpan.dataset.extraWindows = json;
    wordSpan.querySelectorAll('.letter').forEach(el => { el.dataset.extraWindows = json; });
  }
  if (wordStart != null) {
    wordSpan.dataset.startMs = wordStart;
    wordSpan.addEventListener('click', (e) => {
      e.stopPropagation();
      handleWordTap(v, wIdx, verseIdx, wordStart);
    });
  }
  bindGrammarHandlers(wordSpan, morphFor(v, wIdx), v, wIdx);
  return wordSpan;
}

function renderVerse(v, idx) {
  // Legacy per-ayah card renderer — kept for reference but unused: Letter/Word
  // now share the continuous mushaf page shell (see renderMushafPages).
  const div = document.createElement('div');
  div.className = 'verse';
  div.dataset.idx = idx;

  const numEl = document.createElement('div');
  numEl.className = 'verse-num';
  numEl.textContent = v.surah + ':' + v.ayah;
  if (v.sajda) {
    const badge = document.createElement('span');
    badge.className = 'sajda-badge';
    badge.textContent = '۩ sajda · ' + v.sajda;
    numEl.appendChild(badge);
  }
  div.appendChild(numEl);

  const textEl = document.createElement('div');
  textEl.className = 'verse-text classic-text';

  const wordLines = v.wordLines || [];
  let lastLine = wordLines.length ? wordLines[0] : null;
  const qusxWords = v.qusxWords || [];
  for (let wIdx = 1; wIdx <= qusxWords.length; wIdx++) {
    const thisLine = wordLines[wIdx - 1];
    if (thisLine != null && lastLine != null && thisLine !== lastLine) {
      textEl.appendChild(document.createElement('br'));
    }
    lastLine = thisLine != null ? thisLine : lastLine;
    const wordSpan = buildTimedWordSpan(v, wIdx, idx);
    if (wordSpan) {
      textEl.appendChild(wordSpan);
      textEl.appendChild(document.createTextNode(' '));
    }
  }

  const pin = document.createElement('span');
  pin.className = 'ayah-pin';
  pin.textContent = toArabicDigits(v.ayah);
  textEl.appendChild(pin);
  readerTagAyahMarker(pin,v);

  div.appendChild(textEl);
  div.addEventListener('click', () => jumpToVerse(idx));
  return div;
}

// --- Mushaf mode: a genuinely continuous page, not per-verse cards. Real
// mushaf pages have no visual break between verses at all — words just
// flow, wrapping to a new line only where QUSX's own <line> pins say a
// real mushaf line ends, which often falls MID-ayah. So this groups
// VERSES by page and lays out every word from every verse on that page
// into one shared flow of line-divs, carrying the current line number
// across ayah boundaries within the page (not resetting per verse).

function buildMushafGlyphSpan(v, wIdx, wordStart, verseIdx) {
  const map = activeGlyphMap();
  if (!map) return null;
  const glyphWords = (map[v.surah] || map[String(v.surah)] || {})[v.ayah]
    || (map[v.surah] || map[String(v.surah)] || {})[String(v.ayah)]
    || '';
  const glyphChar = glyphWords[wIdx - 1];
  if (!glyphChar) return null;
  const gSpan = document.createElement('span');
  gSpan.className = 'word mushaf-glyph';
  gSpan.dataset.word = wIdx;
  gSpan.dataset.ayah = v.ayah;
  gSpan.dataset.surah = v.surah;
  gSpan.textContent = glyphChar;
  if (wordStart != null) {
    gSpan.addEventListener('click', (e) => {
      e.stopPropagation();
      handleWordTap(v, wIdx, verseIdx, wordStart);
    });
  }
  return gSpan;
}

// Unicode-script layouts (Qatar / IndoPak / Nastaleeq): plain word text in
// the layout's print face, still wrapped on THIS layout's real page/line
// pins from its own .qusx.xml.
function buildMushafPlainSpan(v, wIdx, wordText, wordStart, verseIdx) {
  if (!wordText) return null;
  const gSpan = document.createElement('span');
  gSpan.className = 'word mushaf-glyph';
  gSpan.dataset.word = wIdx;
  gSpan.dataset.ayah = v.ayah;
  gSpan.dataset.surah = v.surah;
  gSpan.textContent = visualWordText(v, wIdx, wordText);
  if (wordStart != null) {
    gSpan.addEventListener('click', (e) => {
      e.stopPropagation();
      handleWordTap(v, wIdx, verseIdx, wordStart);
    });
  }
  return gSpan;
}

function readerGroupWordPages(verses){
  const groups=[];
  for(const v of verses){
    const count=(v.qusxWords||[]).length;
    if(!count)continue;
    for(let wi=1;wi<=count;wi++){
      const page=v.wordPages?.[wi-1]??v.page;
      let g=groups[groups.length-1];
      if(!g||g.page!==page){g={page,verses:[],segments:[]};groups.push(g);}
      let segment=g.segments[g.segments.length-1];
      if(!segment||segment.v!==v){segment={v,from:wi,to:wi};g.segments.push(segment);g.verses.push(v);}
      else segment.to=wi;
    }
  }
  return groups;
}
function readerPageNumbers(verses){
  return [...new Set(verses.flatMap(v=>[v.page,...(v.wordPages||[])]).filter(Boolean))];
}

// An independent, read-only proof of the DigitalKhatt beta. Use the exact
// QUSX word text and the current page/line pins; never rewrite timing data.
function digitalKhattPageLines(group) {
  const rows=[];
  let line=null, lineNum=null;
  const bismillahShown=new Set();
  for(const segment of group.segments){
    const v=segment.v;
    const words=v.qusxWords||[];
    if(segment.from<1||segment.to>words.length||segment.from>segment.to)throw Error('Invalid page scope');
    const meta=SURAH_INDEX.find(x=>x.num===v.surah);
    if(segment.from===1&&v.ayah===1&&meta?.bismillahPre&&v.surah!==1&&!bismillahShown.has(v.surah)){
      bismillahShown.add(v.surah);
      // Match the existing reader's displayed basmalah exactly.
      const text=v.basmalahWords?.length
        ?v.basmalahWords.map(row=>row[3]||'').join(' ')
        :'بِسْمِ اللَّهِ الرَّحْمَـٰنِ الرَّحِيمِ';
      if(!text.trim())throw Error('Missing basmalah');
      rows.push({text,short:true,bismillah:true});line=null;lineNum=null;
    }
    for(let w=segment.from;w<=segment.to;w++){
      const text=words[w-1];
      if(typeof text!=='string'||!text.trim())throw Error('Missing canonical word');
      const pin=v.wordLines?.[w-1];
      if(pin==null)throw Error('Missing canonical line pin');
      if(!line||pin!==lineNum){
        line={words:[],tokens:[],short:false};rows.push(line);lineNum=pin;
      }
      line.words.push({surah:v.surah,ayah:v.ayah,word:w,text});
      line.tokens.push(text);
    }
    if(segment.to===words.length&&line){
      line.tokens.push('۝'+toArabicDigits(v.ayah));
      if(v.sajda)line.tokens.push('۩');
    }
  }
  return rows.map(row=>row.bismillah?row:{...row,text:row.tokens.join(' '),short:row.words.length<=2||Number(group.page)<=2});
}

let digitalKhattImport=null;
function digitalKhattPreview(group){
  const panel=document.createElement('details');
  panel.className='digital-khatt-preview';
  const summary=document.createElement('summary');
  summary.textContent='DigitalKhatt · New Madina preview (beta)';
  panel.appendChild(summary);
  const notice=document.createElement('p');
  notice.textContent='Read-only comparison. Your normal Mushaf below keeps audio highlighting and word tapping. Uses the same loaded Quran text and source line groups; short lines may wrap on narrow screens.';
  panel.appendChild(notice);
  const status=document.createElement('p');status.setAttribute('role','status');status.hidden=true;
  panel.appendChild(status);
  const body=document.createElement('div');
  body.className='digital-khatt-body';body.lang='ar';body.dir='rtl';
  panel.appendChild(body);
  let generation=0;
  const cleanup=()=>{generation++;body.replaceChildren();body.style.visibility='';panel.removeAttribute('aria-busy');delete panel.dataset.ready;status.hidden=true;};
  panel.addEventListener('toggle',async()=>{
    if(!panel.open){cleanup();return;}
    const id=++generation;
    panel.setAttribute('aria-busy','true');status.hidden=false;status.textContent='Loading DigitalKhatt…';
    try{
      // Loaded only when the reader requests a comparison; no cost on the
      // default path. Keep all renderer assets same-origin and version pinned.
      digitalKhattImport??=import(new URL('vendor/digitalkhatt/main.js',document.baseURI).href);
      await digitalKhattImport;
      if(id!==generation||!panel.isConnected||!panel.open)return;
      const rows=digitalKhattPageLines(group);
      if(!rows.length)throw Error('No source lines available');
      // Do not inject markup or change the Quranic characters. Use textContent.
      const nodes=rows.map(row=>{
        const el=document.createElement('dk-text');el.lang='ar';el.dir='rtl';
        el.setAttribute('block','');
        if(!row.short)el.setAttribute('single-line','');
        else el.classList.add('dk-short');
        if(tajweedOn||layoutProfile().tajweedForced)el.setAttribute('tajweed','');
        el.textContent=row.text;
        return el;
      });
      body.replaceChildren(...nodes);
      // The original remains visible throughout. Reveal the comparison only
      // after every canvas resolves, and fail closed on missing text or glyphs.
      panel.removeAttribute('aria-busy');
      body.style.visibility='hidden';
      let timer;
      try{
        await Promise.race([
          Promise.all(nodes.map((el,i)=>new Promise((resolve,reject)=>{
            const onLayout=()=>{
              const lines=el.layout?.lines;
              if(!lines?.length||!el.shadowRoot?.querySelector('canvas'))return;
              if(lines.some(l=>l.fallback)||lines.map(l=>l.text).join(' ').replace(/ +/g,' ').trim()!==rows[i].text.replace(/ +/g,' ').trim()){
                reject(Error('Unverified line layout'));return;
              }
              el.removeEventListener('dk-layout',onLayout);resolve();
            };
            el.addEventListener('dk-layout',onLayout);onLayout();
          }))),
          new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('Renderer timed out')),25000);})
        ]);
      }finally{clearTimeout(timer);}
      if(id!==generation||!panel.isConnected||!panel.open)return;
      body.style.visibility='';status.textContent='New Madina · same loaded passage · read-only';
      panel.dataset.ready='true';
    }catch(error){
      if(id!==generation||!panel.isConnected||!panel.open)return;
      body.replaceChildren();body.style.visibility='';panel.removeAttribute('aria-busy');
      status.textContent='Preview unavailable for this page. The original Mushaf remains unchanged.';
      delete panel.dataset.ready;
      console.warn('DigitalKhatt preview unavailable',error);
      if(!customElements.get('dk-text'))digitalKhattImport=null;
    }
  });
  return panel;
}

function renderMushafPages(keepPage = null) {
  if(readerPresentation==='translation'){renderVerseReader();return;}
  readerStopGloss();readerClearLetterRange();
  mushafPagesEl.innerHTML = '';
  if (!VERSES.length) return;
  // Both views use intact Arabic word text for Unicode, with ranges for
  // phoneme highlighting. Authentic loaded QCF word glyphs stay unchanged.
  const withLetters = mode !== 'mushaf' || textScript === 'uthmani-simple';
  flatLetters = [];
  hydrateSimpleTextForVisibleVerses();
  const sMeta = SURAH_INDEX.find(x => x.num === currentSurah);

  const pageGroups=readerGroupWordPages(VERSES);

  pageGroups.forEach((g, gi) => {
    const pageDiv = document.createElement('div');
    pageDiv.className = 'mushaf-page';
    pageDiv.dataset.pageIdx = gi;
    if (g.page != null) pageDiv.dataset.pageNum = g.page;

    const header = document.createElement('div');
    header.className = 'mushaf-page-header';
    const juz = g.verses[0].juz;
    const hizb = g.verses[0].hizb;
    const manzil = g.verses[0].manzil;
    // Page and juz only; hizb and manzil stay in the tooltip to keep the reading surface quiet.
    header.textContent = (g.page ? 'Page ' + g.page : '') + (juz ? '  ·  Juz ' + juz : '');
    header.title = [hizb ? 'Hizb ' + hizb : '', manzil ? 'Manzil ' + manzil : ''].filter(Boolean).join(' · ');
    pageDiv.appendChild(header);

    // Per-surah basmalah (not only at the start of the whole view — needed for Juz mode).
    // Injected just before the first ayah of each eligible surah on this page.
    const shownBismillah = new Set();

    const flow = document.createElement('div');
    flow.className = 'verse-text mushaf-text' + (withLetters ? ' with-letters' : '');
    flow.lang='ar';flow.dir='rtl';
    const profile = layoutProfile();
    const fontEdition=profile.pageFont==='v1'?'v1':((tajweedOn||profile.tajweedForced)?'v4':'v2');
    const wantsGlyphs=!withLetters&&profile.kind==='glyph'&&g.page;
    const fontKey=fontEdition+':'+g.page;
    const useGlyphs=wantsGlyphs&&loadedPageFonts.has(fontKey);
    if(wantsGlyphs&&!useGlyphs){
      const failed=failedPageFonts.has(fontKey);
      const notice=document.createElement('div');
      notice.className='mushaf-font-status'+(failed?'':' mushaf-font-placeholder');
      notice.setAttribute('role','status');
      notice.textContent=failed?'Madani font unavailable. Showing readable Arabic.':'Loading Madani Mushaf page.';
      if(!failed){
        pageDiv.dataset.fontPending=fontEdition;
        pageDiv.setAttribute('aria-busy','true');
      }
      pageDiv.appendChild(notice);
    }
    if(!useGlyphs)flow.classList.add('native-words');
    if (useGlyphs) {
      flow.style.fontFamily = QCF_FAMILY_PREFIX[fontEdition] + g.page + ', "Traditional Arabic", serif';
    } else if (withLetters) {
      flow.style.fontFamily = textFontCss();
      if (textFontIsNastaleeq()) flow.classList.add('is-nastaleeq');
    } else if (profile.unicodeFamily) {
      flow.style.fontFamily = "'" + profile.unicodeFamily + "', 'UthmanicHafs', 'Traditional Arabic', serif";
      if (profile.unicodeFamily === 'IndoPakNastaleeq' || profile.unicodeFamily === 'KFGQPCNastaleeq') {
        flow.classList.add('is-nastaleeq');
      }
    } else {
      flow.style.fontFamily = "'UthmanicHafs', 'Traditional Arabic', 'Scheherazade New', serif";
    }

    let curLineNum = null;
    let lineDiv = null;
    for(const segment of g.segments){
      const v=segment.v;
      const verseIdx=VERSES.indexOf(v);
      const vMeta = SURAH_INDEX.find(x => x.num === v.surah);
      if (segment.from===1 && v.ayah === 1 && vMeta && vMeta.bismillahPre && v.surah !== 1 && !shownBismillah.has(v.surah)) {
        shownBismillah.add(v.surah);
        const bismRows = v.basmalahWords;
        const b = document.createElement('div');
        b.className = 'bismillah';
        b.dataset.surah = v.surah;
        if (bismRows && bismRows.length) {
          bismRows.forEach(([wIdx, s, e, text]) => {
            const span = document.createElement('span');
            span.className = 'word bismillah-word';
            span.dataset.bismillah = '1';
            span.dataset.word = wIdx;
            span.dataset.startMs = v.source_offset_ms + s;
            span.dataset.endMs = v.source_offset_ms + e;
            span.textContent = textScript === 'uthmani-simple' ? stripArabicRecitationMarks(text || '') : (text || '');
            const absStart = v.source_offset_ms + s;
            span.addEventListener('click', (e2) => {
              e2.stopPropagation();
              seekToWordMs(absStart, verseIdx, true);
            });
            b.appendChild(span);
            b.appendChild(document.createTextNode(' '));
          });
        } else {
          b.textContent = textScript === 'uthmani-simple'
            ? 'بسم الله الرحمن الرحيم'
            : 'بِسْمِ اللَّهِ الرَّحْمَـٰنِ الرَّحِيمِ';
        }
        // Put basmalah above the flow for first page verse, else as a line break inside flow.
        if (!flow.childNodes.length && pageDiv.childNodes.length <= 1) {
          pageDiv.appendChild(b);
        } else {
          const wrap = document.createElement('div');
          wrap.className = 'mushaf-line is-short';
          wrap.appendChild(b);
          flow.appendChild(wrap);
          lineDiv = null;
          curLineNum = null;
        }
      }
      const wordLines = v.wordLines || [];
      const qusxWords = v.qusxWords || [];
      const wordTimeMs = new Map();
      for (const [wIdx, s] of (v.words || [])) wordTimeMs.set(wIdx, v.source_offset_ms + s);

      for(let wIdx=segment.from;wIdx<=segment.to;wIdx++){
        const thisLine = wordLines[wIdx - 1];
        if (!lineDiv || (thisLine != null && thisLine !== curLineNum)) {
          lineDiv = document.createElement('div');
          lineDiv.className = 'mushaf-line';
          flow.appendChild(lineDiv);
          curLineNum = thisLine;
        }
        const wordStart=wordTimeMs.has(wIdx)?wordTimeMs.get(wIdx):null;
        let word=useGlyphs?buildMushafGlyphSpan(v,wIdx,wordStart,verseIdx):null;
        if(!word){
          word=readerBuildShapedWord(v,wIdx,verseIdx);
          if(useGlyphs)word.classList.add('unicode-fallback');
        }
        lineDiv.appendChild(word);
      }
      if(segment.to!==qusxWords.length)continue;
      if (useGlyphs) {
        // The font's own trailing ayah-number glyph — the real mushaf's
        // ornamental end-of-verse marker, non-interactive (no audio of its
        // own), inline right after the verse's last word like the real page.
        const map = activeGlyphMap() || {};
        const glyphWords = (map[v.surah] || map[String(v.surah)] || {})[v.ayah]
          || (map[v.surah] || map[String(v.surah)] || {})[String(v.ayah)]
          || '';
        const numGlyph = glyphWords[glyphWords.length - 1];
        if (numGlyph && lineDiv) {
          const numSpan = document.createElement('span');
          numSpan.className = 'mushaf-num-glyph';
          numSpan.textContent = numGlyph;
          lineDiv.appendChild(numSpan);
          readerTagAyahMarker(numSpan,v);
        }
      } else if (lineDiv) {
        // Letter/Word hybrid + Unicode layouts: circled ayah pin.
        const pin = document.createElement('span');
        pin.className = 'ayah-pin';
        pin.textContent = toArabicDigits(v.ayah);
        lineDiv.appendChild(pin);
        readerTagAyahMarker(pin,v);
      }
      if (v.sajda && lineDiv) {
        const badge = document.createElement('span');
        badge.className = 'sajda-badge';
        badge.textContent = '۩';
        lineDiv.appendChild(badge);
      }
    }
    if (['madani-v1','madani-v2','madani-v4-tajweed'].includes(currentLayout)) {
      pageDiv.appendChild(digitalKhattPreview(g));
    }
    pageDiv.appendChild(flow);
    mushafPagesEl.appendChild(pageDiv);
  });
  mushafPageCount = pageGroups.length;
  // Keep the viewer on the page that matches the current ayah (or first page).
  currentPageIdx=keepPage ?? pageIndexForVerse(currentVerseIdx,VERSES[currentVerseIdx]?readerActiveWordForVerse(VERSES[currentVerseIdx]):null);
  applyPageViewMode();
  // Defer until fonts/glyphs have laid out so short-line detection is real.
  requestAnimationFrame(() => requestAnimationFrame(markShortMushafLines));
}


function readerFitScale(available,required) {
  return available>0&&required>0?Math.min(1,available/required):1;
}
function markShortMushafLines() {
  // Measure at the requested type size, not at a previously reduced size.
  // Scale an entire printed page uniformly; never wrap/reorder its lines.
  const pages=[...mushafPagesEl.querySelectorAll('.mushaf-text')].filter(page=>page.getBoundingClientRect().width>0);
  for(const page of pages)page.style.removeProperty('font-size');
  for(const page of pages){
    const base=parseFloat(getComputedStyle(page).fontSize);
    let factor=1;
    for(const line of page.querySelectorAll('.mushaf-line')){
      line.classList.toggle('is-short',line.children.length<2);
      if(line.querySelector(':scope > .bismillah'))continue;
      const children=[...line.children];
      if(!children.length)continue;
      const gap=parseFloat(getComputedStyle(line).columnGap)||0;
      const width=children.reduce((sum,child)=>{
        const style=getComputedStyle(child);
        return sum+child.getBoundingClientRect().width+(parseFloat(style.marginLeft)||0)+(parseFloat(style.marginRight)||0);
      },0)+gap*Math.max(0,children.length-1);
      // Sparse lines (especially chapter starts/ends) should not be stretched
      // into widely separated words. Genuine full lines retain their layout.
      if(width<line.clientWidth*.68)line.classList.add('is-short');
      factor=Math.min(factor,readerFitScale(Math.max(1,line.clientWidth-6),width));
    }
    if(factor<1&&base>0)page.style.fontSize=(Math.floor(base*factor*10)/10)+'px';
  }
}
function syncReaderChromeInsets(){
  const header=document.getElementById('readerHeader');
  const bar=document.getElementById('readerModeBar');
  const player=document.querySelector('.controls');
  const sticky=bar&&getComputedStyle(bar).position==='sticky';
  const top=(header?.getBoundingClientRect().height||56)+(sticky?bar.getBoundingClientRect().height:0);
  const bottom=player?.getBoundingClientRect().height||0;
  document.documentElement.style.setProperty('--reader-top-inset',Math.ceil(top)+'px');
  document.documentElement.style.setProperty('--reader-bottom-inset',Math.ceil(bottom)+'px');
}

let mushafJustifyTimer = null;
window.addEventListener('resize', () => {
  clearTimeout(mushafJustifyTimer);
  mushafJustifyTimer = setTimeout(()=>{syncReaderChromeInsets();markShortMushafLines();},120);
});

const scrubberEl = document.getElementById('scrubber');

function toArabicDigits(n) {
  const map = ['٠', '١', '٢', '٣', '٤', '٥', '٦', '٧', '٨', '٩'];
  return String(n).split('').map(d => map[+d] ?? d).join('');
}

function makeBreak(label, isPage, isMinor) {
  const div = document.createElement('div');
  div.className = 'qusx-break' + (isPage ? ' page' : '') + (isMinor ? ' minor' : '');
  const ln1 = document.createElement('div');
  ln1.className = 'ln';
  const lbl = document.createElement('div');
  lbl.className = 'lbl';
  lbl.textContent = label;
  const ln2 = document.createElement('div');
  ln2.className = 'ln';
  div.appendChild(ln1);
  div.appendChild(lbl);
  div.appendChild(ln2);
  return div;
}

function makeRukuMark(n) {
  const div = document.createElement('div');
  div.className = 'qusx-ruku';
  div.textContent = '⁘ ruku ' + n;
  return div;
}

function renderAll() {
  versesEl.innerHTML = '';
  versesEl.style.display = 'none';
  scrubberEl.innerHTML = '';
  flatLetters = [];
  // Letter, Word, and Mushaf all share the continuous page shell.
  mushafPagesEl.style.display = 'flex';
  renderMushafPages();
  VERSES.forEach((v, idx) => {
    const b = document.createElement('button');
    b.className = 'scrub-btn';
    b.dataset.idx = idx;
    b.textContent = (browseMode === 'juz') ? (v.surah + ':' + v.ayah) : String(v.ayah);
    b.title = v.surah + ':' + v.ayah;
    b.addEventListener('click', () => jumpToVerse(idx));
    scrubberEl.appendChild(b);
  });
}

function refreshScrubber(idx) {
  document.querySelectorAll('.scrub-btn').forEach((b, i) => b.classList.toggle('active', i === idx));
  const active = document.querySelector('.scrub-btn.active');
  if (active) active.scrollIntoView({ behavior: 'smooth', inline: 'center', block: 'nearest' });
}
const infoMeta = document.getElementById('infoMeta');
function refreshInfoBar(idx,visualOnly=false) {
  const v = VERSES[idx];
  if (!v) return;
  if(!visualOnly)currentSurah = v.surah;
  const s = SURAH_INDEX.find(x => x.num === v.surah);
  const place = s && s.revelationPlace ? (s.revelationPlace === 'makkah' ? 'Makkan' : 'Madinan') : null;
  let text = (browseMode === 'juz' ? ('Juz ' + (currentJuz || v.localJuz || '') + ' · ') : '')
    + (s ? s.name : v.surah) + ' ' + v.ayah;
  if (place) text += ' · ' + place;
  if(v.letterTimingApproximate&&mode==='letter')text+=' · Word timing only';
  infoMeta.textContent = text;
  syncHadhrRecordingIdentity(v);
  readerSync(idx);
  readerUpdatePlayButtons();
}

// The HF datasets-server /rows endpoint caps `length` at 100 — many surahs
// (Al-Baqarah has 286 ayahs) exceed that, so fetch in <=100-row pages and
// concatenate. Pages are independent (known offsets upfront), so fetch them
// concurrently rather than sequentially.
const ROWS_PAGE_SIZE = 100;
async function fetchAllRows(surah,length){
  const config=RECITER_CONFIG,result=[];
  for(let offset=0;offset<=length+100;offset+=100){
    const query=new URLSearchParams({dataset:'hetchyy/quranic-universal-ayahs',config,split:'train',where:'"surah"='+surah,offset:String(offset),length:'100'});
    const res=await fetch('https://datasets-server.huggingface.co/filter?'+query);
    if(!res.ok)throw Error('Recitation lookup failed ('+res.status+'). Try another reciter.');
    const data=await res.json();
    if(!Array.isArray(data.rows))throw Error('Invalid recitation response');
    result.push(...data.rows);
    if(data.rows.length<100||result.length>=Number(data.num_rows_total))break;
  }
  return result.filter(x=>Number(x.row?.surah)===surah);
}
function readerClipUrl(row){
  const entry=Array.isArray(row.audio)?row.audio[0]:row.audio;
  const src=typeof entry==='string'?entry:entry?.src;
  return typeof src==='string'&&src.startsWith('https://')?src:null;
}
function readerWordMapping(canonical,recited,allowBasmalah){
  const base=canonical.map(normalizeArabicLocal);
  const raw=String(recited||'').trim().split(/\s+/);
  // Standalone punctuation is not a recited word. Preserve its original index
  // rather than shifting subsequent timestamp identifiers.
  const tokens=raw.map(normalizeArabicLocal);
  if(!base.length||base.some(x=>!x)||!tokens.length)return null;
  const basmalah=['بسم','الله','الرحمن','الرحيم'];
  const skip=allowBasmalah&&tokens.length>base.length&&basmalah.every((x,i)=>tokens[i]===x)?4:0;
  const map=new Map();let next=0,prev=-1;
  for(let i=skip;i<tokens.length;i++){
    const token=tokens[i];if(!token)continue;
    let hit=-1;
    if(next<base.length&&token===base[next]){hit=next;next++;}
    else if(prev+1<next&&token===base[prev+1])hit=prev+1;
    else{
      const matches=[];
      for(let j=0;j<next;j++)if(base[j]===token)matches.push(j);
      if(matches.length!==1)return null;
      hit=matches[0];
    }
    prev=hit;map.set(i+1,hit+1);
  }
  return next===base.length?{map,skip,raw}:null;
}
function readerValidSpan(offset,duration){
  const numeric=x=> (typeof x==='number'||(typeof x==='string'&&x.trim()!==''))&&Number.isFinite(Number(x));
  return numeric(offset)&&numeric(duration)&&Number(offset)>=0&&Number(duration)>0&&Number.isFinite(Number(offset)+Number(duration));
}
function readerContainsTime(v,ms){
  return !!v&&Number.isFinite(ms)&&readerValidSpan(v.source_offset_ms,v.duration_ms)&&ms>=Number(v.source_offset_ms)&&ms<Number(v.source_offset_ms)+Number(v.duration_ms);
}
function readerAlignTiming(row,canonical,allowBasmalah){
  const mapping=readerWordMapping(canonical,row.text_uthmani||row.text,allowBasmalah);
  const duration=Number(row.duration_ms),offset=Number(row.source_offset_ms);
  const empty={words:[],letters:{word_idx:[],start_ms:[],end_ms:[]},basmalahWords:null,source_offset_ms:offset,duration_ms:duration,alignmentVerified:false};
  if(!readerValidSpan(row.source_offset_ms,row.duration_ms)||!mapping)return empty;
  if(!Array.isArray(row.word_timestamps))return empty;
  const words=[],basmalahWords=[],seenIds=new Set();
  for(const item of row.word_timestamps){
    if(!Array.isArray(item)||item.length<3||item.slice(0,3).some(x=>x==null||x===''||typeof x==='boolean'))return empty;
    const [id,s,e]=item.map(Number);
    if(!Number.isInteger(id)||id<1||!Number.isFinite(s)||!Number.isFinite(e)||s<0||e<s||s>duration+100||e>duration+100)return empty;
    if(seenIds.has(id))return empty;
    seenIds.add(id);
    if(id<=mapping.skip){basmalahWords.push([id,s,e,mapping.raw[id-1]||'']);continue;}
    const w=mapping.map.get(id);if(!w)return empty;
    words.push([w,s,e]);
  }
  if(!words.length||new Set(words.filter(w=>w[2]>w[1]).map(w=>w[0])).size!==canonical.length)return empty;
  const input=row.letter_timestamps||{},letters={word_idx:[],start_ms:[],end_ms:[]};
  for(let i=0;i<(input.word_idx||[]).length;i++){
    const w=mapping.map.get(Number(input.word_idx[i])),s=Number(input.start_ms?.[i]),e=Number(input.end_ms?.[i]);
    if(!w||!Number.isFinite(s)||!Number.isFinite(e)||s<0||e<s||e>duration+100)continue;
    letters.word_idx.push(w);letters.start_ms.push(s);letters.end_ms.push(e);
  }
  return {...empty,words:repairWordTimestamps(words),letters,basmalahWords:basmalahWords.length?basmalahWords:null,alignmentVerified:true};
}
function readerOnlineVerse(row,meta,surah,ayah,hasBasmalah){
  const canonical=meta.words||[],clip=row&&readerClipUrl(row),duration=Number(row?.duration_ms);
  const available=!!clip&&readerValidSpan(0,row?.duration_ms);
  const timing=available?readerAlignTiming({...row,source_offset_ms:0},canonical,hasBasmalah):{words:[],letters:{word_idx:[],start_ms:[],end_ms:[]},basmalahWords:null,alignmentVerified:false};
  return {surah,ayah,text:meta.text||canonical.join(' '),qusxWords:canonical,audio:available?clip:null,source_offset_ms:0,duration_ms:available?duration:0,...timing,clipRelative:true,
    juz:meta.juz,hizb:meta.hizb,rub:meta.rub,manzil:meta.manzil,page:meta.page,ruku:meta.ruku,sajda:meta.sajda,fragments:meta.fragments||{},wordLines:meta.wordLines||[],wordPages:meta.wordPages||[]};
}

let surahAdvanceBusy = false;

function normalizeArabicLocal(s) {
  if (!s) return '';
  return s
    .normalize('NFD')
    // Hamza written above a seat or tatweel (\u0671\u0644\u0652\u0640\u064E\u0654\u0627\u062E\u0650\u0631\u064E\u0629\u0650) is the same recited hamza as a standalone \u0621
    // (\u0671\u0644\u0652\u0621\u064E\u0627\u062E\u0650\u0631\u064E\u0629\u0650): keep it as \u0621 instead of stripping it with the vowel marks.
    .replace(/\u0654/g, '\u0621')
    .replace(/[\u064B-\u065F\u0670\u06D6-\u06ED\u0610-\u061A]/g, '')
    .replace(/ـ/g, '') // tatweel is typography, not a recited letter
    .replace(/[ٱأإآ]/g, 'ا')
    .replace(/ة/g, 'ه')
    .replace(/ى/g, 'ي')
    .replace(/[^\u0621-\u064A]/g, '');
}

// Canonical Uthmani alignments store basmalah as the first words of each
// surah's ayah 1. QUSX keeps basmalah out of the ayah word stream
// (bismillahPre) — so without remapping, الم is timing word 5 while the
// on-screen QUSX word is position 1, and Alif-Laam-Meem never highlights.
function remapLocalTimingToQusx(r, qusxWords, bismillahPre) {
  const alignWords = String(r.text || '').trim().split(/\s+/).filter(Boolean);
  let skip = 0;
  if (bismillahPre && qusxWords.length && alignWords.length > qusxWords.length) {
    if (normalizeArabicLocal(alignWords[0]) === 'بسم') {
      skip = Math.min(4, alignWords.length - qusxWords.length);
    }
  }
  if (!skip) {
    return {
      words: r.word_timestamps,
      letters: r.letter_timestamps,
      source_offset_ms: r.source_offset_ms,
      duration_ms: r.duration_ms,
      basmalahWords: null,
    };
  }
  const body = (r.word_timestamps || []).filter(([wIdx]) => wIdx > skip);
  if (!body.length) {
    return {
      words: r.word_timestamps,
      letters: r.letter_timestamps,
      source_offset_ms: r.source_offset_ms,
      duration_ms: r.duration_ms,
      basmalahWords: null,
    };
  }
  const basmalahRows = (r.word_timestamps || [])
    .filter(([wIdx]) => wIdx <= skip)
    .map(([wIdx, s, e]) => [wIdx, s, e, alignWords[wIdx - 1] || '']);
  // Keep ayah span covering basmalah + body so verseAtMs still tracks the
  // full recited block; body word indexes match QUSX (الم = 1).
  const words = body.map(([wIdx, s, e]) => [wIdx - skip, s, e]);
  const letters = r.letter_timestamps || { word_idx: [], start_ms: [], end_ms: [] };
  const lw = [], ls = [], le = [];
  for (let i = 0; i < (letters.word_idx || []).length; i++) {
    const w = letters.word_idx[i];
    if (w <= skip) continue;
    lw.push(w - skip);
    ls.push(letters.start_ms[i]);
    le.push(letters.end_ms[i]);
  }
  return {
    words,
    letters: { word_idx: lw, start_ms: ls, end_ms: le },
    source_offset_ms: r.source_offset_ms,
    duration_ms: r.duration_ms,
    basmalahWords: basmalahRows,
  };
}

function morphFor(v, wIdx) {
  if (!v) return null;
  return MORPHOLOGY[v.surah + ':' + v.ayah + ':' + wIdx]
    || MORPHOLOGY[v.ayah + ':' + wIdx]
    || null;
}

function parseQusxXml(xmlText) {
  const doc = new DOMParser().parseFromString(xmlText, 'application/xml');
  if (doc.querySelector('parsererror')) throw new Error('QUSX XML parse error');
  const newMorph = {};
  const ayahMeta = {};
  let curAyah = null;
  let curJuz = null, curHizb = null, curRub = null, curManzil = null, curPage = null, curRuku = null, curLine = null;
  let curJuzFrag = null, curHizbFrag = null, curRubFrag = null, curManzilFrag = null, curRukuFrag = null;
  let wordBuf = [];
  for (const el of doc.documentElement.children) {
    const tag = el.tagName;
    const num = el.getAttribute('number');
    if (tag === 'juz' && num) { curJuz = +num; curJuzFrag = el.getAttribute('fragment'); }
    else if (tag === 'hizb' && num) { curHizb = +num; curHizbFrag = el.getAttribute('fragment'); }
    else if (tag === 'rub' && num) { curRub = +num; curRubFrag = el.getAttribute('fragment'); }
    else if (tag === 'manzil' && num) { curManzil = +num; curManzilFrag = el.getAttribute('fragment'); }
    else if (tag === 'ruku' && num) { curRuku = +num; curRukuFrag = el.getAttribute('fragment'); }
    else if (tag === 'page' && num) curPage = +num;
    else if (tag === 'line' && num) curLine = +num;
    else if (tag === 'sajda') {
      if (curAyah) (ayahMeta[curAyah] || (ayahMeta[curAyah] = {})).sajda = el.getAttribute('type') || 'required';
    } else if (tag === 'ayah' && num) {
      curAyah = +num;
      wordBuf = [];
      ayahMeta[curAyah] = Object.assign({
        juz: curJuz, hizb: curHizb, rub: curRub, manzil: curManzil, page: curPage, ruku: curRuku,
        fragments: { juz: curJuzFrag, hizb: curHizbFrag, rub: curRubFrag, manzil: curManzilFrag, ruku: curRukuFrag },
        words: [], wordIds: [], wordLines: [], wordPages: [],
      }, ayahMeta[curAyah] || {});
    } else if (tag === 'word' && curAyah) {
      if (el.getAttribute('type') !== 'number') {
        wordBuf.push(el.textContent);
        ayahMeta[curAyah].words.push(el.textContent);
        ayahMeta[curAyah].wordIds.push(el.getAttribute('id'));
        ayahMeta[curAyah].wordLines.push(curLine);
        ayahMeta[curAyah].wordPages.push(curPage);
        const pos = +el.getAttribute('position');
        newMorph[curAyah + ':' + pos] = {
          id: el.getAttribute('id'),
          root: el.getAttribute('root'),
          stem: el.getAttribute('stem'),
          lemma: el.getAttribute('lemma'),
          text: el.textContent,
        };
      }
      ayahMeta[curAyah].text = wordBuf.join(' ');
    }
  }
  return { ayahMeta, newMorph };
}

function repairWordTimestamps(words) {
  // Preserve source boundaries; a zero-length timestamp is not a measured word interval.
  return [...(words||[])].sort((a,b)=>a[1]-b[1]||a[0]-b[0]);
}

function buildLocalVerse(r, metaA, surahNumForBismillah) {
  if(!Array.isArray(metaA.words)||!metaA.words.length)throw Error('Missing canonical text for '+r.surah+':'+r.ayah);
  const qusxWords = metaA.words;
  const sMeta = SURAH_INDEX.find(s => s.num === (surahNumForBismillah || r.surah));
  const bismillahPre = !!(sMeta && sMeta.bismillahPre);
  const allowBasmalah=bismillahPre&&r.ayah===1&&r.surah!==1;
  const textMatches=!!readerWordMapping(qusxWords,r.text_uthmani||r.text,allowBasmalah);
  const remapped=readerAlignTiming(r,qusxWords,allowBasmalah);
  return {
    surah: r.surah,
    ayah: r.ayah,
    text: metaA.text || qusxWords.join(' '),
    qusxWords,
    audio: textMatches&&readerValidSpan(r.source_offset_ms,r.duration_ms)?r.audio:null,
    duration_ms: remapped.duration_ms,
    source_offset_ms: remapped.source_offset_ms,
    words: repairWordTimestamps(remapped.words),
    letters: remapped.letters,
    basmalahWords: remapped.basmalahWords,
    alignmentVerified:remapped.alignmentVerified,
    juz: metaA.juz, hizb: metaA.hizb, rub: metaA.rub, manzil: metaA.manzil, page: metaA.page, ruku: metaA.ruku, sajda: metaA.sajda,
    fragments: metaA.fragments || {},
    wordLines: metaA.wordLines || [], wordPages: metaA.wordPages || [],
    localJuz: r.juz,
    letterTimingApproximate:true,
  };
}

function readerLocalSurahVerses(pack,ayahMeta,num,count){
  const byAyah=new Map(),duplicates=new Set();
  for(const row of (Array.isArray(pack?.ayahs)?pack.ayahs:[])){
    const ayah=Number(row?.ayah);
    if(Number(row?.surah)!==num||!Number.isInteger(ayah)||ayah<1||ayah>count)continue;
    if(byAyah.has(ayah))duplicates.add(ayah);
    else byAyah.set(ayah,row);
  }
  return Array.from({length:count},(_,i)=>{
    const ayah=i+1;
    const row=duplicates.has(ayah)?null:byAyah.get(ayah);
    return buildLocalVerse(row?{...row,surah:num,ayah}:{surah:num,ayah,text:'',audio:null,source_offset_ms:0,duration_ms:0,word_timestamps:[]},ayahMeta[ayah]||{},num);
  });
}
function collectLocalJuzAyahs(manifest, juz) {
  const want = +juz;
  const out = [];
  for (const sn of (manifest.surahNumbers || [])) {
    const pack = manifest.surahs[String(sn)];
    if (!pack) continue;
    for (const a of pack.ayahs) {
      if (+a.juz === want) out.push(a);
    }
  }
  // Keep mushaf order: surah then ayah (surahNumbers is already sorted).
  out.sort((a, b) => (a.surah - b.surah) || (a.ayah - b.ayah));
  return out;
}

async function loadJuz(juzNum, opts) {
  opts = opts || {};
  if (!isLocalReciter()) throw new Error('Juz mode requires local Al-Hadr reciter');
  const wasPlaying=!audio.paused||!!pendingAudioSeek?.autoplay;
  const request=++readerLoadToken;readerLoading=true;cancelPendingAudioSeek();cancelTapWordStop();audio.pause();
  const dir=localPackDirFor(RECITER_CONFIG);
  let manifest;
  try{manifest=await ensureLocalManifest();}catch(e){if(request===readerLoadToken){readerLoading=false;currentAudioKey=null;clearHighlights();loadStatusEl.textContent='Could not load Al-Hadr timing: '+e.message;loadStatusEl.classList.add('error');}return;}
  if(request!==readerLoadToken)return;
  browseMode = 'juz';
  browseModeSelect.value = 'juz';
  surahSelect.style.display = 'none';
  juzSelect.style.display = '';
  currentJuz = juzNum;
  refreshJuzSelect();
  juzSelect.value = String(juzNum);

  const continuePlayback = !!opts.continuePlayback;
  const prevAudioKey = currentAudioKey;
  const prevTime = audio.currentTime;
  const keepPlaying = opts.keepPlaying != null ? !!opts.keepPlaying : (wasPlaying || continuePlayback);

  loadStatusEl.textContent = 'Loading Juz ' + juzNum + '…';
  loadStatusEl.classList.remove('error');
  audio.pause();
  if (!continuePlayback) currentAudioKey = null;
  hideInspector();

  try {
    const baseTiming = loadLocalTiming(manifest,dir,'juz',juzNum);
    const tailJuz = opts.pageTailJuz;
    const timing = tailJuz ? Promise.all([baseTiming,loadLocalTiming(manifest,dir,'juz',tailJuz)]).then(([base,tail])=>base.concat(tail)) : baseTiming;
    const chapters = manifest.juzRefs
      ? Promise.resolve([juzNum,...(tailJuz?[tailJuz]:[])].flatMap(j=>manifest.juzRefs[j]?.map(ref=>ref[0]) || []))
      : timing.then(rows=>rows.map(a=>a.surah));
    const xml = chapters.then(ids=>Promise.all([...new Set(ids)].map(async sn => {
      const xmlUrl = 'https://raw.githubusercontent.com/dfordev1/usxv2/main/output/' + currentLayout + '/'
        + String(sn).padStart(3, '0') + '.qusx.xml';
      const res = await fetch(xmlUrl);
      if (!res.ok) throw new Error('QUSX fetch failed for surah ' + sn + ' (' + res.status + ')');
      return [sn, parseQusxXml(await res.text())];
    })));
    const [ayahs, xmlResults] = await Promise.all([timing, xml]);
    if (!ayahs.length) throw new Error('No local ayahs for Juz ' + juzNum);
    const surahNums = xmlResults.map(([sn])=>sn);
    if(request!==readerLoadToken)return;
    const bySurah = Object.fromEntries(xmlResults);
    MORPHOLOGY = {};
    for (const sn of surahNums) {
      for (const [k, v] of Object.entries(bySurah[sn].newMorph)) {
        MORPHOLOGY[sn + ':' + k] = v; // sn:ayah:pos
      }
    }

    VERSES = ayahs.map(r => {
      const parsed = bySurah[r.surah];
      const metaA = (parsed && parsed.ayahMeta[r.ayah]) || {};
      return buildLocalVerse(r, metaA, r.surah);
    });
    if(tailJuz){
      const baseCount=(await baseTiming).length;
      if(request!==readerLoadToken)return;
      VERSES=VERSES.filter((v,i)=>i<baseCount||v.page===opts.openPage||v.wordPages?.includes(opts.openPage));
    }
    if(!VERSES.length)throw Error('No aligned verses available');
    currentSurah = VERSES[0].surah;
    currentVerseIdx=0;
    renderAll();
    lastScrollKey = '';
    const resumeAt = opts.resumeAt != null ? opts.resumeAt : prevTime;
    const targetIdx=opts.resumeSurah!=null&&opts.resumeAyah!=null?findVerseIdx(opts.resumeSurah,opts.resumeAyah):-1;
    let idx=targetIdx>=0?targetIdx:(Number.isInteger(opts.resumeVerseIdx)&&VERSES[opts.resumeVerseIdx]?opts.resumeVerseIdx:0);
    if(targetIdx<0 && opts.resumeVerseIdx==null && continuePlayback && prevAudioKey && VERSES.some(v=>v.audio===prevAudioKey)){
      const located=readerVerseAtTime(VERSES,prevAudioKey,prevTime*1000,idx);
      if(located>=0)idx=located;
    }
    const target=VERSES[idx];
    const requestedTime=Number(opts.resumeAt);
    const sameRecording=!opts.resumeAudio||readerAudioName(target.audio)===opts.resumeAudio;
    const candidate=targetIdx>=0&&opts.resumeAt!=null&&sameRecording?requestedTime:(continuePlayback&&prevAudioKey===target.audio?resumeAt:NaN);
    const start=Number(target.source_offset_ms),end=start+Number(target.duration_ms);
    const ms=Number.isFinite(candidate)&&candidate*1000>=start-40&&candidate*1000<end?Math.max(start,candidate*1000):start;
    seekToWordMs(ms,idx,keepPlaying);
    finalizeLoadPosition({openPage:opts.openPage});


    if(!pendingAudioSeek&&!loadStatusEl.classList.contains('error'))loadStatusEl.textContent = 'Juz ' + juzNum + ' · ' + VERSES.length + ' ayahs';
  } catch (err) {
    if(request===readerLoadToken){audio.pause();loadStatusEl.textContent = 'Could not load Juz ' + juzNum + ': ' + err.message;loadStatusEl.classList.add('error');}
  }finally{if(request===readerLoadToken){readerLoading=false;if(!pendingAudioSeek&&!audio.seeking)updateHighlight();if(!loadStatusEl.classList.contains('error'))saveResumeState();}}
}

function nextLocalSurah(from) {
  if (!LOCAL_MANIFEST) return null;
  const nums = LOCAL_MANIFEST.surahNumbers || [];
  for (const n of nums) {
    if (n > from) return n;
  }
  return null;
}
function prevLocalSurah(from) {
  if (!LOCAL_MANIFEST) return null;
  const nums = LOCAL_MANIFEST.surahNumbers || [];
  let prev = null;
  for (const n of nums) {
    if (n >= from) break;
    prev = n;
  }
  return prev;
}

function nextLocalJuz(from) {
  if (!LOCAL_MANIFEST?.tracks) return null;
  const juzes = [...new Set(LOCAL_MANIFEST.tracks.map(t => t.juz))].sort((a, b) => a - b);
  for (const j of juzes) if (j > from) return j;
  return null;
}
function prevLocalJuz(from) {
  if (!LOCAL_MANIFEST?.tracks) return null;
  const juzes = [...new Set(LOCAL_MANIFEST.tracks.map(t => t.juz))].sort((a, b) => a - b);
  let prev = null;
  for (const j of juzes) {
    if (j >= from) break;
    prev = j;
  }
  return prev;
}

function findVerseIdx(surah, ayah) {
  return VERSES.findIndex(v => v.surah === +surah && v.ayah === +ayah);
}

function finalizeLoadPosition(opts){
  if(opts.openPage==='last') {
    showMushafPage(Math.max(0,mushafPageCount-1));seekToFirstVerseOnVisiblePage(false);
  }else if(opts.openPage==='first'){
    showMushafPage(0);seekToFirstVerseOnVisiblePage(false);
  }else if(Number.isInteger(opts.openPage)){
    const pages=[...mushafPagesEl.querySelectorAll('.mushaf-page')];
    const index=pages.findIndex(page=>+page.dataset.pageNum===opts.openPage);
    if(index<0)throw new Error('Madina page '+opts.openPage+' is unavailable');
    showMushafPage(index);
  }
  refreshPageNavButtons();saveResumeState();
}

// ---- Reading progress -------------------------------------------------------------
// One versioned store holding the latest position per reciter *and* pack (Al-Hadr and a
// ?pack= preview share a reciter id but are different recordings), plus a short history.
// Pure helpers first so tests/timing-regression.cjs can exercise them without a DOM.
const PROGRESS_KEY = 'qusx-progress-v2', LEGACY_RESUME_KEY = 'quran-last-read', PROGRESS_HISTORY = 20;
function readerProgressKey(reciter, pack) {
  return String(reciter || '') + (pack && pack !== 'local_alhadr' && pack !== reciter ? '@' + pack : '');
}
function readerProgressValid(e) {
  return !!e && Number.isInteger(+e.surah) && +e.surah >= 1 && +e.surah <= 114
    && Number.isInteger(+e.ayah) && +e.ayah >= 1 && +e.ayah <= 286 && typeof e.key === 'string';
}
function readerProgressNormalize(raw, legacy) {
  const store = { v: 2, byKey: {}, history: [] };
  if (raw && raw.v === 2 && raw.byKey && typeof raw.byKey === 'object') {
    for (const [k, e] of Object.entries(raw.byKey)) if (readerProgressValid(e) && e.key === k) store.byKey[k] = e;
    if (Array.isArray(raw.history)) store.history = raw.history.filter(readerProgressValid).slice(0, PROGRESS_HISTORY);
  } else if (legacy && legacy.surah) { // one-time migration of the old single slot
    const e = { ...legacy, key: readerProgressKey(legacy.reciter, ''), ayah: +legacy.ayah || 1, surah: +legacy.surah };
    delete e.time; // the old slot never recorded which recording its seconds belonged to
    if (readerProgressValid(e)) { store.byKey[e.key] = e; store.history = [e]; }
  }
  return store;
}
function readerProgressRecord(store, entry) {
  if (!readerProgressValid(entry)) return store;
  const same = h => h.key === entry.key && h.surah === entry.surah && h.ayah === entry.ayah;
  return { v: 2, byKey: { ...store.byKey, [entry.key]: entry },
           history: [entry, ...store.history.filter(h => !same(h))].slice(0, PROGRESS_HISTORY) };
}
function readerProgressPick(store, key) {
  return readerProgressValid(store.byKey[key]) ? store.byKey[key] : null;
}
function readerProgressLatest(store, pack) { // newest entry belonging to this pack context
  const own = e => (pack && pack !== 'local_alhadr') ? e.key.endsWith('@' + pack) : !e.key.includes('@');
  return Object.values(store.byKey).filter(own).sort((a, b) => (b.ts || 0) - (a.ts || 0))[0] || null;
}
function readerAudioName(url) { return String(url || '').split(/[?#]/)[0].split('/').pop(); }
function readerResumeSeconds(entry, verse) {
  // Seconds are only meaningful in the same recording and inside the saved ayah.
  if (!entry || !verse || !Number.isFinite(+entry.time) || !entry.audio) return null;
  if (readerAudioName(verse.audio) !== entry.audio) return null;
  const ms = +entry.time * 1000, start = +verse.source_offset_ms, end = start + +verse.duration_ms;
  return ms >= start - 40 && ms < end ? Math.max(start, ms) / 1000 : null;
}

let resumeSaveTimer = null, progressStore = null;
function readerProgressLoad() {
  if (progressStore) return progressStore;
  let raw = null, legacy = null;
  try { raw = JSON.parse(localStorage.getItem(PROGRESS_KEY) || 'null'); } catch (_) {}
  try { legacy = JSON.parse(localStorage.getItem(LEGACY_RESUME_KEY) || 'null'); } catch (_) {}
  return (progressStore = readerProgressNormalize(raw, legacy));
}
function readerProgressWrite() {
  try { localStorage.setItem(PROGRESS_KEY, JSON.stringify(progressStore)); return true; }
  catch (_) { // quota or private mode: drop history and retry with just the latest positions
    try { localStorage.setItem(PROGRESS_KEY, JSON.stringify({ ...progressStore, history: [] })); return true; } catch (__) { return false; }
  }
}
function readResumeState() {
  const store = readerProgressLoad();
  // A preview folder (?pack=local_alhadr_m4a) keeps its own history; otherwise resume the last reciter used.
  const preview = LOCAL_PACK_OVERRIDE && !RECITERS.some(r => r[0] === LOCAL_PACK_OVERRIDE) ? LOCAL_PACK_OVERRIDE : '';
  const latest = readerProgressLatest(store, preview);
  // An address that names a reciter (?pack=local_para) wins over the last one used.
  if (!preview && LOCAL_PACK_OVERRIDE) return readerProgressPick(store, readerProgressKey(LOCAL_PACK_OVERRIDE, LOCAL_PACK_OVERRIDE)) || (latest && { ...latest, reciter: LOCAL_PACK_OVERRIDE, time: null, audio: null });
  return latest;
}
function saveResumeState(verseIdx = currentVerseIdx) {
  if (readerLoading) return;
  const v = VERSES[verseIdx];
  if (!v) return;
  const playingHere = verseIdx === currentVerseIdx;
  const time = playingHere && pendingAudioSeek?.verse === v ? pendingAudioSeek.ms / 1000
    : (playingHere && currentAudioKey === v.audio ? audio.currentTime : v.source_offset_ms / 1000);
  const entry = {
    key: readerProgressKey(RECITER_CONFIG, isLocalReciter() ? LOCAL_PACK_DIR : ''),
    reciter: RECITER_CONFIG, browseMode, surah: v.surah, ayah: v.ayah, juz: currentJuz,
    time: Number.isFinite(time) ? +time.toFixed(3) : null, audio: v.audio ? readerAudioName(v.audio) : null,
    layout: currentLayout, view: document.body.dataset.view || null, ts: Date.now(),
  };
  progressStore = readerProgressRecord(readerProgressLoad(), entry);
  readerProgressWrite();
}
function scheduleSaveResume(verseIdx) {
  clearTimeout(resumeSaveTimer);
  resumeSaveTimer = setTimeout(() => saveResumeState(verseIdx), 800);
}

function applyPlaybackSpeed(rate) {
  const r = +rate || 1;
  audio.playbackRate = r;
  try { localStorage.setItem('quran-playback-speed', String(r)); } catch (_) {}
  if (speedSelect && String(speedSelect.value) !== String(r)) speedSelect.value = String(r);
}

const speedSelect = document.getElementById('speedSelect');
(function initSpeed() {
  const saved = localStorage.getItem('quran-playback-speed') || '1';
  if (speedSelect) {
    if (![...speedSelect.options].some(o => o.value === saved)) speedSelect.value = '1';
    else speedSelect.value = saved;
    speedSelect.addEventListener('change', () => applyPlaybackSpeed(speedSelect.value));
  }
  applyPlaybackSpeed(speedSelect ? speedSelect.value : saved);
})();

// Fetch a surah's audio timing (QUA, per-reciter) + text/morphology (QUSX,
// canonical) live and merge them client-side by (ayah, word position) — the
// two datasets share that indexing convention, so no server-side join needed.
// Local Al-Hadr mode swaps QUA for offline juz opus + canonical word alignments.
// opts.continuePlayback: keep audio rolling across surah boundaries (Fatiha→Baqarah).
async function loadSurah(num, opts) {
  opts = opts || {};
  const wasPlaying=!audio.paused||!!pendingAudioSeek?.autoplay;
  const request=++readerLoadToken;readerLoading=true;cancelPendingAudioSeek();cancelTapWordStop();
  browseMode = 'surah';
  browseModeSelect.value = 'surah';
  surahSelect.style.display = '';
  juzSelect.style.display = 'none';
  currentJuz = null;
  const continuePlayback = !!opts.continuePlayback;
  const prevAudioKey = currentAudioKey;
  const prevTime = audio.currentTime;
  const keepPlaying = opts.keepPlaying != null ? !!opts.keepPlaying : (wasPlaying || continuePlayback);

  currentSurah = num;
  surahSelect.value = String(num);
  const meta = SURAH_INDEX.find(s => s.num === num);
  loadStatusEl.textContent = 'Loading ' + meta.name + '…';
  loadStatusEl.classList.remove('error');
  audio.pause();
  if (!continuePlayback) currentAudioKey = null;
  hideInspector(); // the previously-inspected word's DOM node is about to be discarded by renderAll()

  try {
    const xmlUrl = 'https://raw.githubusercontent.com/dfordev1/usxv2/main/output/' + currentLayout + '/'
      + String(num).padStart(3, '0') + '.qusx.xml';

    const local = isLocalReciter(), dir = localPackDirFor(RECITER_CONFIG);
    const timingPromise = local
      ? ensureLocalManifest().then(manifest=>loadLocalTiming(manifest,dir,'surah',num))
      : fetchAllRows(num, meta.ayahCount);
    const [timings, xmlRes] = await Promise.all([timingPromise, fetch(xmlUrl)]);
    if(request!==readerLoadToken)return;
    if (local) refreshSurahAvailability();
    const localPack = local ? timings : null;
    if (local && !localPack) throw new Error('No local recitation timing for surah ' + num);
    const rows = local ? null : timings;
    if (!xmlRes.ok) throw new Error('QUSX text fetch failed (' + xmlRes.status + ')');
    const xmlText = await xmlRes.text();
    if(request!==readerLoadToken)return;

    // Actually walk QUSX's milestone structure — this is a USX-style flat
    // word stream sliced by independent sid/eid boundary pins (juz, hizb,
    // rub, manzil, page, sajda, ayah), not just a bag of <word> attributes.
    // We track each axis's *currently open* pin as we walk in document
    // order, snapshot it onto each ayah, and reconstruct the ayah's own
    // canonical text from its word stream (not QUA's copy) — so QUSX is the
    // real text/structure source, and QUA is used only for audio + timing,
    // which is the division of labor this integration should have had from
    // the start.
    const { ayahMeta, newMorph } = parseQusxXml(xmlText);
    // Prefer surah-scoped morph keys; keep ayah:pos fallback for older paths.
    MORPHOLOGY = {};
    for (const [k, v] of Object.entries(newMorph)) {
      MORPHOLOGY[num + ':' + k] = v;
      MORPHOLOGY[k] = v;
    }

    if (localPack) {
      VERSES = readerLocalSurahVerses(localPack,ayahMeta,num,meta.ayahCount);
    } else {
      const byAyah=new Map();
      for(const {row} of rows){
        const ayah=Number(row?.ayah);
        if(Number(row?.surah)===num&&Number.isInteger(ayah)&&ayah>=1&&ayah<=meta.ayahCount&&!byAyah.has(ayah))byAyah.set(ayah,row);
      }
      VERSES=Array.from({length:meta.ayahCount},(_,i)=>{
        const ayah=i+1,canonical=ayahMeta[ayah];
        if(!canonical?.words?.length)throw Error('Missing canonical text for '+num+':'+ayah);
        return readerOnlineVerse(byAyah.get(ayah),canonical,num,ayah,ayah===1&&num!==1&&!!meta.bismillahPre);
      });
    }

    if(!VERSES.length)throw Error('No aligned verses available');
    currentVerseIdx=0;
    renderAll();
    lastScrollKey = '';
    const resumeAt = opts.resumeAt != null ? opts.resumeAt : prevTime;

    const targetIdx=opts.resumeSurah!=null&&opts.resumeAyah!=null?findVerseIdx(opts.resumeSurah,opts.resumeAyah):-1;
    let idx=targetIdx>=0?targetIdx:(Number.isInteger(opts.resumeVerseIdx)&&VERSES[opts.resumeVerseIdx]?opts.resumeVerseIdx:0);
    if(targetIdx<0 && opts.resumeVerseIdx==null && continuePlayback && prevAudioKey && VERSES.some(v=>v.audio===prevAudioKey)){
      const located=readerVerseAtTime(VERSES,prevAudioKey,prevTime*1000,idx);
      if(located>=0)idx=located;
    }
    const target=VERSES[idx];
    const requestedTime=Number(opts.resumeAt);
    const sameRecording=!opts.resumeAudio||readerAudioName(target.audio)===opts.resumeAudio;
    const candidate=targetIdx>=0&&opts.resumeAt!=null&&sameRecording?requestedTime:(continuePlayback&&prevAudioKey===target.audio?resumeAt:NaN);
    const start=Number(target.source_offset_ms),end=start+Number(target.duration_ms);
    const ms=Number.isFinite(candidate)&&candidate*1000>=start-40&&candidate*1000<end?Math.max(start,candidate*1000):start;
    seekToWordMs(ms,idx,keepPlaying);
    finalizeLoadPosition({openPage:opts.openPage});

    if (browsing) exitBrowse();
    if(VERSES[currentVerseIdx]?.audio&&!pendingAudioSeek&&!loadStatusEl.classList.contains('error')){const missing=VERSES.filter(v=>!v.audio).length;loadStatusEl.textContent=meta.nameArabic+' · '+VERSES.length+' ayahs'+(missing?' · '+missing+' without aligned audio':'');}
    refreshTraditionInfo(num, meta.ayahCount);
  } catch (err) {
    if(request===readerLoadToken){audio.pause();loadStatusEl.textContent = 'Could not load ' + meta.name + ': ' + err.message;loadStatusEl.classList.add('error');}
  }finally{if(request===readerLoadToken){readerLoading=false;if(!pendingAudioSeek&&!audio.seeking)updateHighlight();if(!loadStatusEl.classList.contains('error'))saveResumeState();}}
}

async function advanceToNextLocalSurah() {
  if (!isLocalReciter() || surahAdvanceBusy) return false;
  surahAdvanceBusy = true;
  try {
    await ensureLocalManifest();
    if (browseMode === 'juz') {
      const next = nextLocalJuz(currentJuz || 0);
      if (next == null) return false;
      loadStatusEl.textContent = 'Continuing to Juz ' + next + '…';
      await loadJuz(next, { continuePlayback: true, keepPlaying:true });
      return true;
    }
    const next = nextLocalSurah(currentSurah);
    if (next == null) return false;
    loadStatusEl.textContent = 'Continuing to surah ' + next + '…';
    await loadSurah(next, { continuePlayback: true, keepPlaying:true });
    return true;
  } catch (err) {
    loadStatusEl.textContent = 'Could not continue: ' + err.message;
    loadStatusEl.classList.add('error');
    return false;
  } finally {
    surahAdvanceBusy = false;
  }
}



// Numbering-only comparison against the pilot Warsh/Qalun/Ad-Duri/Shu'bah
// traditions — see TRADITION_DIFFS above. Not a full alternate-tradition
// read (no synced text/audio for those traditions), just surfacing the
// classical ʿadd al-āy (ayah-counting) divergence QUSX itself documents.
const TRADITION_LABELS = { qalon_kfqc: 'Qalun', qalon_libya: 'Qalun (Libya)', warsh_kfqc: 'Warsh', douri_kfqc: 'Ad-Duri', shubah_kfqc: "Shu'bah" };
const traditionInfoEl = document.getElementById('traditionInfo');
function refreshTraditionInfo(surahNum, hafsCount) {
  const diff = TRADITION_DIFFS_BY_SURAH[surahNum];
  if (!diff) {
    traditionInfoEl.textContent = 'Ayah count (' + hafsCount + ') is the same across every counted tradition';
    traditionInfoEl.classList.remove('diverges');
    return;
  }
  const parts = ['Hafs ' + diff.counts.hafs_kfqc];
  for (const [key, label] of Object.entries(TRADITION_LABELS)) {
    if (key in diff.counts) parts.push(label + ' ' + diff.counts[key]);
  }
  traditionInfoEl.textContent = 'Ayah count by tradition (numbering only): ' + parts.join(' · ');
  traditionInfoEl.classList.add('diverges');
}

let lastScrollKey = '';

function jumpToVerse(idx, autoplay=true) {
  if(!VERSES[idx])return;
  cancelTapWordStop();
  seekVerseStart(idx,autoplay);
}

// Hidden printed pages stay in the DOM, but cannot drive Follow Along.
function readerPlaybackSurface(){
  return readerPresentation!=='translation'&&pageViewMode==='page'
    ? mushafPagesEl.querySelector('.mushaf-page.is-visible')
    : mushafPagesEl;
}
function followAudioToPrintedPage(idx, word) {
  if (experience!=='follow' || followScrollMode==='off' || audio.paused
      || readerPresentation==='translation' || pageViewMode!=='page' || pageNavBusy) return false;
  const v=VERSES[idx];
  // Don't jump on an alignment gap. An explicitly untimed ayah can follow by ayah.
  if (!v || (word==null && v.alignmentVerified!==false)) return false;
  const dest=pageIndexForVerse(idx,word);
  if (dest===currentPageIdx) { followManualAudioPage=null; return false; }
  if (dest===followManualAudioPage) return false;
  followManualAudioPage=null;
  // Change the paper, not the media position. Resolve the highlight only after that.
  window.scrollTo({top:window.scrollY,behavior:'instant'});
  clearHighlights();
  showMushafPage(dest);
  lastScrollKey='';
  updateMadaniPageRoute();
  return true;
}
function scrollToPlayback(idx, force) {
  const v = VERSES[idx];
  if (!v) return;
  if(readerPresentation==='translation' && audio.paused && !force)return;
  if(readerPresentation==='translation' && force && idx===0 && audio.paused){window.scrollTo({top:0,behavior:'auto'});return;}
  if (!force && followScrollMode === 'off') return;
  const scope = verseDomScope(v);
  const activeW=readerActiveWordForVerse(v);
  const surface=readerPlaybackSurface();
  if(!surface)return;
  // Never scroll to a different word or page when the timed word is hidden.
  let target = null;
  if(activeW!=null)target=surface.querySelector('.word' + scope + '[data-word="' + activeW + '"]');
  else if(force||v.alignmentVerified===false){
    target = surface.querySelector('.word.active-word' + scope)
      || surface.querySelector('.word' + scope)
      || surface.querySelector('.mushaf-glyph' + scope);
  }
  const key = v.surah + ':' + v.ayah + ':' + (activeW != null ? activeW : (force ? 'force' : 'gap'));

  // In gaps (no active word), do not scroll at all unless forced (verse jump).
  if(!force&&activeW==null&&v.alignmentVerified!==false)return;
  if(!target)return;
  if(!force&&lastScrollKey===key)return;
  lastScrollKey=key;

  const scrollMode=force?'keep-up':followScrollMode;

  // keep-up: if the recited word sits too low (near the fixed player) or
  // off-screen, lift the page so it rests in the upper-middle reading band.
  const rect = target.getBoundingClientRect();
  const viewH = window.innerHeight || document.documentElement.clientHeight;
  const controlsEl = document.querySelector('.controls');
  const controlsH = controlsEl ? controlsEl.getBoundingClientRect().height : 110;
  const topInset=parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--reader-top-inset'))||56;
  const topBand = Math.max(viewH * 0.16,topInset+12);
  const bottomBand = viewH - controlsH - 28;
  const inComfort = rect.top >= topBand && rect.bottom <= bottomBand;
  if (!force && inComfort) return;
  if(scrollMode==='nearest'&&rect.top>=topBand&&rect.bottom<=bottomBand)return;

  const desiredTop = Math.max(topBand+8,viewH * 0.28);
  const delta = rect.top - desiredTop;
  if (Math.abs(delta) > 10) {
    window.scrollBy({top:delta,behavior:force||innerWidth<900?'auto':'smooth'});
  }
}

function readerAdvancePlayback(ended){
  if(readerLoading||pendingAudioSeek||audio.seeking||surahAdvanceBusy||browsing||tapFrameId)return;
  const v=VERSES[currentVerseIdx];
  if(!v||v.audio!==currentAudioKey||!readerAudioMatches(v.audio))return;
  if(!ended&&(v.clipRelative||audio.currentTime*1000<Number(v.source_offset_ms)+Number(v.duration_ms)))return;
  // Repeat / loop range / sleep timer decide first what happens at the end of an ayah.
  if(typeof readerEndOfAyahHook==='function'&&readerEndOfAyahHook(currentVerseIdx))return;
  // Skip ayahs that have no verified audio instead of stopping on them. Inside one
  // continuous recording (a juz file) the audio simply plays on through the
  // unhighlighted ayah until the clock reaches the next aligned one.
  let ni=currentVerseIdx+1;
  while(ni<VERSES.length&&!(VERSES[ni].audio&&readerValidSpan(VERSES[ni].source_offset_ms,VERSES[ni].duration_ms)))ni++;
  const next=VERSES[ni];
  if(next){
    if(next.audio===v.audio&&!ended&&!v.clipRelative){
      if(ni>currentVerseIdx+1)currentVerseIdx=ni-1; // hand the clock to the next aligned ayah
      return;
    }
    if(ended||next.audio!==v.audio)jumpToVerse(ni,true);
    return;
  }
  if(isLocalReciter()){
    if(browseMode==='juz'){if(ended)audio.pause();return;}
    const available=nextLocalSurah(currentSurah);
    if(available==null){audio.pause();return;}
    audio.pause();
    advanceToNextLocalSurah();
  }else if(currentSurah<114){
    audio.pause();
    loadSurah(currentSurah+1,{continuePlayback:false,keepPlaying:true});
  }else audio.pause();
}

// Word morphology tooltip (root/stem/lemma), from QUSX (github.com/dfordev1/usxv2)
const morphTipEl = document.getElementById('morphTip');
function showMorphTip(wordSpan, morph) {
  morphTipEl.innerHTML =
    '<div class="mt-arabic">' + morph.text + '</div>' +
    '<div class="mt-row"><span class="mt-label">root</span><span class="mt-arabic">' + morph.root + '</span></div>' +
    '<div class="mt-row"><span class="mt-label">lemma</span><span class="mt-arabic">' + morph.lemma + '</span></div>' +
    (morph.id ? '<div class="mt-row"><span class="mt-label">word id</span><span class="mt-arabic">' + morph.id + '</span></div>' : '');
  const r = wordSpan.getBoundingClientRect();
  morphTipEl.style.left = Math.max(8, r.left + r.width / 2 - 120) + 'px';
  morphTipEl.style.top = (r.top - 96) + 'px';
  morphTipEl.classList.add('show');
}
function hideMorphTip() {
  morphTipEl.classList.remove('show');
}

// Word inspector — click-to-pin panel (persistent, unlike the hover-only
// tooltip above). Only one word is ever "inspected" at a time; clicking a
// new word replaces the panel contents and moves the highlight ring.
const wordInspectorEl = document.getElementById('wordInspector');
const wiBodyEl = document.getElementById('wiBody');
const wiCloseBtn = document.getElementById('wiClose');
let inspectedWordEl = null;

// QUSX-Audio (github.com/dfordev1/qusx-audio) — spoken word-by-word gloss,
// addressed by the same QUSX global word id as morph.id, layout-agnostic
// (same ids across all 10 print editions). Fetched lazily per (lang, surah)
// only when the inspector actually needs it, not prefetched for every surah.
const GLOSS_BASE = {
  en: 'https://quran-wbw-audio.quran-wbw.workers.dev/en/v1/',
  hi: 'https://quran-wbw-audio.quran-wbw.workers.dev/hi/v1/',
};
let glossLang = localStorage.getItem('quran-gloss-lang') || 'en';
const glossIndexCache = {}; // `${lang}:${surah}` -> parsed index json, or null on fetch failure
const glossAudio = new Audio();
async function fetchGlossIndex(lang, surah) {
  const key = lang + ':' + surah;
  if (key in glossIndexCache) return glossIndexCache[key];
  try {
    const res = await fetch(GLOSS_BASE[lang] + 'index/' + String(surah).padStart(3, '0') + '.json');
    if (!res.ok) throw new Error('gloss fetch failed (' + res.status + ')');
    glossIndexCache[key] = await res.json();
  } catch (e) {
    glossIndexCache[key] = null;
  }
  return glossIndexCache[key];
}

let inspectorToken = 0; // guards against a slow fetch from a since-replaced inspection overwriting the panel
function showInspector(wordSpan, morph, v, wIdx) {
  if (inspectedWordEl) inspectedWordEl.classList.remove('inspected');
  inspectedWordEl = wordSpan;
  wordSpan.classList.add('inspected');
  const myToken = ++inspectorToken;
  wiBodyEl.innerHTML =
    '<div class="wi-arabic">' + morph.text + '</div>' +
    '<div class="wi-ref">' + v.surah + ':' + v.ayah + ' &middot; word ' + wIdx + '</div>' +
    '<div class="wi-row"><span class="wi-label">root</span><span class="wi-value">' + (morph.root || '&mdash;') + '</span></div>' +
    '<div class="wi-row"><span class="wi-label">stem</span><span class="wi-value">' + (morph.stem || '&mdash;') + '</span></div>' +
    '<div class="wi-row"><span class="wi-label">lemma</span><span class="wi-value">' + (morph.lemma || '&mdash;') + '</span></div>' +
    (morph.id ? '<div class="wi-row"><span class="wi-label">word id</span><span class="wi-value mono">' + morph.id + '</span></div>' : '') +
    '<div class="wi-gloss">' +
      '<div class="wi-gloss-lang">' +
        '<button class="wi-lang-btn' + (glossLang === 'en' ? ' on' : '') + '" data-lang="en">EN</button>' +
        '<button class="wi-lang-btn' + (glossLang === 'hi' ? ' on' : '') + '" data-lang="hi">HI</button>' +
      '</div>' +
      '<div class="wi-gloss-body">Loading gloss&hellip;</div>' +
    '</div>';
  wordInspectorEl.classList.add('show');
  wiBodyEl.querySelectorAll('.wi-lang-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      glossLang = btn.dataset.lang;
      localStorage.setItem('quran-gloss-lang', glossLang);
      loadGlossFor(v, morph, myToken);
    });
  });
  loadGlossFor(v, morph, myToken);
}
async function loadGlossFor(v, morph, token) {
  const bodyEl = wiBodyEl.querySelector('.wi-gloss-body');
  if (!bodyEl) return; // panel already replaced by a newer inspection
  wiBodyEl.querySelectorAll('.wi-lang-btn').forEach(b => b.classList.toggle('on', b.dataset.lang === glossLang));
  if (!morph.id) { bodyEl.textContent = 'No gloss (ayah-number token, not a word)'; return; }
  bodyEl.textContent = 'Loading gloss…';
  const idx = await fetchGlossIndex(glossLang, v.surah);
  if (token !== inspectorToken) return; // superseded by a newer word click while the fetch was in flight
  if (!idx) { bodyEl.textContent = 'Gloss unavailable (fetch failed)'; return; }
  const clipId = idx.words[String(morph.id)];
  if (!clipId) { bodyEl.textContent = 'No gloss for this word'; return; }
  const printed = idx.text[clipId];
  const spoken = idx.spoken && idx.spoken[clipId];
  bodyEl.innerHTML =
    '<div class="wi-gloss-text">' + printed + '</div>' +
    (spoken ? '<div class="wi-gloss-spoken">spoken: &ldquo;' + spoken + '&rdquo;</div>' : '') +
    '<button class="wi-play-btn" id="wiPlayBtn">&#9658; Play</button>';
  bodyEl.querySelector('#wiPlayBtn').addEventListener('click', () => {
    audio.pause(); // avoid overlapping the main recitation
    glossAudio.src = idx.base + 'audio/' + clipId + '.opus';
    glossAudio.play();
  });
}
function hideInspector() {
  wordInspectorEl.classList.remove('show');
  if (inspectedWordEl) inspectedWordEl.classList.remove('inspected');
  inspectedWordEl = null;
}
wiCloseBtn.addEventListener('click', hideInspector);

function clearHighlights() {
  readerClearLetterRange();
  document.querySelectorAll('.letter.lit').forEach(el => el.classList.remove('lit'));
  document.querySelectorAll('.word.active-word,.word.active-ayah').forEach(el=>el.classList.remove('active-word','active-ayah'));
}

function readerVerseAtTime(verses,file,ms,preferred=0){
  if(!file||!Number.isFinite(ms))return -1;
  const same=v=>v&&v.audio===file&&readerValidSpan(v.source_offset_ms,v.duration_ms);
  // A confirmed explicit seek owns its selected ayah while its span contains the clock.
  // Do not jump to the next ayah just because the manifest spans overlap.
  const cur=verses[preferred];
  if(cur&&same(cur)&&readerContainsTime(cur,ms))return preferred;
  const next=verses[preferred+1];
  if(next&&same(next)&&readerContainsTime(next,ms))return preferred+1;
  let best=-1,bestStart=-Infinity;
  for(let i=0;i<verses.length;i++){
    const v=verses[i];if(!same(v))continue;
    const start=Number(v.source_offset_ms);
    if(start<=ms&&ms<start+Number(v.duration_ms)&&start>=bestStart){best=i;bestStart=start;}
  }
  return best;
}
function readerVisualVerseAtTime(verses,file,visualMs,preferred,seekFloor){
  // Never show words before an explicit seek. During normal playback the
  // delayed clock may still belong to the preceding ayah on the same track.
  if(visualMs<seekFloor)return -1;
  return readerVerseAtTime(verses,file,visualMs,preferred);
}
function verseAtMs(ms){
  const idx=readerVerseAtTime(VERSES,currentAudioKey,ms,currentVerseIdx);
  return idx>=0?idx:currentVerseIdx;
}

function updateHighlight() {
  if(readerLoading||pendingAudioSeek||audio.seeking||!currentAudioKey||!readerAudioMatches(currentAudioKey)||loadStatusEl.classList.contains('error'))return;
  const ms=audio.currentTime*1000;
  const idx=readerVerseAtTime(VERSES,currentAudioKey,ms,currentVerseIdx);
  if(idx>=0&&idx!==currentVerseIdx){
    currentVerseIdx=idx;
    currentSurah=VERSES[idx].surah;
    readerUpdatePlayButtons();
  }
  const visualMs=readerHighlightTimeMs();
  const visualIdx=readerVisualVerseAtTime(VERSES,currentAudioKey,visualMs,readerVisualIdx,readerVisualSeekFloor);
  if(visualIdx<0){clearHighlights();if(!audio.paused)readerAdvancePlayback(false);return;}
  const changed=visualIdx!==readerVisualIdx;
  if(changed){
    readerVisualIdx=visualIdx;lastScrollKey='';clearHighlights();
    refreshScrubber(visualIdx);refreshInfoBar(visualIdx,true);
  }
  const v=VERSES[visualIdx];if(!v)return;
  const showFollow=experience!=='read'||readerPresentation==='translation';
  const activeWord=showFollow?activeWordAtMs(v,visualMs):null;
  const turned=followAudioToPrintedPage(visualIdx,activeWord);
  const scope = verseDomScope(v);
  const surface=readerPlaybackSurface();

  // Timed basmalah header (local Al-Hadr, surahs with bismillahPre).
  const bodyWordStart = (v.basmalahWords && v.words && v.words[0])
    ? v.source_offset_ms + v.words[0][1]
    : null;
  document.querySelectorAll('.bismillah .bismillah-word').forEach(el => {
    const parentSurah = el.closest('.bismillah');
    if (!showFollow || !surface?.contains(el) || v.ayah!==1 || (parentSurah && parentSurah.dataset.surah !== String(v.surah))) {
      el.classList.remove('active-word');
      return;
    }
    const s = +el.dataset.startMs, e = +el.dataset.endMs;
    let end = e + 40;
    const nextEl = el.nextElementSibling;
    if (nextEl && nextEl.classList && nextEl.classList.contains('bismillah-word')) {
      end = +nextEl.dataset.startMs;
    } else if (bodyWordStart != null) {
      end = bodyWordStart;
    }
    el.classList.toggle('active-word', visualMs >= s && visualMs < end);
  });

  readerHighlightCurrentLetter(v,activeWord,visualMs);
  // Native text range highlighting works in both views; no per-letter DOM split.
  document.querySelectorAll('.mushaf-pages .letter.lit').forEach(el=>el.classList.remove('lit'));

  // Word wash/box for Letter, Word, and Mushaf (Letter uses a lighter wash via CSS).
  surface?.querySelectorAll('.word' + scope).forEach(el => {
    el.classList.toggle('active-word',activeWord!==null&&+el.dataset.word===activeWord);
    el.classList.toggle('active-ayah',showFollow&&v.alignmentVerified===false&&!audio.paused);
  });
  document.querySelectorAll('.mushaf-pages .word.active-word,.mushaf-pages .word.active-ayah').forEach(el => {
    if(el.classList.contains('bismillah-word'))return;
    if (!surface?.contains(el) || el.dataset.surah !== String(v.surah) || el.dataset.ayah !== String(v.ayah)) {
      el.classList.remove('active-word','active-ayah');
    }
  });
  if(showFollow)scrollToPlayback(visualIdx,(changed||turned)&&!audio.paused&&followScrollMode!=='off');
  if(!audio.paused)readerAdvancePlayback(false);
}

// timeupdate may fire only about four times a second on mobile browsers.
// Sample the media clock while playing; never extrapolate from wall time.
let readerHighlightFrame=0,readerHighlightLastFrame=-Infinity;
function readerStopHighlightClock(){
  if(readerHighlightFrame)cancelAnimationFrame(readerHighlightFrame);
  readerHighlightFrame=0;readerHighlightLastFrame=-Infinity;
}
function readerStartHighlightClock(){
  if(readerHighlightFrame||audio.paused||document.hidden)return;
  const tick=now=>{
    readerHighlightFrame=0;
    if(audio.paused||audio.ended||document.hidden)return;
    if(now-readerHighlightLastFrame>=40){readerHighlightLastFrame=now;if(!readerSkipAds())updateHighlight();}
    if(!audio.paused&&!audio.ended&&!document.hidden&&!readerHighlightFrame)readerHighlightFrame=requestAnimationFrame(tick);
  };
  readerHighlightFrame=requestAnimationFrame(tick);
}
// Some recordings (the Para pack) carry ads inside the audio. The manifest lists them per track as
// skip:[[startSec,endSec],...]; playback jumps past them so they never play. The audio itself is untouched.
function readerTrackKey(u){return decodeURIComponent(String(u||'').split(/[?#]/)[0].split('/').pop()).replace(/\.[^.]+$/,'');}
function readerSkipAds(){
  const tracks=LOCAL_MANIFEST?.tracks;if(!tracks||!isLocalReciter())return false;
  const k=readerTrackKey(audio.currentSrc||audio.src);if(!k)return false;
  const t=tracks.find(t=>t.skip&&readerTrackKey(t.audio)===k);if(!t)return false;
  const ct=audio.currentTime;
  for(const [a,b] of t.skip)if(ct>=a&&ct<b-0.05){audio.currentTime=b;return true;}
  return false;
}
audio.addEventListener('timeupdate', () => {
  if(readerSkipAds())return;
  updateHighlight();
  if (audio.duration && !userSeeking) {
    seek.value = (audio.currentTime / audio.duration) * 1000;
    paintHadhrTimeline();
  }
  curTimeEl.textContent = fmtTime(audio.currentTime * 1000);
  totTimeEl.textContent = fmtTime((audio.duration || 0) * 1000);
  scheduleSaveResume();
});

function syncHadhrPlayButton() {
  const playing = !audio.paused && !audio.ended;
  playBtn.setAttribute('aria-label', playing ? 'Pause' : 'Play');
}
audio.addEventListener('play', () => {
  revealPlaybackChrome();
  syncHadhrPlayButton();
  applyPlaybackSpeed(speedSelect ? speedSelect.value : (localStorage.getItem('quran-playback-speed') || '1'));
});
audio.addEventListener('pause', () => {
  readerStopHighlightClock();updateHighlight();
  syncHadhrPlayButton();
  saveResumeState();
  scheduleChromeConceal();
});
audio.addEventListener('ended',()=>{
  readerStopHighlightClock();
  const singleWord=!!tapFrameId;cancelTapWordStop();
  updateHighlight();syncHadhrPlayButton();saveResumeState();if(!singleWord)readerAdvancePlayback(true);
});
audio.addEventListener('seeked',()=>{if(readerSkipAds())return;lastScrollKey='';updateHighlight();});
audio.addEventListener('playing',()=>{lastScrollKey='';updateHighlight();readerStartHighlightClock();});
document.addEventListener('visibilitychange',()=>{if(document.hidden)readerStopHighlightClock();else{lastScrollKey='';updateHighlight();readerStartHighlightClock();}});

// Save on every way a page can go away: desktop unload, mobile pagehide/bfcache,
// tab switch, and the page being frozen in the background.
const saveNow = () => { clearTimeout(resumeSaveTimer); saveResumeState(readerReadingIdx()); };
window.addEventListener('beforeunload', saveNow);
window.addEventListener('pagehide', saveNow);
document.addEventListener('freeze', saveNow);
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'hidden') saveNow();
});
// Reading without playback: remember the first ayah visible below the fixed header.
function readerReadingIdx() {
  if (!audio.paused || pendingAudioSeek) return currentVerseIdx;
  const top = (document.getElementById('readerModeBar')?.getBoundingClientRect().bottom || 0) + 4;
  const onScreen = el => { const r = el.getBoundingClientRect(); return r.bottom > top && r.top < innerHeight && r.width; };
  // The ayah you selected wins while it is on screen; only scrolling it away moves the saved position.
  const cur = VERSES[currentVerseIdx];
  if (cur && [...document.querySelectorAll(`[data-surah="${cur.surah}"][data-ayah="${cur.ayah}"]`)].some(onScreen)) return currentVerseIdx;
  for (const el of document.querySelectorAll('[data-ayah][data-surah]')) {
    const r = el.getBoundingClientRect();
    if (r.bottom > top && r.top < innerHeight && r.width) {
      const i = findVerseIdx(+el.dataset.surah, +el.dataset.ayah);
      return i >= 0 ? i : currentVerseIdx;
    }
  }
  return currentVerseIdx;
}
let scrollSaveTimer = 0;
window.addEventListener('scroll', () => {
  if (!audio.paused || readerLoading) return;
  clearTimeout(scrollSaveTimer);
  scrollSaveTimer = setTimeout(() => saveResumeState(readerReadingIdx()), 1200);
}, { passive: true });

prevAyahBtn.addEventListener('click', () => {
  if(readerLoading)return;
  revealPlaybackChrome();
  if (currentVerseIdx > 0) jumpToVerse(currentVerseIdx - 1, pendingAudioSeek?.autoplay??!audio.paused);
});
nextAyahBtn.addEventListener('click', () => {
  if(readerLoading)return;
  revealPlaybackChrome();
  if (currentVerseIdx < VERSES.length - 1) jumpToVerse(currentVerseIdx + 1, pendingAudioSeek?.autoplay??!audio.paused);
});

playBtn.addEventListener('click', () => {
  if(readerLoading)return;
  if(pendingAudioSeek){pendingAudioSeek.autoplay=!pendingAudioSeek.autoplay;if(!pendingAudioSeek.autoplay)cancelTapWordStop();return;}
  if (audio.paused) {
    if (browsing) exitBrowse();
    if(VERSES[currentVerseIdx])ensureAudioForVerse(currentVerseIdx,true);
  } else {
    if(pendingAudioSeek)pendingAudioSeek.autoplay=false;
    cancelTapWordStop();audio.pause();
  }
});

let chromeConcealTimer = null;
function revealPlaybackChrome() {
  if (chromeConcealTimer) clearTimeout(chromeConcealTimer);
  chromeConcealTimer = null;
  controlsEl.classList.remove('is-concealed');
  controlsRevealBtn.classList.remove('show');
}
function concealPlaybackChrome() { revealPlaybackChrome(); }
function scheduleChromeConceal() {
  if (chromeConcealTimer) clearTimeout(chromeConcealTimer);
  if (!audio.paused) return;
  chromeConcealTimer = setTimeout(concealPlaybackChrome, 2400);
}
controlsRevealBtn.addEventListener('click', () => {
  revealPlaybackChrome();
  scheduleChromeConceal();
});
controlsEl.addEventListener('pointerdown', revealPlaybackChrome);
mushafPagesEl.addEventListener('click', () => {
  if (controlsEl.classList.contains('is-concealed')) revealPlaybackChrome();
  else scheduleChromeConceal();
});
scheduleChromeConceal();

function paintHadhrTimeline(){
  seek.style.setProperty('--hadhr-progress',Number(seek.value)/10+'%');
}
seek.addEventListener('input',paintHadhrTimeline);
audio.addEventListener('emptied',()=>{
  seek.value=0;
  paintHadhrTimeline();
});
seek.addEventListener('mousedown', () => userSeeking = true);
seek.addEventListener('touchstart', () => userSeeking = true);
function seekWithinRecording(ms) {
  if(readerLoading||pendingAudioSeek||!audio.duration||!currentAudioKey)return;
  cancelTapWordStop();
  const candidates=VERSES.map((v,idx)=>({v,idx})).filter(x=>x.v.audio===currentAudioKey&&readerValidSpan(x.v.source_offset_ms,x.v.duration_ms));
  if(!candidates.length)return;
  const start=Math.min(...candidates.map(x=>Number(x.v.source_offset_ms)));
  const end=Math.max(...candidates.map(x=>Number(x.v.source_offset_ms)+Number(x.v.duration_ms)));
  const target=Math.max(start,Math.min(end-1,ms));
  const idx=readerVerseAtTime(VERSES,currentAudioKey,target,currentVerseIdx);
  if(idx>=0)seekToWordMs(target,idx,!audio.paused);
  else {
    const next=candidates.filter(x=>Number(x.v.source_offset_ms)>target).sort((a,b)=>Number(a.v.source_offset_ms)-Number(b.v.source_offset_ms))[0];
    if(next)seekToWordMs(Number(next.v.source_offset_ms),next.idx,!audio.paused);
  }
}
seek.addEventListener('change', () => {
  userSeeking=false;
  seekWithinRecording(Number(seek.value)/1000*audio.duration*1000);
});
for(const [id, seconds] of [['skipBack10',-10],['skipForward10',10]]){
  document.getElementById(id).addEventListener('click',()=>{
    if(browsing)exitBrowse();
    revealPlaybackChrome();
    seekWithinRecording((audio.currentTime+seconds)*1000);
  });
}

document.getElementById('modeLetter').addEventListener('click', () => setMode('letter'));
document.getElementById('modeWord').addEventListener('click', () => setMode('word'));
document.getElementById('modeMushaf').addEventListener('click', () => setMode('mushaf'));
const tapWordBtn = document.getElementById('tapWordToggle');
function syncTapWordButton() {
  tapWordBtn.classList.toggle('on', tapWordMode);
  tapWordBtn.setAttribute('aria-pressed', tapWordMode ? 'true' : 'false');
}
syncTapWordButton();
tapWordBtn.addEventListener('click', () => {
  tapWordMode = !tapWordMode;
  localStorage.setItem('quran-tap-word-audio', tapWordMode ? '1' : '0');
  if (!tapWordMode) cancelTapWordStop();
  syncTapWordButton();
});
if (scriptSelect) {
  scriptSelect.addEventListener('change', async () => {
    textScript = scriptSelect.value;
    localStorage.setItem('quran-text-script', textScript);
    if (textScript === 'uthmani-simple') {
      tajweedOn = false;
      await Promise.all([...new Set(VERSES.map(v => v.surah))].map(ensureUthmaniSimple));
    }
    renderMushafPages();
    setMode(mode);
  });
}
const tajweedBtn = document.getElementById('tajweedToggle');
tajweedBtn.addEventListener('click', async () => {
  if (mode !== 'mushaf' || textScript === 'uthmani-simple' || !mushafSupportsTajweed()) return;
  const profile = layoutProfile();
  if (profile.tajweedForced) return; // V4 layout is always colored
  tajweedOn = !tajweedOn;
  tajweedBtn.classList.toggle('on', tajweedOn);
  if (tajweedOn) {
    const pages = readerPageNumbers(VERSES);
    await Promise.all(pages.map(p => ensurePageFont('v4', p)));
  }
  renderMushafPages();
});
function setMode(m) {
  const prev = mode;
  mode = m;
  document.body.classList.remove('follow-mode-letter', 'follow-mode-word', 'follow-mode-mushaf');
  document.body.classList.add('follow-mode-' + m);
  document.getElementById('modeLetter').classList.toggle('on', m === 'letter');
  document.getElementById('modeWord').classList.toggle('on', m === 'word');
  document.getElementById('modeMushaf').classList.toggle('on', m === 'mushaf');
  // All reading modes preserve canonical word order. Unicode words use
  // native joining; authentic QCF glyphs are used only with a loaded font.
  versesEl.style.display = 'none';
  mushafPagesEl.style.display = 'flex';
  tajweedBtn.disabled = m !== 'mushaf' || textScript === 'uthmani-simple'
    || !mushafSupportsTajweed() || !!layoutProfile().tajweedForced;
  if (textScript === 'uthmani-simple') tajweedBtn.classList.remove('on');
  fontSelect.disabled = m === 'mushaf' && textScript !== 'uthmani-simple';
  // Auto font resolves differently for Letter vs Word; always re-paint when
  // leaving/entering mushaf or when Auto is selected.
  if (VERSES.length && ((prev === 'mushaf') !== (m === 'mushaf') || currentTextFont === 'auto' || prev !== m)) {
    renderMushafPages();
  }
  clearHighlights();
}

const experienceButtons = {
  read: document.getElementById('experienceRead'),
  follow: document.getElementById('experienceFollow'),
  explore: document.getElementById('experienceExplore'),
};
function setTapWordMode(on) {
  tapWordMode = !!on;
  localStorage.setItem('quran-tap-word-audio', tapWordMode ? '1' : '0');
  if (!tapWordMode) cancelTapWordStop();
  syncTapWordButton();
}
function applyExperience(shouldRender = true) {
  const previousExperience=document.body.dataset.experience;
  if(previousExperience!==experience)followManualAudioPage=null;
  document.body.dataset.experience = experience;
  document.body.dataset.readingStyle = readingStyle;
  Object.entries(experienceButtons).forEach(([key, btn]) => btn.classList.toggle('on', key === experience));
  const reflow = readingStyle === 'reflow';
  typographyPanel.classList.toggle('settings-hidden', !reflow);
  fontRow.classList.toggle('settings-hidden', !reflow);
  const nextMode=experience==='explore'?'word':reflow?(experience==='follow'?followPreference:'word'):'mushaf';
  setTapWordMode(experience==='explore');
  const samePaper=previousExperience!==experience&&
    ['read','follow'].includes(previousExperience)&&['read','follow'].includes(experience)&&mode===nextMode;
  if(samePaper){clearHighlights();if(experience==='follow')updateHighlight();return;}
  setMode(nextMode);
  if (shouldRender && VERSES.length) renderMushafPages();
}
Object.entries(experienceButtons).forEach(([key, btn]) => {
  btn.addEventListener('click', () => {
    experience = key;
    localStorage.setItem('quran-experience', experience);
    applyExperience();
  });
});
readingStyleSelect.addEventListener('change', () => {
  readingStyle = readingStyleSelect.value;
  localStorage.setItem('quran-reading-style', readingStyle);
  applyExperience();
});
followModeSelect.addEventListener('change', () => {
  followPreference = followModeSelect.value;
  localStorage.setItem('quran-follow-mode', followPreference);
  if (experience === 'follow') applyExperience();
});
applyExperience(false);

// --- Letter-browse mode: step through every letter in the mushaf one at a
// time (like paging through the dataset's letter tier directly) instead of
// continuous playback. Pauses on each letter and plays just its own clip.
let browsing = false;
let browseIdx = 0;
const browseBar = document.getElementById('browseBar');
const browseLetterEl = document.getElementById('browseLetter');
const browseMetaEl = document.getElementById('browseMeta');
const modeBrowseBtn = document.getElementById('modeBrowse');

function enterBrowse() {
  if(!flatLetters.length)return;
  browsing = true;
  audio.pause();
  browseBar.classList.add('on');
  modeBrowseBtn.classList.add('on');
  showBrowseLetter(browseIdx);
}
function exitBrowse() {
  browsing = false;
  browseBar.classList.remove('on');
  modeBrowseBtn.classList.remove('on');
}
function showBrowseLetter(gidx) {
  if(!flatLetters.length)return;
  browseIdx = Math.max(0, Math.min(flatLetters.length - 1, gidx));
  const L = flatLetters[browseIdx];
  browseLetterEl.textContent = L.char;
  browseMetaEl.textContent = L.verse.surah + ':' + L.verse.ayah + ' — letter ' + (browseIdx + 1) + ' / ' + flatLetters.length;

  playMeasuredInterval(L.verse, L.verseIdx, L.startMs, L.endMs);
  clearHighlights();
  const cell = document.querySelector('.letter[data-gidx="' + browseIdx + '"]');
  if (cell) {
    cell.classList.add('lit');
    cell.scrollIntoView({ behavior: 'smooth', block: 'center' });
  } else {
    for(const word of mushafPagesEl.querySelectorAll('.word'+verseDomScope(L.verse))){
      const match=(readerLetterRanges.get(word)||[]).find(r=>r.gidx===browseIdx);
      if(match){readerPaintLetterRange(word,match);word.scrollIntoView({behavior:'smooth',block:'center'});break;}
    }
  }


}
document.getElementById('browsePrev').addEventListener('click', () => showBrowseLetter(browseIdx - 1));
document.getElementById('browseNext').addEventListener('click', () => showBrowseLetter(browseIdx + 1));
modeBrowseBtn.addEventListener('click', () => { if (browsing) exitBrowse(); else enterBrowse(); });
document.addEventListener('keydown', (e) => {
  if (!browsing) return;
  if (e.key === 'ArrowLeft') showBrowseLetter(browseIdx + 1);   // RTL: left = next
  if (e.key === 'ArrowRight') showBrowseLetter(browseIdx - 1);  // RTL: right = prev
  if (e.key === 'Escape') exitBrowse();
});
seek.addEventListener('click', () => { if (browsing) exitBrowse(); });


  // Navigation and bookmarks delegate all reading/audio changes to the existing
  // QUSX engine. No changes to canonical words, glyphs or timing data.
  const readerUI = id => document.getElementById(id);
  let readerTab = 'surah', readerBusy = false, readerLastLocation = '';
  let readerBookmarks = [];
  try {
    const saved = JSON.parse(localStorage.getItem('qusx-reader-bookmarks') || '[]');
    if (Array.isArray(saved)) readerBookmarks = saved.filter(x => typeof x === 'string' && /^[0-9]+:[0-9]+$/.test(x));
  } catch (_) {}
  const browseDialog=readerUI('readerSidebar'), browseToggle=readerUI('readerNavToggle');
  function readerSidebar(open) {
    if(open===browseDialog.open)return;
    if(open){
      if(!chromeMoreEl.hidden) chromeMoreBtn.click();
      browseDialog.hidden=false;
      readerNav();
      browseDialog.showModal();
    }else{
      browseDialog.close();
      browseDialog.hidden=true;
    }
    browseToggle.setAttribute('aria-expanded',String(open));
  }
  function readerNav() {
    if(browseDialog.hidden)return;
    const list = readerUI('readerNavList');
    const term = readerUI('readerSearch').value.trim().toLowerCase();
    list.replaceChildren();
    let items;
    if (readerTab === 'surah') {
      items = SURAH_INDEX.map(s => ({key:String(s.num), number:s.num, name:s.name, ar:s.nameArabic, disabled:!!Array.from(surahSelect.options).find(o=>+o.value===s.num)?.disabled}));
    } else if (readerTab === 'juz') {
      if (!isLocalReciter() || !LOCAL_ALHADR_AVAILABLE) {
        const note=document.createElement('p'); note.className='reader-nav-help'; note.textContent='Choose Wird or Rihla in Reading settings to browse Juz recordings.'; list.append(note); return;
      }
      items=Array.from(juzSelect.options).map(o=>({key:o.value,number:o.value,name:'Juz '+o.value,disabled:o.disabled}));
    } else {
      items=readerBookmarks.map(key=>{const s=SURAH_INDEX.find(x=>x.num===+key.split(':')[0]); return {key,number:'★',name:(s?.name||'Surah')+' · '+key};});
    }
    for(const item of items) {
      if(term && !(item.key+' '+item.name+' '+(item.ar||'')).toLowerCase().includes(term))continue;
      const btn=document.createElement('button');btn.type='button';btn.disabled=!!item.disabled || readerBusy;
      const num=document.createElement('span');num.className='reader-nav-num';num.textContent=item.number;
      const name=document.createElement('span');name.textContent=item.name;btn.append(num,name);
      if(item.ar){const ar=document.createElement('span');ar.className='reader-nav-ar';ar.lang='ar';ar.textContent=item.ar;btn.append(ar);}
      const current=readerTab==='surah'?+item.key===currentSurah:readerTab==='juz'?browseMode==='juz'&&+item.key===currentJuz:item.key===readerLastLocation;
      if(current)btn.setAttribute('aria-current','true');
      btn.onclick=()=>{
        if(readerTab==='juz'){
          readerSidebar(false);
          openHadhrJuzAlbum(+item.key);
        }else{
          closeHadhrJuzAlbum(false);
          readerNavigate(item.key,readerTab);
        }
      };list.append(btn);
    }
    if(!list.children.length){const note=document.createElement('p');note.className='reader-nav-help';note.textContent=readerTab==='saved'&&!readerBookmarks.length?'No saved verses yet.':'No matching results.';list.append(note);}
  }
  function readerSetTab(tab) {
    readerTab=tab;
    for(const [id,t] of [['readerSurahs','surah'],['readerJuz','juz'],['readerSaved','saved']])readerUI(id).setAttribute('aria-pressed',String(t===tab));
    readerUI('readerSearch').value='';readerUI('readerSearch').placeholder='Search '+(tab==='saved'?'saved verses':tab);readerNav();
  }
  function readerSync(idx) {
    const v=VERSES[idx]; if(!v)return;
    const key=v.surah+':'+v.ayah;
    if(key===readerLastLocation)return;
    readerLastLocation=key;
    const meta=SURAH_INDEX.find(s=>s.num===v.surah);
    readerUI('readerArabicName').textContent=meta?.nameArabic||'';
    readerUI('readerChapterName').textContent=meta?.name||'The Quran';
    // Compact heading shows just the current verse; the full line stays as a tooltip.
    readerUI('readerChapterMeta').textContent=key;
    readerUI('readerChapterMeta').title=(browseMode==='juz'?'Juz '+currentJuz+' · ':'')+'Surah '+v.surah+' · '+(meta?.ayahCount||'')+' verses';
    readerUI('readerAyah').max=meta?.ayahCount||1;
    if(document.activeElement!==readerUI('readerAyah'))readerUI('readerAyah').value=v.ayah;
    const saved=readerBookmarks.includes(key);
    readerUI('readerBookmark').textContent=saved?'★':'☆';
    readerUI('readerBookmark').title=saved?'Saved — tap to remove':'Save verse';
    readerUI('readerBookmark').setAttribute('aria-pressed',String(saved));
    readerUI('readerMeanings').href='https://dfordev1.github.io/qusx-audio/#'+key;
    readerNav();
  }
  async function readerNavigate(key,tab) {
    if(readerBusy)return;
    readerBusy=true;readerNav();readerUI('readerNotice').textContent='';
    try {
      readerStopGloss();audio.pause();
      if(tab==='juz'){await loadJuz(+key,{keepPlaying:false});}
      else {
        const [sn,an]=String(key).split(':').map(Number);
        const meta=SURAH_INDEX.find(s=>s.num===sn);
        if(!meta || (an && (an<1 || an>meta.ayahCount)))throw new Error('Invalid verse');
        if(Array.from(surahSelect.options).find(o=>+o.value===sn)?.disabled)throw new Error('This surah is unavailable for the selected reciter.');
        if(browseMode!=='surah'||currentSurah!==sn||!VERSES.some(v=>v.surah===sn))await loadSurah(sn,{keepPlaying:false});
        if(loadStatusEl.classList.contains('error'))throw new Error(loadStatusEl.textContent);
        const idx=VERSES.findIndex(v=>v.surah===sn&&v.ayah===(an||1));
        if(idx<0)throw new Error('Verse is not available in the current alignment.');
        seekVerseStart(idx,false);
        saveResumeState();
      }
      readerSidebar(false);
    }catch(e){readerUI('readerNotice').textContent=e.message||String(e);}
    finally{readerBusy=false;readerLastLocation='';readerSync(currentVerseIdx);readerNav();}
  }
  readerUI('readerNavToggle').onclick=()=>readerSidebar(readerUI('readerSidebar').hidden);
  readerUI('readerBrowseClose').onclick=()=>readerSidebar(false);
  browseDialog.addEventListener('cancel',e=>{e.preventDefault();readerSidebar(false);});
  browseDialog.addEventListener('click',e=>{
    if(e.target!==browseDialog)return;
    const box=browseDialog.getBoundingClientRect();
    if(e.clientX<box.left||e.clientX>box.right||e.clientY<box.top||e.clientY>box.bottom)readerSidebar(false);
  });
  readerUI('readerSurahs').onclick=()=>readerSetTab('surah');
  readerUI('readerJuz').onclick=()=>readerSetTab('juz');
  readerUI('readerSaved').onclick=()=>readerSetTab('saved');
  readerUI('readerSearch').oninput=readerNav;
  readerUI('readerGo').onclick=()=>{const ayah=Number(readerUI('readerAyah').value);if(Number.isInteger(ayah)&&ayah>=1&&ayah<=Number(readerUI('readerAyah').max))readerNavigate(currentSurah+':'+ayah,'saved');else readerUI('readerNotice').textContent='Enter a valid verse number.';};
  readerUI('readerAyah').onkeydown=e=>{if(e.key==='Enter')readerUI('readerGo').click();};
  readerUI('readerBookmark').onclick=()=>{
    const v=VERSES[currentVerseIdx];if(!v)return;
    const key=v.surah+':'+v.ayah;
    readerBookmarks=readerBookmarks.includes(key)?readerBookmarks.filter(k=>k!==key):[...readerBookmarks,key];
    try{localStorage.setItem('qusx-reader-bookmarks',JSON.stringify(readerBookmarks));}catch(_){}
    readerLastLocation='';readerSync(currentVerseIdx);
  };
  readerUI('readerShare').onclick=async()=>{
    const v=VERSES[currentVerseIdx];if(!v)return;
    const url=new URL(location.href);if(currentMadaniPageRoute())url.pathname='/';url.hash=v.surah+':'+v.ayah;
    try{await navigator.clipboard.writeText(url.href);readerUI('readerNotice').textContent='Verse link copied.';}
    catch(_){history.replaceState(null,'',url);readerUI('readerNotice').textContent='Verse link is in the address bar.';}
  };
  // Existing native selectors remain available and govern reciter restrictions.
  const readerObserver=new MutationObserver(()=>readerNav());
  readerObserver.observe(surahSelect,{childList:true,subtree:true,attributes:true,attributeFilter:['disabled']});
  readerObserver.observe(juzSelect,{childList:true,subtree:true,attributes:true,attributeFilter:['disabled']});
  reciterSelect.addEventListener('change',()=>readerNav());


  // Separate translation renderer using QUSX's canonical text and timing.
  function readerEl(tag,cls,content){
    const e=document.createElement(tag);if(cls)e.className=cls;
    if(content!=null)e.textContent=content;return e;
  }
  function readerVerseKey(v){return v.surah+':'+v.ayah;}
  function readerIconButton(icon,label,handler){
    const b=readerEl('button','qv-action',icon);b.type='button';b.title=label;b.setAttribute('aria-label',label);b.onclick=handler;return b;
  }
  function readerSetSaved(v,btn){
    const key=readerVerseKey(v);
    readerBookmarks=readerBookmarks.includes(key)?readerBookmarks.filter(x=>x!==key):[...readerBookmarks,key];
    try{localStorage.setItem('qusx-reader-bookmarks',JSON.stringify(readerBookmarks));}catch(_){}
    readerRefreshVerseActions();readerLastLocation='';readerSync(currentVerseIdx);readerNav();
  }
  function readerRefreshVerseActions(){
    for(const b of document.querySelectorAll('.qv-save')){
      const saved=readerBookmarks.includes(b.dataset.key);b.textContent=saved?'★':'☆';
      b.setAttribute('aria-pressed',String(saved));
    }
  }
  async function readerCopyVerse(v,btn){
    const url=new URL(location.href);url.hash=readerVerseKey(v);
    try{await navigator.clipboard.writeText(url.href);btn.title='Copied';readerUI('readerNotice').textContent='Verse link copied.';}
    catch(_){history.replaceState(null,'',url);readerUI('readerNotice').textContent='Verse link is in the address bar.';}
  }
  const readerTranslations=new Map();
  function readerGetTranslation(sn){
    if(readerTranslations.has(sn))return readerTranslations.get(sn);
    const task=fetch('https://api.alquran.cloud/v1/surah/'+sn+'/en.pickthall')
      .then(r=>{if(!r.ok)throw Error('Translation unavailable');return r.json();})
      .then(j=>{
        if(j.data?.number!==sn||!Array.isArray(j.data.ayahs)||j.data.edition?.identifier!=='en.pickthall')throw Error('Unexpected translation response');
        return new Map(j.data.ayahs.filter(a=>Number.isInteger(a.numberInSurah)&&typeof a.text==='string').map(a=>[a.numberInSurah,a.text]));
      }).catch(e=>{readerTranslations.delete(sn);throw e;});
    readerTranslations.set(sn,task);return task;
  }
  function readerFillTranslation(v,el,credit){
    el.textContent='Loading translation…';credit.textContent='';
    readerGetTranslation(v.surah).then(map=>{
      if(!el.isConnected)return;
      if(!map.has(v.ayah))throw Error('Verse translation unavailable');
      el.textContent=map.get(v.ayah);credit.textContent='— Marmaduke Pickthall · Al Quran Cloud';
    }).catch(()=>{
      if(!el.isConnected)return;el.textContent='Translation unavailable. ';
      const b=readerEl('button','qv-retry','Retry');b.type='button';
      b.onclick=()=>readerFillTranslation(v,el,credit);el.append(b);
    });
  }
  const readerGlossPromises=new Map();
  function readerGetGloss(lang,sn){
    const key=lang+':'+sn;
    if(!readerGlossPromises.has(key)){
      const p=fetchGlossIndex(lang,sn).then(idx=>{if(!idx)readerGlossPromises.delete(key);return idx;});
      readerGlossPromises.set(key,p);
    }
    return readerGlossPromises.get(key);
  }
  let readerPlayingGloss=null;
  function readerStopGloss(){
    glossAudio.pause();
    if(readerPlayingGloss)readerPlayingGloss.setAttribute('aria-pressed','false');
    readerPlayingGloss=null;
  }
  function readerGlossWord(v,wIdx,span){
    const wrap=readerEl('span','qv-gloss');wrap.append(span);
    const b=readerEl('button','','…');b.type='button';b.disabled=true;b.setAttribute('aria-pressed','false');wrap.append(b);
    const id=String(morphFor(v,wIdx)?.id||'');
    const lang=readerGlossLanguage;
    if(!id){b.textContent='—';return wrap;}
    readerGetGloss(lang,v.surah).then(idx=>{
      if(!b.isConnected)return;
      const clip=idx?.words?.[id];
      const owner=idx?.merged?.[id];
      if(!clip||!idx.text?.[clip]){b.textContent='—';return;}
      b.textContent=owner?'←':idx.text[clip];
      b.title=owner?'Meaning shown with adjacent word':'Play synthesised meaning (not recitation)';
      b.disabled=false;
      b.onclick=e=>{
        e.stopPropagation();
        const same=readerPlayingGloss===b;readerStopGloss();if(same)return;
        audio.pause();readerPlayingGloss=b;b.setAttribute('aria-pressed','true');
        glossAudio.src=GLOSS_BASE[lang]+'audio/'+clip+'.opus';
        glossAudio.play().catch(()=>readerStopGloss());
      };
    });
    return wrap;
  }

  // Mobile shaping: DOM boundaries between Arabic letters can break joining.
  // Preserve one intact text node per canonical word and keep timing metadata
  // outside that node. Range highlights do not introduce shaping boundaries.
  function readerBuildShapedWord(v,wIdx,verseIdx){
    const text=visualWordText(v,wIdx,(v.qusxWords||[])[wIdx-1]||'');
    let word=v.letters?.word_idx?buildTimedWordSpan(v,wIdx,verseIdx):null;
    if(!word){
      word=readerEl('span','word');
      word.dataset.word=wIdx;word.dataset.surah=v.surah;word.dataset.ayah=v.ayah;
      const timing=(v.words||[]).find(row=>row[0]===wIdx);
      if(timing){
        const start=v.source_offset_ms+timing[1];
        word.dataset.startMs=start;
        word.addEventListener('click',e=>{e.stopPropagation();handleWordTap(v,wIdx,verseIdx,start);});
      }
      bindGrammarHandlers(word,morphFor(v,wIdx),v,wIdx);
    }
    let offset=0;
    const ranges=[];
    const letters=[...word.querySelectorAll('.letter:not(.mark-only)')];
    // Build offsets against the exact displayed source. If an old letter
    // renderer has hidden an orthographic mark, decline the range rather than
    // modify Quran text or highlight an incorrect character.
    if(letters.length&&letters.map(el=>el.textContent).join('')===text){
      for(const el of letters){
        const length=el.textContent.length;
        if(length)ranges.push({from:offset,to:offset+length,start:Number(el.dataset.start),gidx:Number(el.dataset.gidx)});
        offset+=length;
      }
    }
    word.textContent=text;
    word.lang='ar';word.dir='rtl';
    if(ranges.length)readerLetterRanges.set(word,ranges);
    return word;
  }
  function readerClearLetterRange(){
    if(typeof CSS!=='undefined'&&CSS.highlights)CSS.highlights.delete('qusx-timed-letter');
  }
  function readerPaintLetterRange(word,entry){
    if(!entry||!word?.firstChild||typeof Highlight!=='function'||typeof CSS==='undefined'||!CSS.highlights)return;
    const node=word.firstChild;
    if(node.nodeType!==3||entry.to>node.length)return;
    const range=document.createRange();
    range.setStart(node,entry.from);range.setEnd(node,entry.to);
    CSS.highlights.set('qusx-timed-letter',new Highlight(range));
  }
  function readerHighlightCurrentLetter(v,activeWord,ms){
    readerClearLetterRange();
    if(mode!=='letter'||activeWord==null||v.letterTimingApproximate)return;
    const word=readerPlaybackSurface()?.querySelector('.word'+verseDomScope(v)+'[data-word="'+activeWord+'"]');
    if(!word)return;
    const ranges=readerLetterRanges.get(word)||[];
    let match=null;
    for(const entry of ranges){if(ms>=entry.start)match=entry;else break;}
    readerPaintLetterRange(word,match);
  }

  function renderVerseReader(){
    readerStopGloss();readerClearLetterRange();mushafPagesEl.replaceChildren();mushafPagesEl.classList.remove('page-mode');mushafPageCount=0;
    if(pageNavEl)pageNavEl.classList.remove('visible');
    flatLetters=[];hydrateSimpleTextForVisibleVerses();
    const frag=document.createDocumentFragment();
    for(const [i,v] of VERSES.entries()){
      if(v.ayah===1&&v.surah!==1&&v.surah!==9){
        const b=readerEl('div','bismillah','بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ');b.lang='ar';b.dir='rtl';frag.append(b);
      }
      const row=readerEl('article','qv');row.dataset.verseKey=readerVerseKey(v);
      const actions=readerEl('div','qv-actions');actions.append(readerEl('span','qv-ref',readerVerseKey(v)));
      const play=readerIconButton('▶','Play verse '+readerVerseKey(v),()=>{
        if(readerLoading)return;
        cancelTapWordStop();readerStopGloss();
        if(currentVerseIdx===i&&!audio.paused){audio.pause();return;}
        seekVerseStart(i,true);
      });
      play.classList.add('qv-play');play.dataset.idx=i;actions.append(play);
      const save=readerIconButton('☆','Save verse '+readerVerseKey(v),()=>readerSetSaved(v,save));
      save.classList.add('qv-save');save.dataset.key=readerVerseKey(v);actions.append(save);
      actions.append(readerIconButton('↗','Copy verse link '+readerVerseKey(v),e=>readerCopyVerse(v,e.currentTarget)));
      if(v.sajda)actions.append(readerEl('small','', '۩ Sajda'));
      const content=readerEl('div','qv-content');
      const ar=readerEl('div','qv-arabic verse-text');ar.lang='ar';ar.dir='rtl';
      for(let wi=1;wi<=(v.qusxWords||[]).length;wi++){
        const word=readerBuildShapedWord(v,wi,i);
        ar.append(readerGlossEnabled?readerGlossWord(v,wi,word):word,document.createTextNode(' '));
      }
      if(!(v.qusxWords||[]).length)ar.append(document.createTextNode(v.text||''));
      {const pinEl=readerEl('span','ayah-pin',toArabicDigits(v.ayah));readerTagAyahMarker(pinEl,v);ar.append(pinEl);}
      const tr=readerEl('p','qv-translation','Loading translation…');tr.lang='en';tr.dir='ltr';
      const credit=readerEl('small','qv-credit');
      content.append(ar,tr,credit);row.append(actions,content);frag.append(row);
      readerFillTranslation(v,tr,credit);
    }
    mushafPagesEl.append(frag);readerRefreshVerseActions();readerUpdatePlayButtons();
  }
  function readerUpdatePlayButtons(){
    for(const b of document.querySelectorAll('.qv-play')){
      const playing=Number(b.dataset.idx)===currentVerseIdx&&!audio.paused;b.textContent=playing?'Ⅱ':'▶';
      b.setAttribute('aria-pressed',String(playing));
    }
  }
  function readerSwitchPresentation(value){
    readerPresentation=value==='reading'?'reading':'translation';
      document.body.classList.toggle('reader-translation',readerPresentation==='translation');
    readerUI('readerTranslationMode').setAttribute('aria-pressed',String(readerPresentation==='translation'));
    readerUI('readerReadingMode').setAttribute('aria-pressed',String(readerPresentation==='reading'));
    readerUI('readerGlossToggle').hidden=readerPresentation!=='translation';
    readerUI('readerGlossLanguage').hidden=readerPresentation!=='translation'||!readerGlossEnabled;
    renderMushafPages();updateHighlight();
    if(VERSES[currentVerseIdx])scrollToPlayback(currentVerseIdx,true);
  }
  readerUI('readerTranslationMode').onclick=()=>readerSwitchPresentation('translation');
  readerUI('readerReadingMode').onclick=()=>readerSwitchPresentation('reading');
  readerUI('readerQuickSettings').onclick=()=>readerUI('chromeMoreBtn').click();
  readerUI('readerGlossToggle').onclick=()=>{
    readerGlossEnabled=!readerGlossEnabled;readerUI('readerGlossToggle').setAttribute('aria-pressed',String(readerGlossEnabled));
    readerUI('readerGlossLanguage').hidden=!readerGlossEnabled;renderMushafPages();updateHighlight();
  };
  readerUI('readerGlossLanguage').value=readerGlossLanguage;
  readerUI('readerGlossLanguage').onchange=()=>{
    readerGlossLanguage=readerUI('readerGlossLanguage').value;renderMushafPages();updateHighlight();
  };
  audio.addEventListener('play',()=>{readerStopGloss();readerUpdatePlayButtons();});
  audio.addEventListener('pause',readerUpdatePlayButtons);
  glossAudio.addEventListener('ended',readerStopGloss);
  glossAudio.addEventListener('error',readerStopGloss);
  document.body.classList.toggle('reader-translation',readerPresentation==='translation');
  readerUI('readerTranslationMode').setAttribute('aria-pressed',String(readerPresentation==='translation'));
  readerUI('readerReadingMode').setAttribute('aria-pressed',String(readerPresentation==='reading'));
  readerUI('readerGlossToggle').hidden=readerPresentation!=='translation';

  // One view switch (Read · Follow · Explore · Translate) drives the two older controls:
  // the translation/reading presentation and the read/follow/explore experience.
  const viewSwitch=readerUI('viewSwitch');
  function readerCurrentView(){return readerPresentation==='translation'?'translate':experience;}
  function readerSyncViewSwitch(){
    const view=readerCurrentView();
    for(const b of viewSwitch.querySelectorAll('button'))b.setAttribute('aria-pressed',String(b.dataset.view===view));
    document.body.dataset.view=view;
  }
  viewSwitch.addEventListener('click',e=>{
    const b=e.target.closest('button[data-view]');if(!b)return;
    const view=b.dataset.view;
    if(view==='translate'){if(readerPresentation!=='translation')readerSwitchPresentation('translation');}
    else{
      if(readerPresentation!=='reading')readerSwitchPresentation('reading');
      experienceButtons[view]?.click();
    }
    readerSyncViewSwitch();
  });
  for(const id of ['readerTranslationMode','readerReadingMode'])readerUI(id).addEventListener('click',readerSyncViewSwitch);
  Object.values(experienceButtons).forEach(btn=>btn.addEventListener('click',readerSyncViewSwitch));
  readerSyncViewSwitch();

  // Passing messages ("Resumed 2:54", "Verse link copied.") clear themselves; errors stay.
  for(const el of [loadStatusEl,readerUI('readerNotice')]){
    let timer=0;
    new MutationObserver(()=>{
      clearTimeout(timer);
      if(!el.textContent||el.classList.contains('error'))return;
      timer=setTimeout(()=>{if(!el.classList.contains('error'))el.textContent='';},3500);
    }).observe(el,{childList:true,characterData:true,subtree:true});
  }

  // Compact header: the ayah jump and the tradition note open on demand.
  readerUI('readerJumpToggle').onclick=()=>{
    const box=readerUI('readerJump'),open=box.hidden;
    box.hidden=!open;readerUI('readerJumpToggle').setAttribute('aria-expanded',String(open));
    if(open)readerUI('readerAyah').focus();
  };
  readerUI('readerInfoToggle').onclick=()=>{
    const open=!document.body.classList.contains('tradition-open');
    document.body.classList.toggle('tradition-open',open);
    readerUI('readerInfoToggle').setAttribute('aria-expanded',String(open));
  };

// Refit when webfonts finish and when either fixed toolbar changes height.
syncReaderChromeInsets();
if(document.fonts){
  document.fonts.ready.then(markShortMushafLines);
  document.fonts.addEventListener?.('loadingdone',markShortMushafLines);
}
if(typeof ResizeObserver==='function'){
  const chromeObserver=new ResizeObserver(syncReaderChromeInsets);
  for(const el of [document.getElementById('readerHeader'),document.getElementById('readerModeBar'),controlsEl])if(el)chromeObserver.observe(el);
  let lastReaderWidth=0;
  const fitObserver=new ResizeObserver(entries=>{
    const width=entries[0]?.contentRect.width||0;
    if(width!==lastReaderWidth){lastReaderWidth=width;requestAnimationFrame(markShortMushafLines);}
  });
  fitObserver.observe(mushafPagesEl);
}
// init — probe optional Al-Hadr pack, resume last read when possible
(async () => {
  const bootHint = document.getElementById('bootHint');
  try {
    const saved = readResumeState();
    if (saved && saved.reciter && RECITERS.some(r => r[0] === saved.reciter)) {
      RECITER_CONFIG = saved.reciter;
      if (reciterSelect) reciterSelect.value = RECITER_CONFIG;
      refreshReciterInfo();
    }
    if (pageRouteNumber && !['local_alhadr','local_para'].includes(RECITER_CONFIG)) {
      RECITER_CONFIG=LOCAL_RECITER_ID;
      if(reciterSelect)reciterSelect.value=RECITER_CONFIG;
      refreshReciterInfo();
    }
    await probeLocalAlhadr();
    applyLocalAlhadrAvailability();
    if (LOCAL_ALHADR_AVAILABLE && isLocalReciter()) {
      refreshSurahAvailability();
      refreshJuzSelect();
    } else {
      refreshSurahAvailability();
    }
    if (saved && saved.layout && LAYOUTS.some(([k]) => k === saved.layout)) {
      currentLayout = saved.layout;
      if (layoutSelect) layoutSelect.value = currentLayout;
    }
    const requested = location.hash.slice(1).split(':').map(Number);
    const requestedMeta = SURAH_INDEX.find(s=>s.num===requested[0]);
    if (pageRouteNumber) {
      await openMadaniPage(pageRouteNumber);
    } else if (requested.length===2 && requestedMeta && Number.isInteger(requested[1]) && requested[1]>=1 && requested[1]<=requestedMeta.ayahCount) {
      await readerNavigate(requested.join(':'),'saved');
    } else if (saved && saved.surah) {
      const resumeOpts = {
        continuePlayback: true,
        keepPlaying: false,
        resumeAt: Number.isFinite(+saved.time) && saved.time !== null ? +saved.time : null,
        resumeAudio: saved.audio || null,
        resumeSurah: saved.surah,
        resumeAyah: saved.ayah || 1,
      };
      const wantJuz = saved.browseMode === 'juz' && saved.juz != null && isLocalReciter() && LOCAL_ALHADR_AVAILABLE;
      if (wantJuz) await loadJuz(+saved.juz, resumeOpts);
      else await loadSurah(+saved.surah, resumeOpts);
      if (loadStatusEl && !loadStatusEl.classList.contains('error')) {
        loadStatusEl.textContent = 'Resumed ' + saved.surah + ':' + (saved.ayah || 1);
      }
    } else {
      await loadSurah(1);
    }
  } catch (err) {
    if (loadStatusEl) {
      loadStatusEl.textContent = err.message || String(err);
      loadStatusEl.classList.add('error');
    }
    if (bootHint) bootHint.textContent = 'Failed to load — ' + (err.message || err);
  } finally {
    if (bootHint) bootHint.classList.add('done');
    readerLastLocation='';readerSync(currentVerseIdx);readerNav();
  }
})();

// ===== Experience layer ==============================================================
// Built on the reader's own functions (jumpToVerse, seekVerseStart, goMushafPage, ...); the
// playback and highlighting code underneath is unchanged.

// Ayah number markers know their ayah; ones that play without word highlighting are muted.
function readerTagAyahMarker(el, v) {
  if (!el || !v) return;
  el.dataset.surah = v.surah; el.dataset.ayah = v.ayah;
  const untimed = !v.audio || v.alignmentVerified === false;
  el.classList.toggle('untimed', untimed);
  if (untimed) el.title = 'This ayah plays without word-by-word highlighting';
}

// --- repeat / loop range / sleep timer ----------------------------------------------
const xpState = {
  repeat: Number(localStorage.getItem('qusx-repeat') || 0),   // 0 off, n = play each ayah n times, -1 = forever
  range: null,                                                 // {surah, from, to}
  sleep: null,                                                 // 'surah' | {until, minutes}
  plays: 0, playsIdx: -1, sleepTimer: 0,
};
function xpToast(text, ms = 3500) {
  let t = document.getElementById('xpToast');
  if (!t) { t = document.createElement('div'); t.id = 'xpToast'; t.className = 'xp-toast'; t.setAttribute('role', 'status'); document.body.append(t); }
  t.textContent = text; t.hidden = false;
  clearTimeout(t._h); t._h = setTimeout(() => { t.hidden = true; }, ms);
}
// The rules run at the end of an ayah. The reader calls readerEndOfAyahHook when a clip ends or the
// clock passes the ayah's end; inside one continuous juz recording it may instead just move on to the
// next ayah by time, so a watcher applies the same rules on that natural hand-over.
let xpPrevIdx = -1, xpGuardUntil = 0;
setInterval(() => {
  if (audio.paused || pendingAudioSeek || readerLoading) { xpPrevIdx = currentVerseIdx; return; }
  const cur = currentVerseIdx;
  // act just before the current ayah ends, so the next ayah is not heard at all
  const v = VERSES[cur];
  if (v && !v.clipRelative && (xpState.repeat || xpState.range || xpState.sleep === 'surah') && Date.now() > xpGuardUntil
      && audio.currentTime * 1000 >= Number(v.source_offset_ms) + Number(v.duration_ms) - 90) {
    if (readerEndOfAyahHook(cur)) { xpGuardUntil = Date.now() + 400; xpPrevIdx = -1; return; }
    xpGuardUntil = Date.now() + 400;  // no rule applied: let playback carry on into the next ayah
  }
  if (cur === xpPrevIdx) return;
  const a = xpPrevIdx; xpPrevIdx = cur;
  if (a >= 0 && cur === a + 1 && Date.now() > xpGuardUntil && readerEndOfAyahHook(a)) xpGuardUntil = Date.now() + 400;
}, 60);
// One decision per ayah ending: the early check, the hand-over watcher and the reader's own hook can
// all ask about the same ending, and must get the same answer without counting the play twice.
// A play-through ends once; replaying the ayah (the clock jumping back) starts a new play-through.
let xpLastEnd = { idx: -1, pass: -1, decision: false }, xpPass = 0, xpLastClock = 0;
setInterval(() => { if (audio.currentTime + 0.3 < xpLastClock) xpPass++; xpLastClock = audio.currentTime; }, 40);
function readerEndOfAyahHook(idx) {
  if (audio.currentTime + 0.3 < xpLastClock) { xpPass++; xpLastClock = audio.currentTime; }
  if (xpLastEnd.idx === idx && xpLastEnd.pass === xpPass) return xpLastEnd.decision;
  const decision = xpDecideEndOfAyah(idx);
  xpLastEnd = { idx, pass: xpPass, decision };
  return decision;
}
function xpDecideEndOfAyah(idx) {
  const v = VERSES[idx];
  if (!v) return false;
  if (xpState.playsIdx !== idx) { xpState.playsIdx = idx; xpState.plays = 0; }
  xpState.plays++;
  // repeat this ayah
  if (xpState.repeat === -1 || (xpState.repeat > 1 && xpState.plays < xpState.repeat)) {
    seekVerseStart(idx, true); return true;
  }
  xpState.plays = 0; xpState.playsIdx = -1;
  // loop a range: after its last ayah, go back to its first
  const r = xpState.range;
  if (r && v.surah === r.surah && v.ayah >= r.to) {
    const start = findVerseIdx(r.surah, r.from);
    if (start >= 0) { seekVerseStart(start, true); return true; }
  }
  // sleep at the end of the surah
  if (xpState.sleep === 'surah') {
    const next = VERSES[idx + 1];
    if (!next || next.surah !== v.surah) { audio.pause(); xpSetSleep(null); xpToast('Stopped at the end of the surah'); return true; }
  }
  return false;
}
function xpSetSleep(mode) {
  clearTimeout(xpState.sleepTimer); xpState.sleep = null;
  if (mode === 'surah') xpState.sleep = 'surah';
  else if (Number(mode) > 0) {
    const minutes = Number(mode);
    xpState.sleep = { until: Date.now() + minutes * 60000, minutes };
    xpState.sleepTimer = setTimeout(() => { audio.pause(); xpSetSleep(null); xpToast('Sleep timer: recitation stopped'); }, minutes * 60000);
  }
  if (typeof xpRenderMenu === 'function') xpRenderMenu();
}

// --- player menu (repeat, loop, sleep) ------------------------------------------------
const xpMenuBtn = document.createElement('button');
xpMenuBtn.id = 'xpMenuBtn'; xpMenuBtn.type = 'button'; xpMenuBtn.title = 'Playback options';
xpMenuBtn.setAttribute('aria-label', 'Playback options'); xpMenuBtn.textContent = '🔁';
document.querySelector('.hadhr-actions').append(xpMenuBtn);
const xpMenu = document.createElement('div');
xpMenu.className = 'xp-menu'; xpMenu.id = 'xpMenu'; xpMenu.hidden = true;
xpMenu.setAttribute('role', 'dialog'); xpMenu.setAttribute('aria-label', 'Playback options');
xpMenu.innerHTML =
  '<h3>Repeat each ayah</h3><div class="xp-chips" data-k="repeat">' +
    '<button data-v="0">Off</button><button data-v="2">2×</button><button data-v="3">3×</button><button data-v="5">5×</button><button data-v="-1">∞</button></div>' +
  '<h3>Loop ayahs</h3><div class="xp-range">' +
    '<label>from <input type="number" id="xpFrom" min="1"></label><label>to <input type="number" id="xpTo" min="1"></label>' +
    '<button class="xp-row-btn" id="xpLoopBtn">Loop</button></div>' +
  '<h3>Sleep timer</h3><div class="xp-chips" data-k="sleep">' +
    '<button data-v="">Off</button><button data-v="surah">End of surah</button><button data-v="15">15 min</button><button data-v="30">30 min</button><button data-v="60">60 min</button></div>' +
  '<div class="xp-status" id="xpStatus"></div>';
const xpSpeed=document.createElement('label');
xpSpeed.className='xp-speed'; xpSpeed.append('Playback speed',document.getElementById('speedSelect'));
xpMenu.prepend(xpSpeed);
document.body.append(xpMenu);
const ayahActions=document.createElement('div');
ayahActions.className='hadhr-ayah-actions';
for(const [button,label] of [[prevAyahBtn,'Previous ayah'],[nextAyahBtn,'Next ayah']]){
  button.textContent=label;
  button.classList.remove('transport-btn');
  ayahActions.append(button);
}
xpMenu.insertBefore(ayahActions,xpSpeed.nextSibling);
const playerSpeedButton=document.getElementById('playerSpeedBtn');
function syncHadhrPlayerSpeed(){
  const label=String(audio.playbackRate)+'×';
  playerSpeedButton.textContent=label;
  playerSpeedButton.setAttribute('aria-label','Playback speed '+label);
}
syncHadhrPlayerSpeed();
audio.addEventListener('ratechange',syncHadhrPlayerSpeed);
playerSpeedButton.addEventListener('click',e=>{
  e.stopPropagation();
  if(xpMenu.hidden)xpMenuBtn.click();
  document.getElementById('speedSelect').focus({preventScroll:true});
});

function xpRenderMenu() {
  for (const b of xpMenu.querySelectorAll('[data-k="repeat"] button')) b.setAttribute('aria-pressed', String(Number(b.dataset.v) === xpState.repeat));
  for (const b of xpMenu.querySelectorAll('[data-k="sleep"] button')) {
    const v = b.dataset.v;
    const on = v === '' ? !xpState.sleep : v === 'surah' ? xpState.sleep === 'surah' : !!(xpState.sleep && xpState.sleep.minutes === Number(v));
    b.setAttribute('aria-pressed', String(on));
  }
  const r = xpState.range, parts = [];
  if (xpState.repeat) parts.push('Repeat ' + (xpState.repeat === -1 ? 'forever' : xpState.repeat + '×'));
  if (r) parts.push('Looping ' + r.surah + ':' + r.from + '–' + r.to);
  if (xpState.sleep === 'surah') parts.push('Stops at end of surah');
  else if (xpState.sleep) parts.push('Stops in ' + Math.max(1, Math.round((xpState.sleep.until - Date.now()) / 60000)) + ' min');
  document.getElementById('xpStatus').textContent = parts.join(' · ');
  document.getElementById('xpLoopBtn').textContent = xpState.range ? 'Stop loop' : 'Loop';
  xpMenuBtn.classList.toggle('active', !!(xpState.repeat || r || xpState.sleep));
}
xpMenu.addEventListener('click', e => {
  const b = e.target.closest('.xp-chips button'); if (!b) return;
  const k = b.parentElement.dataset.k;
  if (k === 'repeat') { xpState.repeat = Number(b.dataset.v); localStorage.setItem('qusx-repeat', String(xpState.repeat)); xpState.plays = 0; }
  if (k === 'sleep') xpSetSleep(b.dataset.v === '' ? null : b.dataset.v === 'surah' ? 'surah' : Number(b.dataset.v));
  xpRenderMenu();
});
document.getElementById('xpLoopBtn').addEventListener('click', () => {
  if (xpState.range) { xpState.range = null; xpRenderMenu(); return; }
  const v = VERSES[currentVerseIdx]; if (!v) return;
  const count = (SURAH_INDEX.find(s => s.num === v.surah) || {}).ayahCount || 286;
  let from = Number(document.getElementById('xpFrom').value) || v.ayah;
  let to = Number(document.getElementById('xpTo').value) || from;
  from = Math.min(Math.max(1, from), count); to = Math.min(Math.max(from, to), count);
  xpState.range = { surah: v.surah, from, to };
  xpRenderMenu();
  if (v.ayah < from || v.ayah > to) { const i = findVerseIdx(v.surah, from); if (i >= 0) seekVerseStart(i, true); }
});
xpMenuBtn.addEventListener('click', e => {
  e.stopPropagation();
  const open = xpMenu.hidden;
  if (open) {
    const v = VERSES[currentVerseIdx];
    if (v) { document.getElementById('xpFrom').value = xpState.range ? xpState.range.from : v.ayah; document.getElementById('xpTo').value = xpState.range ? xpState.range.to : v.ayah; }
    xpRenderMenu();
  }
  xpMenu.hidden = !open;
});
document.addEventListener('click', e => { if (!xpMenu.hidden && !xpMenu.contains(e.target) && e.target !== xpMenuBtn) xpMenu.hidden = true; });
xpRenderMenu();

// --- loading spinner and next-recording preload ------------------------------------
const xpPreloaded = new Set(); let xpPreloadAudio = null;
setInterval(() => {
  const loading = (!!pendingAudioSeek && pendingAudioSeek.autoplay) || (!audio.paused && audio.readyState < 3);
  playBtn.classList.toggle('is-loading', !!loading);
  // warm the next juz/para recording near the end of the current one, so the hand-over starts at once
  if (isLocalReciter() && LOCAL_MANIFEST && !audio.paused && audio.duration > 0 && audio.currentTime / audio.duration > 0.85) {
    const cur = VERSES[currentVerseIdx], tracks = LOCAL_MANIFEST.tracks || [];
    const juz = cur ? Number(cur.localJuz != null ? cur.localJuz : cur.juz) : NaN;
    const i = tracks.findIndex(t => Number(t.juz) === juz);
    const next = i >= 0 ? tracks[i + 1] : null;
    if (next && next.audio && !xpPreloaded.has(next.audio)) {
      xpPreloaded.add(next.audio);
      xpPreloadAudio = new Audio(); xpPreloadAudio.preload = 'auto'; xpPreloadAudio.muted = true; xpPreloadAudio.src = next.audio;
    }
  }
}, 250);

// --- audio errors: say what happened and offer something to do ---------------------
const xpHelp = document.createElement('div');
xpHelp.className = 'xp-help'; xpHelp.hidden = true;
loadStatusEl.after(xpHelp);
function xpOtherReciter() {
  return RECITERS.find(r => String(r[0]).startsWith('local_') && r[0] !== RECITER_CONFIG)
      || RECITERS.find(r => !String(r[0]).startsWith('local_'));
}
new MutationObserver(() => {
  const err = loadStatusEl.classList.contains('error') && /audio|recording|recitation|seek/i.test(loadStatusEl.textContent);
  if (!err) { xpHelp.hidden = true; return; }
  if (!xpHelp.hidden) return;
  const other = xpOtherReciter();
  xpHelp.replaceChildren();
  const retry = document.createElement('button'); retry.className = 'xp-row-btn'; retry.textContent = 'Try again';
  retry.onclick = () => { loadStatusEl.classList.remove('error'); loadStatusEl.textContent = ''; xpHelp.hidden = true; jumpToVerse(Math.max(0, currentVerseIdx), true); };
  xpHelp.append(retry);
  if (other) {
    const sw = document.createElement('button'); sw.className = 'xp-row-btn'; sw.textContent = 'Listen to ' + other[1] + ' instead';
    sw.onclick = () => { xpHelp.hidden = true; loadStatusEl.classList.remove('error'); reciterSelect.value = other[0]; reciterSelect.dispatchEvent(new Event('change')); };
    xpHelp.append(sw);
  }
  xpHelp.hidden = false;
}).observe(loadStatusEl, { childList: true, characterData: true, subtree: true, attributes: true, attributeFilter: ['class'] });

// --- continue card -------------------------------------------------------------------
(function () {
  const card = document.createElement('div');
  card.className = 'xp-card'; card.id = 'xpContinue'; card.hidden = true; card.setAttribute('role', 'status');
  document.body.append(card);
  let shown = false;
  new MutationObserver(() => {
    const m = /^Resumed (\d+):(\d+)/.exec(loadStatusEl.textContent || '');
    if (!m || shown) return;
    shown = true;
    const s = SURAH_INDEX.find(x => x.num === Number(m[1]));
    const rec = (RECITERS.find(r => r[0] === RECITER_CONFIG) || ['', ''])[1];
    const label = document.createElement('span');
    label.append('Continue ');
    const strong = document.createElement('strong'); strong.textContent = (s ? s.name : 'Surah') + ' ' + m[1] + ':' + m[2];
    label.append(strong, rec ? ' · ' + rec : '');
    const go = document.createElement('button'); go.className = 'xp-go'; go.textContent = '▶'; go.setAttribute('aria-label', 'Continue listening');
    go.onclick = () => { card.hidden = true; if (audio.paused) playBtn.click(); };
    const x = document.createElement('button'); x.className = 'xp-x'; x.textContent = '✕'; x.setAttribute('aria-label', 'Dismiss');
    x.onclick = () => { card.hidden = true; };
    card.replaceChildren(label, go, x); card.hidden = false;
    setTimeout(() => { card.hidden = true; }, 12000);
    audio.addEventListener('play', () => { card.hidden = true; }, { once: true });
  }).observe(loadStatusEl, { childList: true, characterData: true, subtree: true });
})();

// --- one-time hint: tap a word to play from it --------------------------------------
audio.addEventListener('playing', () => {
  if (localStorage.getItem('qusx-hint-tapword') || document.body.classList.contains('reader-translation')) return;
  localStorage.setItem('qusx-hint-tapword', '1');
  setTimeout(() => xpToast('Tip: tap any word to recite from there', 5000), 1500);
});

// --- page arrows and swipe (mushaf page-by-page view) --------------------------------
const xpNextPage = document.createElement('button'), xpPrevPage = document.createElement('button');
xpNextPage.className = 'page-float next'; xpNextPage.type = 'button'; xpNextPage.textContent = '‹'; xpNextPage.setAttribute('aria-label', 'Next page');
xpPrevPage.className = 'page-float prev'; xpPrevPage.type = 'button'; xpPrevPage.textContent = '›'; xpPrevPage.setAttribute('aria-label', 'Previous page');
document.body.append(xpNextPage, xpPrevPage);
xpNextPage.onclick = () => goMushafPage(1);
xpPrevPage.onclick = () => goMushafPage(-1);
function xpSyncPaging() {
  const on = pageViewMode === 'page' && mushafPageCount > 0 && !document.body.classList.contains('reader-translation') && !document.body.classList.contains('immersive');
  document.body.classList.toggle('xp-paging', on);
  if (!on) return;
  xpPrevPage.disabled = currentPageIdx <= 0 && !(isLocalReciter() || currentSurah > 1);
  const left = mushafPagesEl.getBoundingClientRect().left;
  document.documentElement.style.setProperty('--xp-content-left', Math.max(60, left) + 'px');
}
setInterval(xpSyncPaging, 400); window.addEventListener('resize', xpSyncPaging);
(function () {  // swipe anywhere on the reading area: finger moving right = next page (Arabic mushaf pages turn that way)
  let x0 = 0, y0 = 0, t0 = 0, active = false;
  const chrome = '#readerHeader, #readerModeBar, .controls, #readerSidebar, .xp-menu, .xp-card, .word-inspector, .page-float, .xp-immersive-bar, input, select, button';
  document.addEventListener('touchstart', e => {
    if (e.touches.length !== 1 || pageViewMode !== 'page' || document.body.classList.contains('reader-translation')
        || (e.target.closest && e.target.closest(chrome))) { active = false; return; }
    active = true; x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; t0 = Date.now();
  }, { passive: true });
  let x1 = 0, y1 = 0;
  document.addEventListener('touchmove', e => { if (active && e.touches[0]) { x1 = e.touches[0].clientX; y1 = e.touches[0].clientY; } }, { passive: true });
  const finish = (x, y) => {
    if (!active) return; active = false;
    const dx = x - x0, dy = y - y0;
    if (Date.now() - t0 > 1000 || Math.abs(dx) < 60 || Math.abs(dx) < Math.abs(dy) * 1.5) return;
    goMushafPage(dx > 0 ? 1 : -1);
  };
  document.addEventListener('touchstart', e => { if (e.touches[0]) { x1 = e.touches[0].clientX; y1 = e.touches[0].clientY; } }, { passive: true });
  document.addEventListener('touchend', e => { const t = e.changedTouches[0]; finish(t ? t.clientX : x1, t ? t.clientY : y1); }, { passive: true });
  document.addEventListener('touchcancel', () => finish(x1, y1), { passive: true });  // browser took over the gesture
})();
document.addEventListener('keydown', e => {
  if (browseDialog.open || (e.target.closest && e.target.closest('input, select, textarea')) || e.altKey || e.ctrlKey || e.metaKey) return;
  if (e.key === 'Escape' && document.body.classList.contains('immersive')) xpSetImmersive(false);
  if (pageViewMode !== 'page' || document.body.classList.contains('reader-translation')) return;
  if (e.key === 'ArrowLeft') { goMushafPage(1); e.preventDefault(); }
  if (e.key === 'ArrowRight') { goMushafPage(-1); e.preventDefault(); }
});

// --- declutter: verse actions join the view row; theme moves into settings -----------
(function () {
  const actions = document.querySelector('#readerHeading .reader-actions');
  const bar = document.getElementById('readerModeBar');
  const study=document.getElementById('readerStudyTools');
  const views=document.getElementById('viewSwitch'), tools=bar?.querySelector('.reader-mode-tools');
  if(study){
    if(views)study.append(views);
    if(tools)study.append(tools);
    if(actions)study.append(actions);
  }
  const theme = document.getElementById('themeToggle'), panel = document.getElementById('chromeMore');
  if (theme && panel) {
    const row = document.createElement('div'); row.className = 'chrome-more-row';
    const label = document.createElement('label'); label.textContent = 'Theme'; label.htmlFor = 'themeToggle';
    row.append(label, theme);
    const first = panel.querySelector('.chrome-more-row');
    if (first) first.after(row); else panel.append(row);
  }
})();

// --- full-screen reading --------------------------------------------------------------
const xpBar = document.createElement('div'); xpBar.className = 'xp-immersive-bar';
const xpBarPlay = document.createElement('button'); xpBarPlay.setAttribute('aria-label', 'Play or pause');
const xpBarExit = document.createElement('button'); xpBarExit.textContent = '✕'; xpBarExit.setAttribute('aria-label', 'Exit full-screen reading');
xpBar.append(xpBarPlay, xpBarExit); document.body.append(xpBar);
const xpSyncBarPlay = () => { xpBarPlay.textContent = audio.paused ? '▶' : '❚❚'; };
audio.addEventListener('play', xpSyncBarPlay); audio.addEventListener('pause', xpSyncBarPlay); xpSyncBarPlay();
xpBarPlay.onclick = () => playBtn.click();
function xpSetImmersive(on) {
  document.body.classList.toggle('immersive', on);
  try {
    if (on && document.documentElement.requestFullscreen && !document.fullscreenElement) document.documentElement.requestFullscreen().catch(() => {});
    if (!on && document.fullscreenElement) document.exitFullscreen().catch(() => {});
  } catch (_) {}
  xpSyncPaging();
}
document.getElementById('xpImmersiveBtn').onclick = () => {if(!chromeMoreEl.hidden)chromeMoreBtn.click();xpSetImmersive(true);};
xpBarExit.onclick = () => xpSetImmersive(false);
document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement && document.body.classList.contains('immersive')) xpSetImmersive(false); });

// --- lock-screen / notification controls (Media Session) -----------------------------
if ('mediaSession' in navigator) {
  const ms = navigator.mediaSession;
  const safe = (a, f) => { try { ms.setActionHandler(a, f); } catch (_) {} };
  safe('play', () => { if (audio.paused) playBtn.click(); });
  safe('pause', () => audio.pause());
  safe('previoustrack', () => prevAyahBtn.click());
  safe('nexttrack', () => nextAyahBtn.click());
  let last = '';
  setInterval(() => {
    const v = VERSES[currentVerseIdx]; if (!v) return;
    const key = RECITER_CONFIG + v.surah + ':' + v.ayah;
    if (key === last) return; last = key;
    const s = SURAH_INDEX.find(x => x.num === v.surah);
    const rec = (RECITERS.find(r => r[0] === RECITER_CONFIG) || ['', ''])[1];
    try {
      ms.metadata = new MediaMetadata({ title: (s ? s.name + ' · ' : '') + v.surah + ':' + v.ayah, artist: rec, album: s ? s.nameArabic : 'Quran',
        artwork: [{ src: 'icon-192.png', sizes: '192x192', type: 'image/png' }, { src: 'icon-512.png', sizes: '512x512', type: 'image/png' }] });
    } catch (_) {}
  }, 1000);
  audio.addEventListener('play', () => { ms.playbackState = 'playing'; });
  audio.addEventListener('pause', () => { ms.playbackState = 'paused'; });
}

// --- installable app (offline shell) --------------------------------------------------
if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1')) {
  window.addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}));
}
__HADHR_TRACKER_JS__
__HADHR_ALBUM_JS__
</script>
</body>
</html>
"""

html = html.replace('__HADHR_TRACKER_CSS__', open(os.path.join(_DIR, 'hadhr_tracker.css'), encoding='utf-8').read())
html = html.replace('__HADHR_SHELL_CSS__', open(os.path.join(_DIR, 'hadhr_shell.css'), encoding='utf-8').read())
html = html.replace('__HADHR_TRACKER_JS__', open(os.path.join(_DIR, 'hadhr_tracker.js'), encoding='utf-8').read())
html = html.replace('__HADHR_ALBUM_JS__', open(os.path.join(_DIR, 'hadhr_album.js'), encoding='utf-8').read())
html = html.replace('__SURAH_INDEX_JSON__', surah_index_json)
html = html.replace('__MADANI_PAGE_INDEX_JSON__', open(os.path.join(_DIR, 'madani_page_index.json'), encoding='utf-8').read().strip())
html = html.replace('__MADANI_JUZ_INDEX_JSON__', open(os.path.join(_DIR, 'madani_juz_index.json'), encoding='utf-8').read().strip())
html = html.replace('__GLYPH_V2_JSON__', glyph_v2_json)
html = html.replace('__GLYPH_V1_JSON__', glyph_v1_json)
html = html.replace('__RECITERS_JSON__', reciters_json)
html = html.replace('__TRADITION_DIFFS_JSON__', tradition_diffs_json)
with open(os.path.join(_DIR, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(html)
print('written', len(html), 'bytes')

import html
import re
from pathlib import Path

ROOT = Path("/Users/kritikkhodiyar/Documents/E-book")
STORY_PATH = ROOT / "story.md"
HTML_PATH = ROOT / "ebook.html"

CHAPTER_IMAGES = {
    1: "images/chapter1.jpg",
    2: "images/chapter2.jpg",
    3: "images/chapter3.jpg",
    4: "images/chapter4.jpg",
    5: "images/chapter5.jpg",
    6: "images/chapter6.jpg",
    7: "images/chapter7.jpg",
    8: "images/chapter8.jpg",
    9: "images/chapter9.jpg",
    10: "images/chapter10.jpg",
}

ACT_LABELS = {
    1: "Act I · The Gilded Cage",
    2: "Act I · The Gilded Cage",
    3: "Act I · The Gilded Cage",
    4: "Act II · Closer Than Breath",
    5: "Act II · Closer Than Breath",
    6: "Act II · Closer Than Breath",
    7: "Act III · Shadows at the Gate",
    8: "Act III · Shadows at the Gate",
    9: "Act IV · Chosen by the Moon",
    10: "Act IV · Chosen by the Moon",
}

CHAPTER_QUOTES = {
    1: "“No one ever asked whether the woman beneath the gold was cold.”",
    2: "“I came looking for peace—and found something far more dangerous.”",
    3: "“A heartbeat of skin against skin. The gold around her wrist suddenly felt alive.”",
    4: "“Tell me to step back, Meher, and I will.” — “And if I don’t?”",
    5: "“There are no historians here, Yuvraj. No witnesses.”",
    6: "“Keep it because wherever I go, there is no part of my loyalty that doesn’t belong to you first.”",
    7: "“A queen may afford a lover. She can never afford a weakness.”",
    8: "“She burst out into the marble corridor barefoot—her anklets ringing frantically against the stone.”",
    9: "“I just came to say—don’t leave.” — “I never packed my heart.”",
    10: "“The crown had taught her how to rule the kingdom; the moonlight taught her how to belong to herself—and to him.”",
}

def format_inline(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*(.+?)\*", r"<em>\1</em>", escaped)
    return escaped

def parse_chapters(md_text: str):
    chapters = []
    parts = re.split(r"(?m)^## Chapter (\d+):\s*(.+?)\s*$", md_text)
    for i in range(1, len(parts), 3):
        num = int(parts[i])
        title = parts[i + 1].strip()
        body = parts[i + 2].strip()
        body = re.sub(r"\n---\s*$", "", body).strip()
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip() and p.strip() != "---"]
        chapters.append((num, title, paragraphs))
    return chapters

def est_lines(text: str, chars_per_line: int = 62) -> int:
    return max(1, (len(text) + chars_per_line - 1) // chars_per_line)

def paginate_chapter(paragraphs, opener_budget=34, cont_budget=40):
    """Split paragraphs into pages using conservative line budgets so nothing ever clips."""
    pages = []
    current = []
    used = 0
    is_opener = True

    for idx, p in enumerate(paragraphs):
        # Account for paragraph margin (~0.5 line) and slightly taller drop-cap first para
        needed = est_lines(p, chars_per_line=60) + (1 if idx == 0 else 0)
        budget = opener_budget if is_opener else cont_budget
        # Add paragraph gap
        gap = 1 if current else 0

        if current and (used + gap + needed > budget):
            pages.append(current)
            current = [(idx, p)]
            used = needed
            is_opener = False
        else:
            current.append((idx, p))
            used += gap + needed

    if current:
        pages.append(current)
    return pages

def build_html():
    md_text = STORY_PATH.read_text(encoding="utf-8")
    chapters = parse_chapters(md_text)

    # First pass: compute exact starting page numbers so Table of Contents is 100% accurate
    # Page 1: Front Cover
    # Page 2: Table of Contents
    # Page 3: Epigraph & Featured Characters
    # Each Chapter starts on Page N with:
    #   1) Whole-Page Centered Calligraphy Chapter Title Page
    #   2) Whole-Page Full-Bleed Chapter Illustration
    #   3) Chapter Story Content (1+ pages)
    page_cursor = 4
    chapter_page_map = {}
    chapter_chunks = {}

    for num, title, paragraphs in chapters:
        chunks = paginate_chapter(paragraphs, opener_budget=35, cont_budget=37)
        chapter_chunks[num] = chunks
        chapter_page_map[num] = page_cursor  # Chapter Title Page
        page_cursor += 2 + len(chunks)       # 1 title page + 1 image page + N content pages

    toc_items = "\n".join(
        f'<div class="toc-row">'
        f'<span class="toc-num">{"Epilogue" if n == 10 else f"Ch. {n}"}</span>'
        f'<span class="toc-title">{html.escape(t.replace("Epilogue — ", ""))}</span>'
        f'<span class="toc-dots"></span>'
        f'<span class="toc-pg">{chapter_page_map[n]}</span>'
        f'</div>'
        for n, t, _ in chapters
    )

    pages = []

    # PAGE 1 — FRONT COVER (6in x 9in Portrait Book Size)
    pages.append("""
    <section class="page cover-page">
      <div class="full-img-wrap">
        <img src="images/bonus_cover_alt.jpg" class="cover-img" alt="Under the Silver Moon Cover" />
        <div class="cover-overlay"></div>
      </div>
      <div class="book-frame">
        <div class="cover-top">A Royal Palace Romance</div>
        <div class="cover-bottom">
          <div class="ornament">✦ ── ❖ ── ✦</div>
          <h1>Under the<br/>Silver Moon</h1>
          <p class="cover-subtitle">A Story of Duty, Desire &amp; Moonlit Secrets</p>
          <div class="cover-meta">Illustrated Edition</div>
        </div>
      </div>
    </section>
    """)

    # PAGE 2 — TABLE OF CONTENTS (Left / Verso, 6in x 9in Portrait)
    pages.append(f"""
    <section class="page toc-page">
      <div class="full-img-wrap">
        <img src="images/toc_bg.png" class="toc-img" alt="Table of Contents Background" />
        <div class="toc-overlay"></div>
      </div>
      <div class="book-frame toc-frame-inner">
        <div class="toc-head">
          <span class="kicker">Contents</span>
          <h2>Chapters</h2>
          <div class="ornament-gold left">─── ✦ ───</div>
        </div>
        <div class="toc-list">
          {toc_items}
        </div>
        <div class="toc-footer-note">Under the Silver Moon · First Illustrated Edition</div>
      </div>
    </section>
    """)

    # PAGE 3 — EPIGRAPH & CHARACTERS (Right / Recto, 6in x 9in Portrait)
    pages.append("""
    <section class="page intro-page">
      <div class="intro-inner">
        <div class="intro-ornament">✦ ─── ❖ ─── ✦</div>
        <p class="epigraph-text">
          “The palace of Chandragarh did not sleep so much as it held its breath—waiting for the woman beneath the gold crown to discover what her heart kept hidden from the court.”
        </p>
        <div class="ornament-gold">── ✦ ──</div>
        <div class="cast-block">
          <p class="cast-title">Featured Characters</p>
          <div class="cast-entry"><strong>Maharani Meher</strong><span>Sovereign of Chandragarh</span></div>
          <div class="cast-entry"><strong>Yuvraj Devraj</strong><span>Envoy of the Southern Court</span></div>
          <div class="cast-entry"><strong>Rajmata Vasudha</strong><span>The Watchful Grandmother</span></div>
          <div class="cast-entry"><strong>Chitra</strong><span>Confidante &amp; Lady-in-Waiting</span></div>
          <div class="cast-entry"><strong>Senapati Vikram</strong><span>Commander of the Garrison</span></div>
        </div>
        <div class="intro-footer">Chandragarh · Illustrated Royal Romance</div>
      </div>
    </section>
    """)

    # CHAPTERS: Sequence per chapter:
    #   1. Whole-page Centered Calligraphy Chapter Title Page
    #   2. Whole-page Full-bleed Illustration
    #   3. Story Content Pages
    running_page_no = 4
    for num, title, _ in chapters:
        img_src = CHAPTER_IMAGES[num]
        display_num = "Epilogue" if num == 10 else f"Chapter {num}"
        display_title = title.replace("Epilogue — ", "")
        act_label = ACT_LABELS[num]
        chunks = chapter_chunks[num]

        # 1) WHOLE-PAGE CENTERED CALLIGRAPHY CHAPTER TITLE PAGE
        pages.append(f"""
        <section class="page ch-title-page">
          <div class="ch-title-frame">
            <div class="ch-title-top">{html.escape(act_label)}</div>
            <div class="ch-title-center">
              <div class="ornament-gold">✦ ── ❖ ── ✦</div>
              <span class="ch-title-num">{html.escape(display_num)}</span>
              <h2 class="calligraphy-title">{html.escape(display_title)}</h2>
              <div class="ornament-gold">── ✦ ──</div>
              <p class="ch-title-quote">{html.escape(CHAPTER_QUOTES[num])}</p>
            </div>
            <div class="ch-title-footer">
              <span>Under the Silver Moon</span>
              <span>{running_page_no}</span>
            </div>
          </div>
        </section>
        """)
        running_page_no += 1

        # 2) WHOLE-PAGE FULL-BLEED CHAPTER ILLUSTRATION
        pages.append(f"""
        <section class="page image-page">
          <img src="{img_src}" alt="{html.escape(display_title)}" />
          <div class="img-bottom-fade"></div>
          <div class="img-caption">
            <span class="cap-num">{html.escape(display_num)}</span>
            <span class="cap-title">{html.escape(display_title)}</span>
          </div>
        </section>
        """)
        running_page_no += 1

        # 3) CHAPTER CONTENT PAGES
        for c_idx, chunk in enumerate(chunks):
            para_html_parts = []
            for p_idx, p_text in chunk:
                cls = "first-para" if p_idx == 0 else ""
                if num == 10 and p_idx == len(chapters[-1][2]) - 1:
                    cls = "closing-line"
                para_html_parts.append(f'<p class="{cls}">{format_inline(p_text)}</p>')

            header_html = f"""
            <div class="running-head">
              <span>{html.escape(display_num)} · {html.escape(display_title)}</span>
            </div>
            """
            end_mark = '<div class="chapter-end-mark">── ✦ ──</div>' if c_idx == len(chunks) - 1 else ""

            pages.append(f"""
            <section class="page text-page">
              {header_html}
              <div class="prose">
                {"".join(para_html_parts)}
                {end_mark}
              </div>
              <div class="page-footer">
                <span>Under the Silver Moon</span>
                <span>{running_page_no}</span>
              </div>
            </section>
            """)
            running_page_no += 1

    # FINAL PAGE — BACK COVER (6in x 9in Portrait Book Size)
    pages.append("""
    <section class="page back-page">
      <div class="full-img-wrap">
        <img src="images/back_cover.png" class="back-img" alt="Under the Silver Moon Back Cover" />
        <div class="back-overlay"></div>
      </div>
      <div class="book-frame back-frame-inner">
        <div class="back-top-ornament">✦ ── ❖ ── ✦</div>
        <div class="back-center">
          <p class="back-quote">
            “The crown had taught her how to rule the kingdom; the moonlight taught her how to belong to herself—and to him.”
          </p>
          <div class="ornament-gold">── ✦ ──</div>
          <p class="back-blurb">
            Beneath the silver moon of Chandragarh, a guarded queen discovers that the most dangerous treaty of all is the one written between two hearts.
          </p>
        </div>
        <div class="back-bottom">
          <p class="back-fin">THE END</p>
          <p class="back-credit">Under the Silver Moon · Illustrated Royal Romance</p>
        </div>
      </div>
    </section>
    """)

    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>Under the Silver Moon — Illustrated Ebook</title>
<style>
  @page {{
    size: 6in 9in;
    margin: 0;
  }}

  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}

  body {{
    font-family: Georgia, "Palatino Linotype", "Book Antiqua", serif;
    background: #140b12;
    color: #2b1a1d;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}

  .page {{
    width: 6in;
    height: 9in;
    position: relative;
    overflow: hidden;
    page-break-after: always;
    break-after: page;
    background: #faf4ea;
  }}

  .full-img-wrap {{
    position: absolute;
    inset: 0;
    overflow: hidden;
  }}

  .book-frame {{
    position: absolute;
    inset: 0.42in;
    border: 1.1pt solid rgba(217, 180, 115, 0.72);
    padding: 0.5in 0.42in;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    z-index: 2;
  }}

  .ornament {{
    color: #e4c07a;
    letter-spacing: 0.22em;
    font-size: 9pt;
    margin-bottom: 0.14in;
  }}
  .ornament-gold {{
    color: #b88b4a;
    font-size: 8.5pt;
    letter-spacing: 0.2em;
    margin: 0.14in 0;
    text-align: center;
  }}
  .ornament-gold.left {{
    text-align: left;
    color: #d9b473;
    margin: 0.1in 0 0.22in;
  }}
  .ornament-gold.small {{
    text-align: left;
    font-size: 7.5pt;
    margin: 0.08in 0 0.14in;
  }}

  /* ---------- FRONT COVER ---------- */
  .cover-page {{
    background: #0d1020;
  }}
  .cover-img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: 62% 16%;
    transform: scale(1.03);
  }}
  .cover-overlay {{
    position: absolute;
    inset: 0;
    background: linear-gradient(
      to top,
      rgba(10, 8, 20, 0.92) 0%,
      rgba(10, 8, 20, 0.55) 36%,
      rgba(10, 8, 20, 0.12) 68%,
      rgba(10, 8, 20, 0.52) 100%
    );
  }}
  .cover-top {{
    text-align: center;
    font-size: 8pt;
    letter-spacing: 0.3em;
    text-transform: uppercase;
    color: #e8cc94;
    text-shadow: none;
  }}
  .cover-bottom {{
    text-align: center;
  }}
  .cover-page h1 {{
    font-size: 38pt;
    font-weight: normal;
    line-height: 1.04;
    color: #fdf7ec;
    text-shadow: none;
    margin-bottom: 0.14in;
  }}
  .cover-subtitle {{
    font-style: italic;
    font-size: 11.2pt;
    color: #f3e2c2;
    margin-bottom: 0.22in;
  }}
  .cover-meta {{
    font-size: 7.5pt;
    letter-spacing: 0.28em;
    text-transform: uppercase;
    color: #e4c07a;
  }}

  /* ---------- TABLE OF CONTENTS (PAGE 2) ---------- */
  .toc-page {{
    background: #0d1020;
  }}
  .toc-img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: 68% 18%;
    transform: scale(1.06);
  }}
  .toc-overlay {{
    position: absolute;
    inset: 0;
    background: linear-gradient(
      to bottom,
      rgba(11, 8, 20, 0.86) 0%,
      rgba(13, 9, 22, 0.78) 65%,
      rgba(10, 7, 16, 0.90) 100%
    );
  }}
  .toc-frame-inner {{
    justify-content: space-between;
  }}
  .kicker {{
    display: block;
    font-size: 7.5pt;
    letter-spacing: 0.3em;
    text-transform: uppercase;
    color: #e4c07a;
    margin-bottom: 0.06in;
  }}
  .toc-head h2 {{
    font-size: 27pt;
    font-weight: normal;
    color: #fdf7ec;
  }}
  .toc-list {{
    display: flex;
    flex-direction: column;
    gap: 0.17in;
    margin-bottom: auto;
    margin-top: 0.12in;
  }}
  .toc-row {{
    display: flex;
    align-items: baseline;
    font-size: 9.8pt;
    color: #fdf7ec;
    text-shadow: none;
  }}
  .toc-num {{
    color: #e4c07a;
    font-weight: bold;
    font-size: 7.4pt;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    min-width: 0.72in;
  }}
  .toc-title {{
    font-style: italic;
    white-space: nowrap;
  }}
  .toc-dots {{
    flex: 1;
    border-bottom: 0.7pt dotted rgba(217, 180, 115, 0.55);
    margin: 0 0.09in;
  }}
  .toc-pg {{
    font-size: 8.6pt;
    color: #e8cc94;
    font-variant-numeric: tabular-nums;
  }}
  .toc-footer-note {{
    text-align: center;
    font-size: 6.8pt;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: rgba(235, 214, 176, 0.72);
    border-top: 0.6pt solid rgba(217, 180, 115, 0.38);
    padding-top: 0.14in;
  }}

  /* ---------- EPIGRAPH & CAST (PAGE 3) ---------- */
  .intro-page {{
    background: #faf4ea;
    padding: 0.42in;
  }}
  .intro-inner {{
    width: 100%;
    height: 100%;
    border: 0.9pt solid rgba(184, 139, 74, 0.55);
    padding: 0.8in 0.55in 0.5in;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
  }}
  .intro-ornament {{
    color: #b88b4a;
    font-size: 9pt;
    letter-spacing: 0.24em;
    margin-bottom: 0.3in;
  }}
  .epigraph-text {{
    font-style: italic;
    font-size: 11.8pt;
    line-height: 1.72;
    color: #3f1822;
    margin-bottom: 0.2in;
  }}
  .cast-block {{
    margin-top: 0.3in;
    width: 100%;
  }}
  .cast-title {{
    font-size: 7.5pt;
    letter-spacing: 0.26em;
    text-transform: uppercase;
    color: #8f6532;
    margin-bottom: 0.18in;
  }}
  .cast-entry {{
    display: flex;
    flex-direction: column;
    margin-bottom: 0.14in;
  }}
  .cast-entry strong {{
    font-size: 9.8pt;
    color: #4f1221;
    font-weight: bold;
  }}
  .cast-entry span {{
    font-style: italic;
    font-size: 8.6pt;
    color: #6b4b42;
  }}
  .intro-footer {{
    margin-top: auto;
    font-size: 6.8pt;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: #9e7540;
  }}

  /* ---------- CHAPTER CALLIGRAPHY TITLE PAGE ---------- */
  .ch-title-page {{
    background: #faf4ea;
    padding: 0.42in;
  }}
  .ch-title-frame {{
    width: 100%;
    height: 100%;
    border: 1pt solid rgba(184, 139, 74, 0.62);
    padding: 0.36in 0.44in 0.28in;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    text-align: center;
    background: radial-gradient(circle at center, #fdf9f2 0%, #f6ecdc 100%);
  }}
  .ch-title-top {{
    font-size: 7pt;
    letter-spacing: 0.28em;
    text-transform: uppercase;
    color: #9e7540;
  }}
  .ch-title-center {{
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 0 0.1in;
  }}
  .ch-title-num {{
    display: block;
    font-size: 8.5pt;
    letter-spacing: 0.3em;
    text-transform: uppercase;
    color: #7c1f33;
    font-weight: bold;
    margin-top: 0.18in;
    margin-bottom: 0.16in;
  }}
  .calligraphy-title {{
    font-family: "Snell Roundhand", "Apple Chancery", "Zapfino", cursive;
    font-size: 34pt;
    font-weight: normal;
    line-height: 1.24;
    color: #4d101f;
    margin-bottom: 0.16in;
  }}
  .ch-title-quote {{
    font-style: italic;
    font-size: 10.2pt;
    line-height: 1.62;
    color: #5b3a3e;
    max-width: 3.9in;
    margin-top: 0.14in;
  }}
  .ch-title-footer {{
    border-top: 0.5pt solid rgba(184, 139, 74, 0.38);
    padding-top: 0.1in;
    display: flex;
    justify-content: space-between;
    font-size: 6.6pt;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #9b7748;
  }}

  /* ---------- FULL-BLEED IMAGE PAGES ---------- */
  .image-page {{
    background: #140b12;
  }}
  .image-page img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 16%;
    display: block;
  }}
  .img-bottom-fade {{
    position: absolute;
    inset: 0;
    background: linear-gradient(
      to top,
      rgba(14, 7, 12, 0.78) 0%,
      rgba(14, 7, 12, 0.0) 24%
    );
  }}
  .img-caption {{
    position: absolute;
    left: 0.42in;
    right: 0.42in;
    bottom: 0.3in;
    display: flex;
    flex-direction: column;
    gap: 0.03in;
  }}
  .cap-num {{
    font-size: 6.8pt;
    letter-spacing: 0.28em;
    text-transform: uppercase;
    color: #e4c07a;
  }}
  .cap-title {{
    font-style: italic;
    font-size: 11pt;
    color: #fdf7ec;
    text-shadow: none;
  }}

  /* ---------- TEXT PAGES ---------- */
  .text-page {{
    background: #faf4ea;
    padding: 0.6in 0.6in 0.48in 0.6in;
    display: flex;
    flex-direction: column;
  }}
  .chapter-head {{
    margin-bottom: 0.1in;
  }}
  .act-label {{
    display: block;
    font-size: 6.6pt;
    letter-spacing: 0.24em;
    text-transform: uppercase;
    color: #9e7540;
    margin-bottom: 0.06in;
  }}
  .chapter-kicker {{
    display: block;
    font-size: 7.8pt;
    letter-spacing: 0.26em;
    text-transform: uppercase;
    color: #7c1f33;
    font-weight: bold;
    margin-bottom: 0.04in;
  }}
  .chapter-head h2 {{
    font-size: 20pt;
    font-weight: normal;
    line-height: 1.16;
    color: #4d101f;
  }}
  .running-head {{
    font-size: 6.6pt;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: #9e7540;
    border-bottom: 0.5pt solid rgba(184, 139, 74, 0.32);
    padding-bottom: 0.08in;
    margin-bottom: 0.22in;
  }}
  .prose {{
    flex: 1;
    font-size: 9.2pt;
    line-height: 1.48;
    color: #2b1a1d;
    text-align: justify;
  }}
  .prose p {{
    margin-bottom: 0.11in;
  }}
  .first-para::first-letter {{
    float: left;
    font-size: 32pt;
    line-height: 0.84;
    padding-right: 0.08in;
    padding-top: 0.03in;
    color: #6b1427;
    font-weight: normal;
  }}
  .closing-line {{
    margin-top: 0.18in;
    font-style: italic;
    color: #5b1424;
    text-align: center;
    font-size: 9.8pt;
  }}
  .chapter-end-mark {{
    text-align: center;
    color: #b88b4a;
    font-size: 8pt;
    letter-spacing: 0.22em;
    margin-top: 0.2in;
  }}
  .page-footer {{
    margin-top: auto;
    padding-top: 0.1in;
    border-top: 0.5pt solid rgba(184, 139, 74, 0.35);
    display: flex;
    justify-content: space-between;
    font-size: 6.6pt;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #9b7748;
  }}

  /* ---------- INTERLUDE QUOTE PAGE ---------- */
  .interlude-page {{
    background: #f5ecde;
    padding: 0.6in 0.65in 0.48in;
    display: flex;
    flex-direction: column;
  }}
  .interlude-inner {{
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 0 0.2in;
  }}
  .interlude-quote {{
    font-style: italic;
    font-size: 13pt;
    line-height: 1.65;
    color: #4f1523;
    margin: 0.16in 0;
  }}
  .interlude-label {{
    font-size: 7pt;
    letter-spacing: 0.26em;
    text-transform: uppercase;
    color: #9e7540;
    margin-top: 0.08in;
  }}

  /* ---------- BACK COVER (6in x 9in Portrait Book Size) ---------- */
  .back-page {{
    background: #140a12;
    color: #f4e6cc;
    text-align: center;
  }}
  .back-img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 16%;
    transform: scale(1.04);
  }}
  .back-overlay {{
    position: absolute;
    inset: 0;
    background: radial-gradient(
      ellipse at center,
      rgba(16, 8, 16, 0.78) 0%,
      rgba(11, 7, 18, 0.90) 100%
    );
  }}
  .back-frame-inner {{
    align-items: center;
    text-align: center;
  }}
  .back-top-ornament {{
    color: #e4c07a;
    letter-spacing: 0.24em;
    font-size: 9pt;
  }}
  .back-center {{
    max-width: 4.3in;
  }}
  .back-quote {{
    font-style: italic;
    font-size: 14.5pt;
    line-height: 1.6;
    color: #fdf7ec;
    margin-bottom: 0.16in;
  }}
  .back-blurb {{
    font-size: 9.6pt;
    line-height: 1.65;
    color: #eadbc0;
    margin-top: 0.16in;
  }}
  .back-fin {{
    font-size: 9.5pt;
    letter-spacing: 0.34em;
    color: #e4c07a;
    margin-bottom: 0.1in;
  }}
  .back-credit {{
    font-size: 6.8pt;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: rgba(235, 214, 176, 0.7);
  }}
</style>
</head>
<body>
{"".join(pages)}
</body>
</html>
"""
    HTML_PATH.write_text(full_html, encoding="utf-8")
    print(f"Wrote {HTML_PATH} with {len(pages)} individual 6x9 book pages.")
    print("Chapter image pages:", chapter_page_map)

if __name__ == "__main__":
    build_html()

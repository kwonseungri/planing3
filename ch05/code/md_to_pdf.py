"""
implementation_plan.md → PDF 변환 스크립트
1) Markdown → 스타일 있는 HTML 변환
2) Chrome Headless --print-to-pdf 로 PDF 생성
"""

import subprocess, sys, re
from pathlib import Path

# ── 경로 ───────────────────────────────────────────────────────────
MD_FILE   = Path(r"C:\Users\kg2ps\.gemini\antigravity\brain\f2d15505-a7ca-4872-aeee-93f750cfd736\implementation_plan.md")
HTML_TMP  = Path(r"c:\planing\ch05\output\implementation_plan_tmp.html")
PDF_FILE  = Path(r"c:\planing\ch05\output\implementation_plan.pdf")
CHROME    = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

# ── Markdown → HTML (간단 파서) ─────────────────────────────────────
def md_to_html(md_text: str) -> str:
    lines   = md_text.split("\n")
    html    = []
    in_code = False
    in_table = False
    in_blockquote = False

    def escape(t):
        return t.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

    def inline(t):
        # bold+italic
        t = re.sub(r'\*\*\*(.+?)\*\*\*', r'<strong><em>\1</em></strong>', t)
        # bold
        t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
        # italic (backtick-safe)
        t = re.sub(r'(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)', r'<em>\1</em>', t)
        # inline code
        t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
        # arrows & special chars (keep as-is in HTML)
        return t

    i = 0
    while i < len(lines):
        raw = lines[i]
        line = raw.rstrip()

        # ── Code block ──
        if line.startswith("```"):
            if not in_code:
                in_code = True
                lang = line[3:].strip()
                html.append(f'<pre class="code-block"><code class="lang-{lang}">')
            else:
                in_code = False
                html.append("</code></pre>")
            i += 1
            continue

        if in_code:
            html.append(escape(line))
            i += 1
            continue

        # ── Table ──
        if "|" in line and line.strip().startswith("|"):
            if not in_table:
                in_table = True
                html.append('<table>')

            cells = [c.strip() for c in line.strip().strip("|").split("|")]

            # separator row (---|---|---)
            if all(re.match(r'^[-:]+$', c.replace(" ", "")) for c in cells):
                i += 1
                continue

            # header or body?
            tag = "th" if not any("<td>" in h for h in html[-5:]) else "td"
            # check: previous non-separator row is first row
            prev_html = "".join(html[-10:])
            if "<th>" in prev_html and tag == "th":
                tag = "td"

            row_html = "<tr>" + "".join(f"<{tag}>{inline(c)}</{tag}>" for c in cells) + "</tr>"
            html.append(row_html)
            i += 1
            continue
        else:
            if in_table:
                html.append("</table>")
                in_table = False

        # ── Blockquote ──
        if line.startswith(">"):
            content = line[1:].strip()
            # GitHub-style alerts
            alert_map = {
                "[!NOTE]":      ("alert-note",      "📝 참고"),
                "[!TIP]":       ("alert-tip",       "💡 팁"),
                "[!IMPORTANT]": ("alert-important", "⚠️ 중요"),
                "[!WARNING]":   ("alert-warning",   "⚠️ 경고"),
                "[!CAUTION]":   ("alert-caution",   "🚫 주의"),
            }
            matched = False
            for tag, (cls, label) in alert_map.items():
                if content.strip() == tag:
                    matched = True
                    html.append(f'<div class="alert {cls}"><span class="alert-label">{label}</span>')
                    # collect following bq lines
                    i += 1
                    while i < len(lines) and lines[i].startswith(">"):
                        html.append(f'<p>{inline(lines[i][1:].strip())}</p>')
                        i += 1
                    html.append('</div>')
                    break
            if matched:
                continue
            if not in_blockquote:
                in_blockquote = True
                html.append('<blockquote>')
            html.append(f'<p>{inline(content)}</p>')
            i += 1
            continue
        else:
            if in_blockquote:
                html.append('</blockquote>')
                in_blockquote = False

        # ── Headings ──
        m = re.match(r'^(#{1,6})\s+(.*)', line)
        if m:
            lvl = len(m.group(1))
            text = inline(m.group(2))
            html.append(f'<h{lvl}>{text}</h{lvl}>')
            i += 1
            continue

        # ── HR ──
        if line.strip() in ("---", "***", "___"):
            html.append('<hr>')
            i += 1
            continue

        # ── Bullet list ──
        if re.match(r'^(\s*)[-*+]\s+', line):
            indent = len(line) - len(line.lstrip())
            html.append('<ul>' if indent == 0 else '<ul class="nested">')
            while i < len(lines) and re.match(r'^(\s*)[-*+]\s+', lines[i]):
                content = re.sub(r'^(\s*)[-*+]\s+', '', lines[i])
                html.append(f'<li>{inline(content)}</li>')
                i += 1
            html.append('</ul>')
            continue

        # ── Ordered list ──
        if re.match(r'^\d+\.\s+', line):
            html.append('<ol>')
            while i < len(lines) and re.match(r'^\d+\.\s+', lines[i]):
                content = re.sub(r'^\d+\.\s+', '', lines[i])
                html.append(f'<li>{inline(content)}</li>')
                i += 1
            html.append('</ol>')
            continue

        # ── Blank line ──
        if line.strip() == "":
            html.append('<p></p>')
            i += 1
            continue

        # ── Paragraph ──
        html.append(f'<p>{inline(line)}</p>')
        i += 1

    if in_table:      html.append("</table>")
    if in_blockquote: html.append("</blockquote>")
    return "\n".join(html)


# ── CSS 스타일 ──────────────────────────────────────────────────────
STYLE = """
  @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700&family=Fira+Code&display=swap');

  * { box-sizing: border-box; margin: 0; padding: 0; }

  body {
    font-family: 'Noto Sans KR', 'Apple SD Gothic Neo', sans-serif;
    font-size: 10.5pt;
    line-height: 1.8;
    color: #2d3436;
    background: #fff;
    padding: 28mm 24mm 24mm 26mm;
  }

  /* headings */
  h1 { font-size: 20pt; color: #1a237e; border-bottom: 3px solid #3949ab;
       padding-bottom: 10px; margin: 24px 0 16px; }
  h2 { font-size: 14pt; color: #1a237e; border-left: 5px solid #3949ab;
       padding-left: 10px; margin: 22px 0 12px; }
  h3 { font-size: 11.5pt; color: #283593; margin: 18px 0 8px;
       border-bottom: 1px dashed #c5cae9; padding-bottom: 4px; }
  h4 { font-size: 10.5pt; color: #3949ab; margin: 14px 0 6px; }

  p   { margin: 6px 0; }
  hr  { border: none; border-top: 1px solid #dfe6e9; margin: 18px 0; }

  /* lists */
  ul, ol { padding-left: 22px; margin: 8px 0; }
  li      { margin: 4px 0; }
  ul.nested { margin-top: 2px; }

  /* code */
  code { font-family: 'Fira Code', 'Courier New', monospace;
         background: #f0f4ff; padding: 1px 5px; border-radius: 3px;
         font-size: 9pt; color: #c62828; }
  pre.code-block {
    background: #1e1e2e; color: #cdd6f4;
    border-radius: 8px; padding: 14px 16px;
    margin: 12px 0; overflow-x: auto;
    font-size: 8.5pt; line-height: 1.6;
  }
  pre.code-block code { background: none; color: inherit; padding: 0; font-size: inherit; }

  /* table */
  table { width: 100%; border-collapse: collapse; margin: 12px 0; font-size: 9.5pt; }
  th { background: #1a237e; color: #fff; padding: 8px 10px; text-align: center; }
  td { padding: 7px 10px; border: 1px solid #dfe6e9; vertical-align: middle; }
  tr:nth-child(even) td { background: #f0f4ff; }

  /* blockquote */
  blockquote { border-left: 4px solid #3949ab; padding: 10px 16px;
               background: #e8eaf6; margin: 12px 0; border-radius: 0 6px 6px 0; font-style: italic; }

  /* alerts */
  .alert { border-radius: 8px; padding: 12px 16px; margin: 12px 0; page-break-inside: avoid; }
  .alert-label { font-weight: 700; display: block; margin-bottom: 4px; }
  .alert-note      { background: #e3f2fd; border-left: 4px solid #1e88e5; }
  .alert-tip       { background: #e8f5e9; border-left: 4px solid #43a047; }
  .alert-important { background: #fff8e1; border-left: 4px solid #f9a825; }
  .alert-warning   { background: #fff3e0; border-left: 4px solid #f57c00; }
  .alert-caution   { background: #fce4ec; border-left: 4px solid #e53935; }

  /* print */
  @media print {
    body { padding: 0; }
    h1, h2 { page-break-after: avoid; }
    table, .alert { page-break-inside: avoid; }
  }
"""

def build_html(body_html: str, title: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <title>{title}</title>
  <style>{STYLE}</style>
</head>
<body>
{body_html}
</body>
</html>"""


# ── 메인 ───────────────────────────────────────────────────────────
def main():
    print(f"[1] 읽기: {MD_FILE}")
    md_text = MD_FILE.read_text(encoding="utf-8")

    print("[2] Markdown → HTML 변환")
    body = md_to_html(md_text)
    html = build_html(body, "(주)미래제조 SD 분석 6단계 계획")
    HTML_TMP.write_text(html, encoding="utf-8")
    print(f"    임시 HTML 저장: {HTML_TMP}")

    print("[3] Chrome Headless → PDF 변환")
    cmd = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--run-all-compositor-stages-before-draw",
        f"--print-to-pdf={PDF_FILE}",
        "--print-to-pdf-no-header",
        "--no-pdf-header-footer",
        str(HTML_TMP),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if result.returncode != 0:
        print("STDERR:", result.stderr[:500])
        sys.exit(1)

    size = PDF_FILE.stat().st_size / 1024
    print(f"\n✅ PDF 생성 완료!")
    print(f"   경로: {PDF_FILE}")
    print(f"   크기: {size:.1f} KB")

    # 임시 HTML 삭제
    HTML_TMP.unlink(missing_ok=True)


if __name__ == "__main__":
    main()

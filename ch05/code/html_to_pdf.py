"""
output/ 폴더의 HTML 파일들을 PDF로 일괄 변환
Chrome Headless --print-to-pdf 사용
"""

import subprocess, sys, io
from pathlib import Path

# Windows 콘솔 CP949 → UTF-8 강제 설정
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# ── 설정 ───────────────────────────────────────────────────────────
OUTPUT_DIR = Path(r"c:\planing\ch05\output")
CHROME     = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

# 변환 대상 HTML 파일 목록 (None 이면 output/ 내 전체 .html 변환)
TARGET_FILES = [
    "final_policy_report.html",
    "org_dev_concerns.html",
]

# ── 변환 함수 ──────────────────────────────────────────────────────
def html_to_pdf(html_path: Path, pdf_path: Path) -> bool:
    cmd = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--run-all-compositor-stages-before-draw",
        f"--print-to-pdf={pdf_path}",
        "--print-to-pdf-no-header",
        "--no-pdf-header-footer",
        str(html_path),
    ]
    print(f"  변환 중: {html_path.name} → {pdf_path.name}")
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    if result.returncode != 0:
        print(f"  [FAIL] 실패 (returncode={result.returncode})")
        print("  STDERR:", result.stderr[:300])
        return False
    size_kb = pdf_path.stat().st_size / 1024
    print(f"  [OK]   완료  ({size_kb:.1f} KB)")
    return True


# ── 메인 ───────────────────────────────────────────────────────────
def main():
    if TARGET_FILES:
        html_files = [OUTPUT_DIR / f for f in TARGET_FILES]
    else:
        html_files = sorted(OUTPUT_DIR.glob("*.html"))

    print(f"[변환 대상] {len(html_files)}개 파일\n")
    ok, fail = 0, 0

    for hp in html_files:
        if not hp.exists():
            print(f"  [WARN] 파일 없음: {hp}")
            fail += 1
            continue
        pp = hp.with_suffix(".pdf")
        if html_to_pdf(hp, pp):
            ok += 1
        else:
            fail += 1

    print(f"\n── 결과 ──────────────────────────────")
    print(f"  성공: {ok}개 / 실패: {fail}개")
    print(f"  저장 위치: {OUTPUT_DIR}")

if __name__ == "__main__":
    main()

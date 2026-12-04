# wnsrb003.github.io

`wnsrb003` 의 개인 기술 노트. 정적 HTML + GitHub Pages, 의존성 없는 파이썬 빌드 스크립트.
AI 크롤러/에이전트를 고려한 `llms.txt`, `robots.txt`, `sitemap.xml`, JSON-LD 포함.

## 글 추가하기

```bash
cp posts/_template.md posts/새-글-슬러그.md   # 슬러그는 ASCII
# 파일 위 front matter와 본문 작성 후
python3 build.py
```

표지 이미지를 넣으려면 `assets/`에 파일을 두고 front matter에 `image: assets/파일.webp`를
추가합니다. 같은 이름의 `.jpg`가 있으면 `<picture>`로 webp를 먼저 내보내고,
og:image와 JSON-LD `image`에는 jpg를 씁니다.

`build.py`가 `index.html`, `posts/<slug>.html`, `feed.xml`, `sitemap.xml`, `llms.txt`를 다시 만듭니다.
생성된 HTML까지 함께 커밋해야 사이트에 반영됩니다.

## 구조

```
index.html            목록 (JSON-LD Blog) — 생성물
about.html            소개 (수동)
404.html              오류 페이지 (수동)
style.css             스타일 (라이트/다크 자동)
assets/               글 표지 이미지 (webp + jpg)
build.py              생성기 (표준 라이브러리만)
posts/*.md            원본 글
posts/*.html          글 페이지 — 생성물
feed.xml              RSS 2.0 — 생성물
sitemap.xml           사이트맵 — 생성물
llms.txt              AI 에이전트용 마크다운 인덱스 — 생성물
robots.txt            크롤러 허용 + 사이트맵 위치
ads.txt               애드센스 게시자 ID 자리 (미설정)
.nojekyll             GitHub Pages의 Jekyll 처리 비활성화
```

## 수동으로 고쳐야 하는 곳

- `build.py` 상단의 `SITE_TITLE`, `SITE_DESC`, `AUTHOR`
- `index.html` / 글 페이지의 AdSense 블록: `build.py`의 `ADSENSE_BLOCK`에서 `ca-pub-…` 교체
- `ads.txt`: 승인 후 게시자 ID로 교체
- `about.html`, `404.html`은 생성물이 아니므로 직접 수정

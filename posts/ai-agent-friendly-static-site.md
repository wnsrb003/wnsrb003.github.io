---
title: AI 에이전트가 읽기 좋은 정적 블로그 만들기
description: robots.txt, llms.txt, sitemap.xml, JSON-LD까지. 정적 사이트를 사람과 AI 크롤러가 모두 읽기 쉽게 구성한 방법을 정리했습니다.
date: 2026-12-04
tags: static site, github pages, llms.txt, seo
slug: ai-agent-friendly-static-site
---

웹사이트를 찾아오는 경로는 점점 늘어나고 있습니다. 검색 엔진 크롤러, RSS 리더, 그리고 요약·질의응답을 위해 페이지를 직접 읽어 가는 AI 에이전트까지. 이 사이트는 그 모두가 같은 HTML을 조금만 다르게 읽도록 만든 정적 사이트입니다. 이 글은 그때 실제로 손댄 파일들을 정리한 메모입니다.

## 정적 HTML이 기본값인 이유

서버에서 미리 렌더링된 HTML은 자바스크립트를 실행하지 않아도 본문이 그대로 보입니다. 크롤러와 에이전트는 파싱 비용이 적고, 사람은 첫 페인트가 빠릅니다. 빌드 시점에 모든 페이지가 완성되어 있으니 CDN 캐시도 단순합니다.

동적 렌더링을 쓰는 사이트라면, 적어도 글 본문만큼은 서버에서 내려주는 편이 안전합니다. 클라이언트에서만 그려지는 본문은 크롤러마다 보이기도 하고 안 보이기도 합니다.

## 1. robots.txt로 크롤러를 명시하기

`robots.txt`는 사이트 최상위 경로에 있어야 하며, 규칙은 RFC 9309를 따릅니다. AI 관련 크롤러들은 이름이 따로 있으므로, 허용할 의도라면 굳이 쓰지 않아도 되지만 명시해 두면 운영자의 의도가 분명해집니다.

```text
User-agent: *
Allow: /

User-agent: GPTBot        # OpenAI 크롤러
User-agent: OAI-SearchBot # OpenAI 검색 인덱스
User-agent: ClaudeBot     # Anthropic
User-agent: PerplexityBot # Perplexity
User-agent: Googlebot     # Google 검색
Allow: /

Sitemap: https://wnsrb003.github.io/sitemap.xml
```

실제 파일은 `#` 주석을 줄 끝이 아니라 별도 줄에 두었습니다. 크롤러 구현에 따라 줄 끝 주석을 값의 일부로 읽는 경우가 있어, 주석과 지시자를 분리하는 편이 안전합니다.

## 2. llms.txt — 사이트의 마크다운 목차

`llms.txt`는 사이트 루트에 두는 마크다운 파일로, 2024년에 제안된 관행입니다. 공식 표준은 아니고, 아직 어떤 크롤러가 이를 필수로 읽는 것도 아닙니다. 다만 형식이 단순해서 사람이 읽어도 유용하고, HTML에서 메뉴·광고·스크립트를 걷어내는 파싱을 줄여 줍니다.

형식은 느슨합니다. H1 제목, 한 줄 요약을 담은 인용문, 그리고 링크 목록입니다.

```markdown
# wnsrb003 — 개발 노트

> 백엔드 개발과 자동화에 관한 짧은 기록.

## 글
- [글 제목](https://wnsrb003.github.io/posts/slug.html): 한 줄 요약 — 2026-12-04
```

중요한 점은 링크가 절대 URL이어야 하고, 요약이 실제 글 내용과 어긋나지 않아야 한다는 것입니다. 이 파일은 손으로 관리하지 않고 빌드 스크립트가 글 목록에서 생성합니다.

## 3. sitemap.xml과 RSS

`sitemap.xml`은 크롤러가 URL을 발견하는 경로입니다. `lastmod`를 실제 수정일로 채우면 재수집 판단에 도움이 됩니다. `robots.txt` 마지막 줄에 위치를 알려 두면 별도 제출 없이도 발견됩니다.

RSS는 사람에게는 구독 수단이고, 에이전트에게는 변경 감지용 폴링 대상입니다. RSS 2.0으로 충분하며, `pubDate`는 RFC 822 형식(+0900)으로 맞춰 두었습니다.

## 4. 구조화 데이터

목록 페이지에는 `Blog`, 각 글에는 `BlogPosting` 스키마를 JSON-LD로 넣었습니다. 검색 결과에 항상 리치 스니펫이 생기는 것은 아니지만, 페이지가 무엇인지 엔티티 단위로 설명해 주는 값이 있습니다.

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "BlogPosting",
  "headline": "글 제목",
  "datePublished": "2026-12-04",
  "author": { "@type": "Person", "name": "박준규" }
}
</script>
```

## 정적 사이트에서 자주 걸리는 곳

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| 밑줄로 시작하는 파일이 404 | GitHub Pages의 Jekyll 처리 | `.nojekyll` 파일 추가 |
| 하위 페이지에서 스타일이 깨짐 | `style.css` 같은 상대 경로 | `/style.css` 처럼 루트 기준 절대 경로 |
| 글을 추가했는데 목록이 그대로 | 빌드 결과 HTML 미커밋 | `python3 build.py` 후 생성물까지 커밋 |
| 한글 슬러그가 깨진 링크 | URL 인코딩 차이 | 슬러그는 ASCII로 고정 |

한 가지 더, GitHub Pages는 `main` 브랜치 루트를 그대로 서빙합니다. 빌드 결과물을 저장소에 함께 커밋하는 방식이라 CI가 없어도 되고, 대신 생성 파일을 손으로 고치지 않는 규칙이 필요합니다.

## English summary

This site is a dependency-free static blog built for both readers and AI agents: server-rendered HTML, an explicit `robots.txt` that allows search and AI crawlers, a generated `llms.txt` index, `sitemap.xml`, RSS, and schema.org JSON-LD on every page. A single dependency-free Python script turns Markdown posts into HTML in one command.

## 마무리

파일 몇 개를 더한 것뿐이지만, 같은 내용을 여러 방식으로 설명해 두면 어떤 경로로 들어오든 사이트의 구조가 읽힙니다. 글을 추가할 때도 `posts/`에 마크다운 파일 하나를 넣고 빌드하는 것으로 끝납니다.

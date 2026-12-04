---
title: AI 구독료, 12월 청구서부터 다시 계산 — 커서가 그록 빌드가 된 달
description: 커서가 11월 30일 그록 빌드로 이름을 바꿨고 12월 7일부터는 @커서 표기도 끝납니다. 클로드·챗지피티·X 구독의 12월 가격표를 같은 날 기준으로 놓고, 같은 돈으로 무엇을 사는지 계산했습니다.
date: 2026-12-04
tags: AI 구독, Grok Build, Cursor, Claude Code, Codex, 가격 비교
slug: ai-subscription-cost-december-2026
image: assets/ai-subscription-cover.webp
---

**세 줄 요약.** 이번 달 AI 구독 청구서에서 이름이 바뀐 것은 커서 하나입니다(11월 30일, 그록 빌드). 월 요금 자체는 번들 쪽이 오히려 싸졌지만, 클로드·GPT 같은 남의 모델은 구독료에 안 들어가고 API 정가로 따로 빠져나갑니다. 2026년 12월 4일 공개된 가격표만으로 세 회사를 같은 기준에 놓고 다시 계산해 봤습니다.

이름이 바뀌는 일은 흔합니다. 드문 것은 이름이 바뀌면서 청구서의 구조까지 바뀌는 경우입니다. 이번 달 AI 구독료는 그런 달입니다.

## 11월 30일에 무슨 일이 있었나?

커서가 그록 빌드로 개명했습니다. 앱은 그대로이고, 요금제는 기존 것이 유지되지만, 새로 시작하는 사람이 사는 상품은 이제 X 구독입니다.

순서를 따라가면 이렇습니다. 8월 14일 스페이스X가 커서 인수를 마무리했고(보도된 금액은 600억 달러), 10월 12일 그록·그록 봇·커서·X 프리미엄을 한 장에 묶은 "The X Subscription"이 나왔습니다. 11월 30일 커서 데스크톱 앱이 그록 빌드로 이름을 바꿨고, 12월 7일부터는 슬랙·깃허브·리니어·지라에서 `@Cursor` 대신 `@Build`를 써야 합니다.

중요한 것은 바뀌지 않은 부분입니다. 회사는 핵심 앱 경험이 그대로이며 IDE, 에이전트 세션, 서드파티 모델이 이전과 똑같이 동작한다고 밝혔습니다. CLI와 API에서 `agent`를 부르던 자동화도 그대로 돌아갑니다.

## 지금 가격표는 얼마인가?

12월 4일 기준, 각 회사 공식 페이지에서 확인한 숫자만 옮겼습니다. 세금은 어디에도 포함돼 있지 않습니다.

| 서비스 | 무료 | 개인 유료 | 최상위 | 한도 방식 |
| --- | --- | --- | --- | --- |
| 클로드 (Claude Code 포함) | $0 | Pro 월 $20 (연 결제 시 월 $17, $200 선불) | Max $100 · Ultra $200 | 5시간 창 + 주간 한도, 채팅과 코드가 같은 한도 |
| 챗지피티 (Codex 포함) | $0 | Go · Plus (Codex는 웹·CLI·IDE·iOS) | Pro $100 · $200 · $500 | 5시간당 추정 메시지 + 주간 한도 |
| X 구독 (그록 빌드 포함) | $0 | Plus $8 | Premium $30 · Super $100 · Ultra $200 | 주간 사용량 풀 공유 |

숫자만 보면 X 구독 Plus가 8달러로 압도적으로 싸 보입니다. 하지만 그 8달러에는 커서의 원래 강점이던 서드파티 모델이 없습니다. 그록 자체 모델과 컴포저만 쓰는 플랜이고, 클로드나 GPT를 고르려면 Premium(월 $30) 이상으로 올라가야 합니다.

표에서 챗지피티 Go·Plus의 금액을 비운 이유는, 공식 가격 페이지가 로그인 없이는 금액을 렌더링하지 않기 때문입니다. 이 글에서는 확인하지 못한 숫자를 쓰지 않았습니다.

## 같은 돈으로 무엇을 사게 되나?

20달러와 30달러 사이에서 갈리는 것은 "채팅과 코딩을 한 계정에서 쓰느냐"입니다.

클로드 Pro는 월 20달러에 클로드 코드까지 들어갑니다. 대신 채팅과 코딩이 같은 사용량 한도를 나눠 씁니다. 회사도 "클로드 코드는 나머지 플랜과 같은 사용 한도를 공유한다"고 안내합니다. 낮에 채팅으로 문서를 많이 돌리면 저녁 코딩이 먼저 막힐 수 있다는 뜻입니다.

X 구독 Premium은 월 30달러이고, 회사는 이를 "슈퍼그록, 커서 프로, X 프리미엄+를 합쳐 이전에 월 90달러였던 구성"이라고 설명합니다. 여기에 클라우드 에이전트, 자동화, 코드 리뷰(버그봇), 서드파티 모델 접근이 붙습니다. 다만 서드파티 모델은 쓰는 만큼 돈이 나갑니다. 다음 항목입니다.

## 서드파티 모델은 왜 따로 청구되나?

X 구독의 주간 사용량 풀에는 그록 계열과 컴포저만 들어갑니다. 클로드, GPT, 제미나이는 풀 밖이고, API 정가로 선불 크레딧에서 차감됩니다.

그록 빌드 문서에 실린 100만 토큰당 단가를 보면 이렇습니다.

| 모델 | 입력 | 출력 |
| --- | --- | --- |
| 컴포저 2.5 | $0.5 | $2.5 |
| 그록 4.7 | $2 | $6 |
| 클로드 오퍼스 5.5 | $4 | $20 |
| 클로드 패블 5.2 | $8 | $40 |
| GPT-6.2 아스트라 | $8 | $40 |
| 제미나이 3.1 프로 | $2 | $12 |

같은 작업을 해도 어떤 모델을 고르느냐에 따라 출력 단가가 최대 16배 벌어집니다. 구독료를 내고 있다는 사실이 모델값을 내고 있다는 뜻은 아니라는 점이, 이번 구조에서 가장 돈이 새기 쉬운 구멍입니다.

한 가지 더. 챗지피티에서 산 크레딧은 "해당 청구 주기가 끝나면 소멸한다"고 약관에 적혀 있습니다. 넉넉히 사 두고 아끼는 전략이 통하지 않는 구조입니다.

## 한도는 왜 숫자로 비교가 안 되나?

세 회사가 서로 다른 단위로 한도를 말하기 때문입니다. 클로드는 "5시간 창과 주간 한도", X 구독은 "Plus 대비 4배·15배·50배", 챗지피티는 "5시간당 추정 메시지 수"입니다.

챗지피티 쪽 숫자를 보면 감이 옵니다. Plus 기준 5시간에 GPT-6.2 솔은 17~180개, GPT-6.2 아스트라는 6~50개, GPT-6 루나는 350~3,000개입니다. 같은 플랜에서도 모델에 따라 100배 넘게 차이 납니다. "메시지 몇 개"라는 숫자는 모델을 정하기 전에는 의미가 없다는 뜻입니다.

클로드 쪽에서 눈여겨볼 변화는 크레딧입니다. Max는 월 100달러, Ultra는 월 200달러어치 API 크레딧을 준다고 공지됐습니다. Ultra는 인증된 계정에 한해 5시간 제한이 없다는 조건도 붙습니다.

## 세 개를 다 켜 두면 얼마인가?

가장 흔한 조합인 "채팅 하나 + 코딩 하나"로 계산하면 이렇습니다. 클로드 Pro 월 20달러에 X 구독 Premium 월 30달러를 더해 월 50달러입니다.

여기에 챗지피티 Pro(월 100달러)를 더하면 월 150달러가 됩니다. 세금 별도, 연간 결제 할인 제외입니다. 한 달에 20만 원 안팎이 AI에 나가는 셈인데, 문제는 이 셋이 같은 일을 세 번 시킬 수 있다는 점입니다. 특히 코드 쪽은 세 서비스 모두 비슷한 모델을 서로 다른 그릇에 담아 파는 구조라, 두 개를 동시에 결제하면 한도만 두 배가 되고 능력이 두 배가 되지는 않습니다.

## 그래서 무엇을 고를까?

정답은 없고, 판단 기준은 세 개면 충분합니다. 하루에 몇 시간 쓰는지, 어떤 모델을 주로 쓰는지, 한도가 리셋되는 주기가 내 작업 리듬과 맞는지.

- 하루 종일 코딩하고 서드파티 모델도 섞어 쓴다면 X 구독 Premium(월 $30)이 가격 대비 구성이 넓습니다. 클라우드 에이전트와 코드 리뷰가 같은 값에 들어갑니다.
- 채팅과 코딩을 한 구독으로 끝내고 싶다면 클로드 Pro(월 $20)가 단순합니다. 대신 한도 공유라는 대가를 받아들여야 합니다.
- 클로드나 GPT 최신 모델을 코딩의 주력으로 쓴다면, 번들보다 각 회사 구독이 낫습니다. 남의 집에서 남의 모델을 정가로 사는 것보다, 그 회사에서 직접 사는 편이 한도 설계도 예측 가능합니다.

## 12월 7일 전에 바꿔야 할 것

슬랙, 깃허브, 리니어, 지라에서 `@Cursor`로 에이전트를 부르고 있었다면 12월 7일부터는 `@Build`로 바꿔야 합니다. CLI와 API의 `agent` 호출은 그대로 둬도 됩니다.

기존 커서 요금제(Pro, Pro+, Ultra, 팀스 스탠다드·프리미엄)를 쓰는 사람은 그대로 유지할 수 있습니다. 다만 새 요금제로 옮기는 것은 되돌릴 수 없다고 안내돼 있으니, 이번 달 청구서를 보고 결정하는 편이 낫습니다.

## English Key Takeaways

- Cursor was renamed Grok Build on November 30, 2026, after SpaceX's acquisition closed in August and the combined "The X Subscription" launched on October 12, 2026. From December 7, 2026, use `@Build` instead of `@Cursor` in Slack, GitHub, Linear, and Jira; CLI and API `agent` calls keep working.
- The X Subscription costs $8 (Plus), $30 (Premium), $100 (Super), and $200 (Ultra) per month, excluding tax. Included usage covers Grok models and Composer only.
- Third-party models (Claude, GPT, Gemini) are billed at API list prices from prepaid credit on Premium and above. Output pricing ranges from $2.5 per million tokens (Composer 2.5) to $40 (Claude Fable 5.2, GPT-6.2 Astra).
- Claude Pro is $20 per month ($17 with annual billing) and includes Claude Code, but chat and coding share one usage limit. Max is $100 and Ultra $200, with $100 and $200 in monthly API credits respectively.
- Codex is included in ChatGPT plans; Pro tiers are $100, $200, or $500 per month. On Plus, estimated local messages per five hours range from 6–50 with GPT-6.2 Astra to 350–3,000 with GPT-6 Luna.
- A realistic two-subscription stack (Claude Pro + X Premium) costs about $50 per month before tax; adding ChatGPT Pro brings it to about $150.

## 참고 자료

- [Cursor is now Grok Build — Grok](https://grok.com/news/cursor-is-now-grok-build) (2026-11-30)
- [Introducing The X Subscription — Grok](https://grok.com/news/x-subscription) (2026-10-12)
- [Models & pricing — Grok Build 문서](https://cursor.com/docs/account/pricing) (2026-12-04 확인)
- [Plans & pricing — Claude](https://claude.com/pricing) (2026-12-04 확인)
- [Pricing — Codex, OpenAI](https://developers.openai.com/codex/pricing) (2026-12-04 확인)
- [SpaceX renames Cursor as Grok Build and rewrites its agent window — TNW](https://thenextweb.com/news/grok-build-cursor-rename-spacexsi-agents-window) (2026-12-01)

가격과 한도는 2026년 12월 4일 확인한 값이고, 환율·세금·지역에 따라 실제 결제액은 달라집니다. 결제 전에 각 사 가격 페이지를 한 번 더 확인하시길 권합니다.

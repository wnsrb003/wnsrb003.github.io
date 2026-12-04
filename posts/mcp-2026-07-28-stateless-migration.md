---
title: MCP 2026-07-28 스펙 정리 — 세션을 버린 stateless 전환과 서버가 바꿀 것들
description: MCP는 2026-07-28 스펙에서 initialize 핸드셰이크와 Mcp-Session-Id를 없앴습니다. 바뀐 9가지, 마이그레이션 순서, 폐기 기능, 다음 릴리스(2027-03-30) 일정을 공식 문서 기준으로 정리했습니다.
date: 2026-12-04
tags: MCP, AI agent, protocol, stateless, migration
slug: mcp-2026-07-28-stateless-migration
image: assets/mcp-stateless-cover.webp
---

**결론부터.** MCP 최신 스펙은 `2026-07-28`이고, 이 버전의 핵심은 프로토콜 코어를 stateless로 바꾼 것입니다. `initialize` 핸드셰이크와 `Mcp-Session-Id` 헤더가 사라졌으니, 세션에 상태를 쌓아 두던 서버는 "도구가 발급한 핸들을 모델이 다음 호출에 넘기는" 방식으로 옮겨야 합니다. 다음 스펙은 `2027-03-30`이며, 그때까지는 이 버전이 최신입니다.

MCP는 이제 AI 에이전트가 외부 도구를 부르는 사실상의 표준입니다. 그런데 2026년 7월 릴리스는 이름만 바뀐 마이너 업데이트가 아니라, 전송 계층의 가정 자체를 뒤집은 변경이었습니다. 이 글은 2026년 12월 4일 기준으로 공식 스펙 문서와 릴리스 노트를 읽고, 실제로 서버·클라이언트 코드에서 무엇을 고쳐야 하는지만 추렸습니다.

## 지금 최신 MCP 스펙은 무엇인가?

최신 버전은 `2026-07-28`이며 2026년 7월 28일에 정식 공개됐습니다. 직전 버전은 `2025-11-25`였고, 그사이 들어간 변경 중 하위 호환이 깨지는 것들이 이번 버전 번호에 묶였습니다.

버전 문자열은 "마지막으로 하위 호환이 깨진 날짜"를 뜻합니다. 그래서 `2026-07-28`은 앞으로도 사소한 호환 변경은 받을 수 있지만, 새 버전 번호는 2027년 3월까지 나오지 않습니다. 2026년 안에 또 마이그레이션할 일은 없다고 봐도 됩니다.

## 왜 stateful에서 stateless로 바꿨나?

가장 큰 이유는 배포 단순성입니다. 세션이 프로토콜에 있으면 서버 인스턴스끼리 세션 저장소를 공유해야 하고, 로드 밸런서는 같은 클라이언트를 같은 인스턴스로 보내야 합니다.

stateless로 바꾸면 요청 하나하나가 자기 설명을 갖고 있어서, 평범한 라운드로빈 밸런서 뒤 아무 인스턴스로 떨어져도 됩니다. 서버를 늘리고 줄이는 일이 설정 문제가 아니라 그냥 프로세스 개수 문제가 됩니다. 유지관리자들은 이 변경이 원격 MCP 서버를 운영하는 사람들이 가장 많이 요청한 것이라고 밝혔습니다.

상태가 아예 필요 없다는 뜻은 아닙니다. 상태는 전송 계층이 아니라 애플리케이션 계층, 즉 도구가 돌려주는 값으로 옮겨 갑니다.

## 서버에서 무엇이 사라지고 무엇이 생겼나?

한 표로 보면 이렇습니다. 왼쪽이 2025년 11월 스펙, 오른쪽이 지금 스펙입니다.

| 항목 | 2025-11-25 | 2026-07-28 |
| --- | --- | --- |
| 핸드셰이크 | `initialize` / `initialized` | 없음. 매 요청 `_meta`에 버전·capabilities |
| 세션 | `Mcp-Session-Id` 헤더 | 없음. 상태는 도구가 발급한 핸들 |
| 기능 탐색 | `initialize` 응답 | `server/discover` RPC (서버 필수 구현) |
| 라우팅 | JSON 본문 파싱 | `Mcp-Method`, `Mcp-Name` 헤더 |
| 목록 캐시 | 없음 | `ttlMs`, `cacheScope` |
| 서버→클라이언트 요청 | `elicitation/create`, `sampling/createMessage`, `roots/list` | MRTR (`resultType: "input_required"`) |
| 변경 알림 | HTTP GET 엔드포인트 + `resources/subscribe` | `subscriptions/listen` 단일 스트림 |
| 결과 형식 | 자유 | `resultType` 필수 (`complete` 또는 `input_required`) |
| 스트림 재개 | `Last-Event-ID`, SSE 이벤트 ID | 없음. 끊기면 새 요청 ID로 재시도 |

표에서 눈에 띄는 것은 "삭제"가 "대체"를 동반한다는 점입니다. 세션을 없애는 대신 `server/discover`가 생겼고, 서버발 요청을 없애는 대신 MRTR이 생겼습니다. 그래서 마이그레이션은 기능을 지우는 일이 아니라 같은 목적을 다른 경로로 옮기는 일에 가깝습니다.

## 마이그레이션은 어디서부터 시작하나?

순서를 정하면 이렇습니다. 대부분의 서버는 1번과 3번만 해도 절반이 끝납니다.

1. Tier 1 SDK를 `2026-07-28` 지원 버전으로 올립니다. TypeScript, Python, Go, C# 모두 같은 날 지원 버전이 나왔습니다.
2. 클라이언트 코드에서 `initialize` 호출과 응답 대기를 지웁니다. 이제 첫 요청부터 바로 `tools/list`를 부를 수 있습니다.
3. `server/discover`를 구현합니다. 지원 버전, capabilities, 서버 아이덴티티를 돌려주는 RPC이고, 서버는 반드시 구현해야 합니다.
4. Streamable HTTP를 쓴다면 `Mcp-Method`와 `Mcp-Name` 헤더를 붙입니다. 게이트웨이나 요율 제한기가 본문을 뜯지 않고 라우팅할 수 있습니다.
5. 세션에 저장하던 상태를 도구 인자로 바꿉니다. 예를 들어 장바구니는 `cart_id`를 도구가 돌려주고 모델이 다음 호출에 넣는 식입니다.
6. 샘플링·elicitation을 쓰고 있었다면 MRTR로 바꿉니다. 아래에서 따로 다룹니다.

요청 하나는 이렇게 생겼습니다. 세션 ID도, 핸드셰이크도 없습니다.

```http
POST /mcp HTTP/1.1
MCP-Protocol-Version: 2026-07-28
Mcp-Method: tools/call
Mcp-Name: search

{"jsonrpc":"2.0","id":1,"method":"tools/call",
 "params":{"name":"search","arguments":{"q":"otters"},
 "_meta":{"io.modelcontextprotocol/clientInfo":{"name":"my-app","version":"1.0"}}}}
```

버전이 맞지 않으면 서버는 `UnsupportedProtocolVersionError`를 돌려줍니다. 클라이언트는 이 오류를 "재시도해도 안 되는 오류"로 취급하고 `server/discover`로 지원 버전을 확인하는 편이 낫습니다.

## 상태가 필요한 도구는 어떻게 만드나?

전송 계층의 세션 대신, 도구가 직접 핸들을 발급하고 모델이 그 값을 다음 호출에 넘기게 만듭니다. 이 방식의 장점은 모델이 상태를 눈으로 보고 도구 사이로 옮길 수 있다는 점입니다.

```json
{"name":"open_cart","arguments":{"user_id":"u_123"}}
{"resultType":"complete","structuredContent":{"cart_id":"cart_9f2"}}
```

이후 호출은 `cart_id`를 일반 인자로 받습니다. 서버 쪽에서는 `cart_id`를 키로 저장소를 조회하면 되고, 어느 인스턴스가 요청을 받아도 같은 결과가 나옵니다. TTL과 정리 정책은 이제 프로토콜이 아니라 여러분의 애플리케이션 코드가 책임집니다. 여기서 잊기 쉬운 것이 만료 처리입니다. 세션 타임아웃이 자동으로 해 주던 일을 직접 해야 합니다.

## 샘플링과 elicitation은 어떻게 대체하나?

MRTR(Multi Round-Trip Requests)로 바꿉니다. 서버가 스트림을 열어 두고 클라이언트에 역으로 요청하는 대신, "입력이 더 필요하다"는 결과를 돌려주고 클라이언트가 원래 요청을 다시 보냅니다.

```json
{"jsonrpc":"2.0","id":7,"result":{"resultType":"input_required",
 "inputRequests":[{"type":"elicitation","message":"배포 대상을 고르세요",
 "requestedSchema":{"type":"string","enum":["staging","prod"]}}]}}
```

클라이언트는 사용자에게 물어본 뒤 같은 요청 ID로 `inputResponses`를 붙여 재시도합니다. 서버 입장에서는 함수가 중간에 반환했다가 같은 인자로 다시 불린다고 생각하면 됩니다. 그래서 도구 구현은 "재시도해도 안전한가"를 기준으로 설계해야 합니다. 부수 효과가 있는 도구라면 첫 호출에서 아무것도 실행하지 않고 입력 요구만 돌려주는 편이 안전합니다.

## 인증에서 달라진 점은?

방향은 "덜 믿고 더 검증한다"입니다. 구현자들이 통합 시간을 가장 많이 쓰는 곳이 인증이라고 유지관리자들이 밝혔고, 이번 릴리스에 그 피드백이 반영됐습니다.

- 인가 서버는 RFC 9207의 `iss` 파라미터를 응답에 넣고, 클라이언트는 코드를 교환하기 전에 이 값을 검증해야 합니다. 인가 서버가 뒤바뀌는 공격을 막는 장치입니다.
- 데스크톱·CLI 클라이언트는 동적 클라이언트 등록 시 `application_type`을 지정합니다. `localhost` 리다이렉트가 거부되던 문제의 원인이 여기였습니다.
- 클라이언트 자격 증명은 발급한 인가 서버에 묶입니다. 서버가 바뀌면 다시 등록해야 합니다.
- 동적 클라이언트 등록(DCR)은 폐기 수순이고, 앞으로는 클라이언트 메타데이터 문서(CIMD)가 표준입니다. DCR은 당장은 계속 동작합니다.

## SDK 지원 현황은?

Tier 1 SDK 네 개(TypeScript, Python, Go, C#)가 공개 당일 `2026-07-28`을 지원했습니다. Rust SDK는 베타로 같은 스펙을 지원하고, Ruby SDK는 2026년 10월 30일 Tier 1으로 올라왔습니다.

규모도 함께 봐 둘 만합니다. 유지관리자들에 따르면 Tier 1 SDK 다운로드는 월 5억 회에 가깝고, TypeScript와 Python은 누적 10억 회를 넘겼습니다. 이 정도로 퍼진 프로토콜이면 "우리 서버만 예외"라고 두기 어렵습니다.

## 지금 정리해 둘 폐기 기능은?

Roots, Sampling, Logging이 폐기됐습니다. 최소 12개월은 계속 동작하지만, 새 구현은 쓰지 말라는 것이 공식 입장입니다.

- Roots 대신 디렉터리나 파일 경로를 도구 인자, 리소스 URI, 서버 설정으로 넘깁니다.
- Sampling 대신 서버가 LLM 제공자 API를 직접 호출합니다.
- Logging 대신 stdio에서는 stderr에, 원격에서는 OpenTelemetry로 남깁니다.

구형 HTTP+SSE 전송도 공식 폐기 대상입니다. 새로 만드는 원격 서버는 Streamable HTTP로 시작하면 됩니다.

## 다음 스펙은 언제 나오나?

2027년 3월 30일입니다. MCP는 2026년 11월부터 릴리스 주기를 6개월로 고정했고, 3월과 9월의 마지막 화요일에 내놓기로 했습니다.

일정도 공개돼 있습니다. 릴리스 8개월 전에 계획이 시작되고, 2.5개월 전에 소프트 프리즈(제안은 Final·머지 상태여야 함), 1.5개월 전에 Tier 1 SDK 베타, 1개월 전에 하드 프리즈입니다. 제안이 늦어지면 스펙 전체를 미루는 대신 다음 릴리스로 넘깁니다. 그래서 "지금 초안이 다음 버전에 들어가나"를 판단할 때 이 달력이 기준이 됩니다.

## English Key Takeaways

- The current MCP specification is `2026-07-28`, released July 28, 2026. The next version, `2027-03-30`, arrives on a new six-month cadence.
- MCP is now a stateless, request/response protocol: the `initialize` handshake and the `Mcp-Session-Id` header were removed. Every request carries its protocol version and client capabilities in `_meta`.
- Servers MUST implement `server/discover`; Streamable HTTP requests MUST include the `Mcp-Method` and `Mcp-Name` headers; list and read results MUST include `ttlMs` and `cacheScope`.
- Cross-call state moves into server-minted handles passed as ordinary tool arguments, and server-initiated calls are replaced by Multi Round-Trip Requests (`resultType: "input_required"` + retry with `inputResponses`).
- Roots, Sampling, and Logging are deprecated with a minimum twelve-month window; the legacy HTTP+SSE transport is deprecated in favor of Streamable HTTP, and Dynamic Client Registration is being replaced by Client ID Metadata Documents.
- Tier 1 SDKs (TypeScript, Python, Go, C#) shipped support on release day; Ruby reached Tier 1 on October 30, 2026, and Rust is in beta.

## 참고 자료

- [The 2026-07-28 Specification — MCP Blog](https://blog.modelcontextprotocol.io/posts/2026-07-28/) (2026-07-28)
- [Key Changes, 2026-07-28 — MCP Specification](https://modelcontextprotocol.io/specification/2026-07-28/changelog)
- [A More Predictable Release Cycle for MCP — MCP Blog](https://blog.modelcontextprotocol.io/posts/mcp-release-cycle/) (2026-11-11)
- [The Official Ruby SDK for MCP Reaches Tier 1 — MCP Blog](https://blog.modelcontextprotocol.io/posts/ruby-sdk-tier-1/) (2026-10-30)

모든 수치와 일정은 2026년 12월 4일 위 문서들에서 확인했습니다. 가격이나 지원 버전처럼 바뀌기 쉬운 값은 인용 전에 원문을 다시 확인하시길 권합니다.

이 사이트를 AI 에이전트가 읽기 좋게 만든 구조는 [AI 에이전트가 읽기 좋은 정적 블로그 만들기](ai-agent-friendly-static-site.html)에 정리해 두었습니다.

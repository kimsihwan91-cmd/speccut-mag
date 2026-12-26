# SPECCUT (스펙컷) — 테크·가전·AI팁 전문 채널 MVP

> **스펙컷 · 거품 빼고 핵심만, 테크 & 가전 매거진**
> `SPECCUT` — 2026-12-24 · 작업 폴더 `work/channel-tech/` · 정적 HTML · 유료 API/결제 ₩0

## 1. 결과물

| 경로 | 내용 |
| --- | --- |
| `site/index.html` | 홈 (히어로, 브랜드/큐레이션 알약 필터, 글 카드 3장, 브랜드관 6 + 큐레이션 3, 발행 원칙, 이번 호 상품 쿠팡 가격 확인) |
| `site/posts/airpods-pro-3-vs-buds4-pro-2026.html` | 글 1 · APPLE / SAMSUNG (에어팟 프로 3 vs 갤럭시 버즈4 프로 + 버즈3 프로) |
| `site/posts/dryer-vacuum-spec-numbers-guide.html` | 글 2 · DYSON / LG (무선청소기 흡입력 W·무게·소음, BLDC 드라이기 시험, HD15 vs 에어듀) |
| `site/posts/desk-value-picks-30k-50k.html` | 글 3 · ⚡ 가성비 끝판왕 (K380s · 미지아 1S · G304 · 벨킨 70W) |
| `site/sitemap.xml`, `site/robots.txt` | 검색엔진용 (4 URL) |
| `site/assets/style.css`, `app.js`, `fonts/PretendardVariable.woff2` | 로컬 전용 (CDN·외부 요청 0) |
| `content/common.py` | **채널명·태그라인·도메인·쿠팡 파트너 ID 한 곳 설정** |
| `content/art_*.py` | 글 3편 본문·요약·FAQ·출처 데이터 |
| `build.py` | 정적 사이트 빌더 (`python3 build.py`) |
| `e2e_test.py` | Playwright E2E + 390px 오버플로 + 라이트/다크 검증 (240개 체크) |
| `downloads/channel-tech-home.png`, `downloads/channel-tech-article.png` | 390×844 모바일 라이트 스크린샷 2장 (눈검수 완료) |

## 2. 빌드 · 테스트

```bash
cd work/channel-tech
python3 build.py        # → site/ 재생성
python3 e2e_test.py     # 132 checks (0 fail) + downloads 스크린샷 갱신
```

E2E는 `work/chrome/.../chrome-headless-shell` + `work/chromedeps` 라이브러리로 오프라인 실행한다.
Playwright는 `http://127.0.0.1:8171` 로컬 서버에서만 접속하고, 외부 네트워크 요청은 라우팅으로 차단해 0건을 검증한다.

## 3. 채널명·설정 1초 교체

`content/common.py`의 `CONFIG`만 고치고 `python3 build.py`:

- `brand` (`SPECCUT`), `brand_ko` (`스펙컷`), `tagline` (`거품 빼고 핵심만`)
- `base_url` — `https://speccut-mag.vercel.app` (2026-12-24 라이브 배포 완료)
- `contact_email` — `novalyt.hq@gmail.com`
- `coupang_partner_id` — `AF4104738`

빌드하면 헤더·타이틀·메타·OG·canonical·JSON-LD·푸터·sitemap·robots가 일괄 반영된다.

## 4. 구조 (브랜드관 · 큐레이션)

- **대기업 브랜드관** (스테디셀러 / 신제품 태그): `APPLE` · `SAMSUNG` · `DYSON` · `LG` · `SONY` · `LOGITECH`
- **중소·인디 큐레이션관**: `⚡ 가성비 끝판왕 (Value Pick)` · `🖥️ 숨은 데스크템 (Desk Pick)` · `🔥 삶의 질 상승템 (Hot Indie)`
- 알약 필터: 브랜드 6 + 큐레이션 3 + 전체. 글 수 배지 포함, **글이 0편인 탭(알약·디렉토리 타일)은 2026-12-26부터 화면에서 숨김**(`build.py`의 `n == 0` continue). 데이터는 그대로 두어 글이 추가되면 빌드 시 자동으로 다시 보인다.
- 현재 매핑: 글 1 → apple/samsung, 글 2 → dyson/lg, 글 3 → value/logitech.
  SONY · 숨은 데스크템 · 삶의 질 상승템은 `0`편이라 현재 숨김 상태. 노출 탭: APPLE·SAMSUNG·DYSON·LG·LOGITECH · ⚡ 가성비 끝판왕 (총 7개).

## 5. 첫 글 3편 — 실데이터 기준 (2026-12-24 확인)

- **글 2 추가 (2026-12-26)** — 본문 말미에 `함께 보기 — 드라이기, 1분 사용법 (오답노트)` 영상 블록: 틱톡 `https://www.tiktok.com/@odapnote_kr/video/7722063491481292053` · 인스타그램 `https://www.instagram.com/odapnote_kr/reel/DhPw9P8hzfh` (둘 다 HTTP 200, 틱톡 oEmbed 200 확인).
- **글 1** — 출시가와 12월 실판매가 역전이 핵심.
  - 에어팟 프로 3: 출시 2025-09-19, 369,000원 → 12/24 다나와 정품 최저 **272,290원** (해외구매 264,880원)
  - 갤럭시 버즈4 프로: 출시 2026-03-11, 359,000원 → 12/18 정품 최저 **308,410원** (12/11 299,730원 기록)
  - 갤럭시 버즈3 프로: 2024-07, 319,000원 → 12/24 최저 **215,000원** (20만 원대 스테디셀러)
  - 참고: 브리프 제목은 "에어팟 프로 vs 버즈3 프로"였으나, 2026년 12월 현행 최신 모델이 **버즈4 프로**여서 본문 비교를 에어팟 프로 3 vs 버즈4 프로로 하고, 버즈3 프로는 20만 원대 스테디셀러 선택지로 함께 정리했다.
- **글 2** — 한국소비자원 공식 시험 수치.
  - 2025-09-18 무선청소기 10종 흡입력: 10종 중 3종만 표시 충족, Pa 18,000~48,000 표시 6종 실제 최대흡입력 58~160W, KS C IEC 62885-4 제정(2026-05-22)
  - 2021-12-27 무선청소기 7종: 최대모드 7~15분·최소 29~80분, 무게 2.1~2.9kg, 소음 80~83dB(최대)/72~79dB(최소), 배터리 교체 29,000~160,000원
  - 2026-12-10 BLDC 헤어드라이어 10종: 열풍 52~85°C, 풍속 24~34/11~26 m/s, 소음 76~81dB(A), 코드 포함 무게 410~560g, 연간 전기요금 13,000~16,600원
  - 다이슨 HD15: 공식 549,000원(품절 표기)·1,600W·660g(케이블 제외)·기류 13.3 l/s, 12/23 최저 341,050원
  - 다이슨 Gen5 디텍트 컴플리트: 12/12 최저 999,990원·3.5kg, LG 코드제로 A9S(AX947AWE): 12/24 최저 1,159,000원
  - LG 에어듀(AirDew): IFA 2026-09-03 첫 공개, 365g·55°C 유지, **2026-12-02 기준 출시 일정 미확정** (유럽 예상 500/300유로)
- **글 3** — 4종 합계 145,440원.
  - 로지텍 K380s 35,600원(쿠팡 12/21) · 샤오미 미지아 모니터 조명 1S 38,370원(쿠팡 11/30, 해외구매 최저 40,000원 12/24) · 로지텍 G304 28,070원(쿠팡 12/24, 다나와 최저 33,900원) · 벨킨 부스트차지 프로 70W 3포트(WCH018) 43,400원(다나와 최저 12월)
  - 각 제품 단점: 얕은 키감·숫자패드 없음 / 해외구매 A/S 제한·장착 두께·곡률 / 99g 무게·AA 건전지 / 케이블 미포함·출력 분배
- 모든 글: 가격 확인 날짜 표기, "가짜 후기·임의 평점·연출 수치" 0건. 출처는 본문 하단에 URL 포함 28건.

## 6. 쿠팡 파트너스 제휴 링크 (2026-12-26 실삽입 · 라이브)

- **승인 링크 11종** — 전부 `https://link.coupang.com/a/...` (`lptag=AF4104738`). 상품명 검색 결과로 넘어가는 변환 링크(상세 직링크 아님). 링크·표기 가격·검색어는 `content/common.py`의 `PARTNER_PRODUCTS` 한 곳에 있다.
- **배치** — 모든 제휴 링크는 `target="_blank" rel="noopener nofollow sponsored"` + `data-coupang-link="<상품키>"`.
  - 홈: 하단 `#shop` 「이번 호에 다룬 상품 11종」 — 글별 3 / 4 / 4종 박스.
  - 글: `content/art_*.py` 본문의 `<!--BUY:key1,key2:제목-->`(박스) · `<!--BUYLINK:key-->`(인라인 버튼) 마커를 `build.py`가 렌더링. 상단(lede 아래) · 본문 중간(비교·추천 섹션) · 하단(관련 글 위) 3곳.
- **공정위 대가성 문구** — 표준 문구 `이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.` (`content/common.py` → `COUPANG_DISCLOSURE`).
  - 모든 페이지 헤더 바로 아래 `.aff-bar` 상단 고지 + 모든 `.buy-box` 하단 인접 고지 + 푸터 `#disclosure`.
- 제휴 상품 매핑:
  - 글 1(무선이어폰): 에어팟 프로 3 `jMNoZKL7bE` · 버즈4 프로 `jMNqazpQ84` · 버즈3 프로 `jMNqYB1m8a`
  - 글 2(드라이기·청소기): 다이슨 Gen5 `jMNrOtJthQ` · LG A9S AX9984GE `jMNsrUpDz2` · LG A9S AX947AWE `jMNs1F9CP6` · 다이슨 슈퍼소닉 HD15 `jMNtAUBodg`
  - 글 3(데스크): 로지텍 K380s `jMNt5xwjXE` · 샤오미 미지아 조명 1S `jMNuI7ZLHw` · 로지텍 G304 `jMNvAhWW5c` · 벨킨 70W `jMNwaj4wdE`
- 빈 '0' 탭(SONY·숨은 데스크템·삶의 질 상승템)은 2026-12-26 Muse 확인(Y)로 숨김 처리(데이터는 유지).

### 쿠팡 파트너스 공식 다이나믹 배너 (2026-12-26 추가 · 실물 사진)

- **발급**: `partners.coupang.com` → `링크 생성` → `다이나믹 배너` → `배너 만들기` (배너 타입 `카테고리 베스트`, 배너 데이터 `가전디지털`, 680×140, 테두리 있음) → 위젯 ID **`1072538`** · `template=carousel` · `trackingCode=AF4104738`.
- **코드** (`content/common.py` → `COUPANG_WIDGET`, `build.py` → `live_picks()`):
  `<script src="https://ads-partners.coupang.com/g.js"></script>` + `new PartnersCoupang.G({id:1072538, template:"carousel", trackingCode:"AF4104738", width:"100%", height:h})` — `h`는 639px 이하에서 96(상품 2개), 그 이상은 140(상품 6~7개)으로 반응형 전환.
- **배치**: 홈 `#shop`(이번 호 상품 11종) 바로 뒤 · 글 3편은 하단 `이 글의 상품` buy-box 바로 뒤(관련 글 앞) — 별도 섹션 `#live` (`LIVE DEALS · COUPANG` / `쿠팡 실시간 가전·디지털 인기상품`).
- **대가성**: 위젯 바로 아래 `.live-disc`에 표준 문구 + "카테고리 베스트 자동 노출(특정 상품 추천 아님)" 한 줄. 기존 상단 aff-bar·buy-box·푸터 3중 고지는 그대로.
- **제한**: 파트너 최종 승인 전(상품 검색 API `403`)이라 11종 개별 상품 위젯은 못 받음 → 승인 후 같은 자리에서 상품별 위젯으로 교체 가능.
- **검증**: 로컬 E2E 240/240 PASS — 390·768·1280에서 iframe 실사진 로드·AF4104738 트레킹·가로 넘침 0px·pageerror 0. 외부 요청은 쿠팡 위젯 도메인만 허용.

## 7. 배포 상태 체크리스트 (2026-12-24 라이브 배포 완료)

- [x] `content/common.py`의 `base_url`을 `https://speccut-mag.vercel.app`으로 교체 후 `python3 build.py` (canonical·OG·sitemap·robots 일괄 갱신)
- [x] 공개 Vercel 배포 — https://speccut-mag.vercel.app (Vercel Hobby ₩0, 배포 `dpl_J2gGUsHe2nWMNCRbRzSYj3Tdu9NX`), GitHub 소스: https://github.com/kimsihwan91-cmd/speccut-mag
- [x] 쿠팡 파트너스 실제 링크 11종 삽입 (2026-12-26)
- [ ] Google Search Console / 네이버 서치어드바이저 등록·sitemap 제출
- [ ] (선택) 애드센스 코드 삽입 자리 — 현재 미삽입 (승인 전)

## 8. 디자인 시스템

- 토큰: 라이트 `#F6F7F9` 쿨 라이트 / `#FFFFFF` 카드 / `#111827` 슬레이트 블랙 / `#2563EB` 일렉트릭 블루 / `#E5E7EB` 얇은 보더
- 다크: `#0B0F17` 배경 / `#111827` 카드 / `#F3F4F6` 잉크 / `#3B82F6` 액센트 — `prefers-color-scheme` 자동 + 헤더 토글(localStorage `speccut-theme`)
- 폰트: Pretendard Variable 로컬 woff2 (오프라인 동작), 본문 `word-break: keep-all`
- 표: `.table-wrap > .table-scroll` 내부 가로 스크롤 + 첫 열 sticky, 모바일 좌우 스크롤 힌트, 640px min-width로 1글자 깨짐 방지
- 글 비주얼: 외부 이미지 0장, 글별 인라인 SVG(이어폰/드라이기·청소기/데스크)

# -*- coding: utf-8 -*-
"""SPECCUT 사이트 공통 설정. 채널명·태그라인·연락처는 여기 한 곳에서 바꾼다."""

CONFIG = {
    "brand": "SPECCUT",
    "brand_ko": "스펙컷",
    "tagline": "거품 빼고 핵심만",
    "subtitle": "스펙컷 · 거품 빼고 핵심만, 테크 & 가전 매거진",
    "description": "SPECCUT(스펙컷) — 거품 빼고 핵심만. 테크·가전·AI팁을 공식 자료와 시험 수치로 비교하는 모바일 우선 테크 매거진.",
    # 배포 전 임시 도메인. 실제 배포 시 이 값만 바꾸면 canonical·OG·sitemap이 일괄 갱신된다.
    "base_url": "https://speccut-mag.vercel.app",
    "contact_email": "novalyt.hq@gmail.com",
    "coupang_partner_id": "AF4104738",
    "published": "2026-12-24",
    "updated": "2026-12-24",
    "locale": "ko_KR",
}

# 대기업 브랜드관 (스테디셀러 / 신제품 태그로 구분)
BRANDS = [
    {"key": "apple", "label": "APPLE", "mono": "A", "note": "아이폰·에어팟·맥"},
    {"key": "samsung", "label": "SAMSUNG", "mono": "S", "note": "갤럭시·비스포크"},
    {"key": "dyson", "label": "DYSON", "mono": "D", "note": "드라이기·청소기"},
    {"key": "lg", "label": "LG", "mono": "L", "note": "코드제로·오브제"},
    {"key": "sony", "label": "SONY", "mono": "SO", "note": "오디오·노캔"},
    {"key": "logitech", "label": "LOGITECH", "mono": "LO", "note": "키보드·마우스"},
]

# 중소·인디 큐레이션관
CURATIONS = [
    {"key": "value", "label": "가성비 끝판왕", "en": "Value Pick", "emoji": "⚡", "note": "가격대비 진짜 쓸 만한 것"},
    {"key": "desk", "label": "숨은 데스크템", "en": "Desk Pick", "emoji": "🖥️", "note": "책상 위 삶의 질"},
    {"key": "indie", "label": "삶의 질 상승템", "en": "Hot Indie", "emoji": "🔥", "note": "작지만 체감 큰 템"},
]

ALL_FILTERS = (
    [{"key": "all", "label": "전체", "group": "all"}]
    + [{"key": b["key"], "label": b["label"], "group": "brand"} for b in BRANDS]
    + [{"key": c["key"], "label": c["label"], "emoji": c["emoji"], "group": "curation"} for c in CURATIONS]
)

FILTER_LABEL = {f["key"]: f["label"] for f in ALL_FILTERS}

# 쿠팡 파트너스 필수 대가성 문구 (공정위 기준 · 표준 문구 그대로)
COUPANG_DISCLOSURE = (
    "이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다."
)

# 쿠팡 파트너스 대가성 안내 (푸터) — 표준 문구 + 가격·출처 안내
DISCLOSURE = (
    COUPANG_DISCLOSURE + " "
    "가격과 판매 조건은 기준 시점에 확인한 값이며, 실제 결제 가격은 판매처에서 달라질 수 있습니다. "
    "본 사이트의 수치는 제조사 공식 발표와 한국소비자원 시험 결과 등 공개 자료를 출처와 함께 표기합니다."
)

# 쿠팡 파트너스 승인 링크 (2026-12-26 발급 · 전부 link.coupang.com/a/... · lptag=AF4104738)
# 주의: 상품 상세 직링크가 아니라 상품명 검색 결과로 넘어가는 변환 링크다.
# link: link.coupang.com/a/ 코드 · name: 표기 상품명 · price: 본문 확인가 · query: 링크 검색어
PARTNER_PRODUCTS = {
    "airpods-pro-3": {
        "name": "애플 에어팟 프로 3",
        "price": "272,290원~",
        "meta": "12/24 정품 최저",
        "link": "https://link.coupang.com/a/jMNoZKL7bE",
        "query": "애플 에어팟 프로3",
    },
    "buds4-pro": {
        "name": "삼성 갤럭시 버즈4 프로",
        "price": "308,410원~",
        "meta": "12/18 정품 최저",
        "link": "https://link.coupang.com/a/jMNqazpQ84",
        "query": "삼성전자 갤럭시 버즈4 프로",
    },
    "buds3-pro": {
        "name": "삼성 갤럭시 버즈3 프로",
        "price": "215,000원~",
        "meta": "12/24 정품 최저",
        "link": "https://link.coupang.com/a/jMNqYB1m8a",
        "query": "삼성전자 갤럭시 버즈3 프로",
    },
    "dyson-gen5": {
        "name": "다이슨 Gen5 디텍트 컴플리트",
        "price": "999,990원~",
        "meta": "12/12 다나와 최저",
        "link": "https://link.coupang.com/a/jMNrOtJthQ",
        "query": "다이슨 Gen5 디텍트 컴플리트",
    },
    "lg-a9s-ax9984ge": {
        "name": "LG 코드제로 A9S (AX9984GE)",
        "price": "1,171,990원~",
        "meta": "12/24 에누리 최저",
        "link": "https://link.coupang.com/a/jMNsrUpDz2",
        "query": "LG 코드제로 A9S AX9984GE",
    },
    "lg-a9s-ax947awe": {
        "name": "LG 코드제로 A9S (AX947AWE)",
        "price": "1,159,000원~",
        "meta": "12/24 G마켓 최저",
        "link": "https://link.coupang.com/a/jMNs1F9CP6",
        "query": "LG 코드제로 A9S AX947AWE",
    },
    "dyson-hd15": {
        "name": "다이슨 슈퍼소닉 HD15",
        "price": "341,050원~",
        "meta": "12/23 다나와 최저",
        "link": "https://link.coupang.com/a/jMNtAUBodg",
        "query": "다이슨 슈퍼소닉 HD15",
    },
    "logitech-k380s": {
        "name": "로지텍 K380s",
        "price": "35,600원",
        "meta": "12/21 쿠팡",
        "link": "https://link.coupang.com/a/jMNt5xwjXE",
        "query": "로지텍 K380s",
    },
    "xiaomi-light-1s": {
        "name": "샤오미 미지아 모니터 조명 1S",
        "price": "38,370원",
        "meta": "11/30 쿠팡",
        "link": "https://link.coupang.com/a/jMNuI7ZLHw",
        "query": "샤오미 미지아 모니터 조명 1S",
    },
    "logitech-g304": {
        "name": "로지텍 G304 LIGHTSPEED",
        "price": "28,070원",
        "meta": "12/24 쿠팡",
        "link": "https://link.coupang.com/a/jMNvAhWW5c",
        "query": "로지텍 G304 LIGHTSPEED",
    },
    "belkin-70w": {
        "name": "벨킨 부스트차지 프로 70W 3포트",
        "price": "43,400원",
        "meta": "12월 다나와 최저",
        "link": "https://link.coupang.com/a/jMNwaj4wdE",
        "query": "벨킨 부스트차지 프로 70W 3포트",
    },
}

# 쿠팡 파트너스 공식 다이나믹 배너 (2026-12-26 partners.coupang.com에서 발급)
# 카테고리 베스트 · 가전디지털 · 캐러셀 · 실물 상품 사진 + 실시간 가격 + AF4104738 트래킹.
# 개별 11종 상품별 위젯은 파트너 최종 승인 후 같은 자리에서 교체한다.
COUPANG_WIDGET = {
    "id": "1072538",
    "template": "carousel",
    "tracking_code": "AF4104738",
    "title": "쿠팡 실시간 가전·디지털 인기상품",
    "eyebrow": "LIVE DEALS · COUPANG",
    "sub": "쿠팡 가전디지털 카테고리 인기상품을 실시간으로 불러옵니다 · 가격·재고는 쿠팡에서 확인",
    "note": "위 위젯은 쿠팡 파트너스 공식 다이나믹 배너(가전디지털 카테고리 베스트)로, 특정 상품 추천이 아닙니다.",
    "height_desktop": 140,
    "height_mobile": 96,
}

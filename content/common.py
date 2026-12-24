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

# 쿠팡 파트너스 대가성 문구 (공정위 기준)
DISCLOSURE = (
    "SPECCUT은 쿠팡 파트너스 활동의 일환으로 일정액의 수수료를 제공받을 수 있습니다. "
    "가격과 판매 조건은 기준 시점에 확인한 값이며, 실제 결제 가격은 판매처에서 달라질 수 있습니다. "
    "본 사이트의 수치는 제조사 공식 발표와 한국소비자원 시험 결과 등 공개 자료를 출처와 함께 표기합니다."
)

# -*- coding: utf-8 -*-
"""SPECCUT (스펙컷) 정적 사이트 빌더.

사용법:  python3 build.py
출력:    work/channel-tech/site/  (index.html, posts/*.html, sitemap.xml, robots.txt, assets/)
채널명·태그라인·도메인·쿠팡 파트너 ID는 content/common.py의 CONFIG에서 일괄 변경한다.
"""
import html
import json
import os
import re
import shutil

from content import (
    CONFIG, BRANDS, CURATIONS, ALL_FILTERS, FILTER_LABEL, DISCLOSURE, ARTICLES,
)
from content.common import COUPANG_DISCLOSURE, PARTNER_PRODUCTS, COUPANG_WIDGET

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(ROOT, "site")
STATIC = os.path.join(ROOT, "static")
TODAY = CONFIG["published"]  # 2026-12-24


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def kr_date(iso: str) -> str:
    y, m, d = iso.split("-")
    return f"{y}.{m}.{d}"


def strip_tags(s: str) -> str:
    return re.sub(r"<[^>]+>", "", s).strip()


def count_label(n: int) -> str:
    return f"{n}편"


# ---------------------------------------------------------------- brand mark
BRAND_MARK_SVG = (
    '<svg class="brand-mark-svg" viewBox="0 0 32 32" aria-hidden="true">'
    '<rect width="32" height="32" rx="2" fill="var(--ink)"/>'
    '<path d="M22.5 10.5H14c-2.4 0-4.2 1.8-4.2 4s1.8 4 4.2 4h3.5c1 0 1.8.7 1.8 1.6s-.8 1.6-1.8 1.6H9.5" '
    'fill="none" stroke="var(--bg)" stroke-width="3.2" stroke-linecap="round"/>'
    '<path d="M25.5 6 18.5 26" stroke="var(--bg)" stroke-width="2" stroke-linecap="round" opacity=".92"/>'
    '</svg>'
)

# ---------------------------------------------------------------- visuals
def _viz_earbuds() -> str:
    return """
<svg class="viz-svg" viewBox="0 0 480 230" role="img" aria-label="무선이어폰 두 개와 음파를 추상화한 그래픽">
  <circle cx="392" cy="34" r="120" fill="var(--blue)" opacity=".13"/>
  <circle cx="72" cy="210" r="110" fill="var(--blue)" opacity=".10"/>
  <g opacity=".28" stroke="var(--blue)" stroke-width="1">
    <path d="M0 46h480M0 92h480M0 138h480M0 184h480M60 0v230M120 0v230M180 0v230M240 0v230M300 0v230M360 0v230M420 0v230"/>
  </g>
  <!-- sound waves -->
  <g fill="none" stroke="var(--blue)" stroke-width="3.5" stroke-linecap="round">
    <path d="M118 84c-12 10-18 20-18 31s6 21 18 31" opacity=".55"/>
    <path d="M100 70c-19 15-28 30-28 45s9 30 28 45" opacity=".35"/>
    <path d="M362 84c12 10 18 20 18 31s-6 21-18 31" opacity=".55"/>
    <path d="M380 70c19 15 28 30 28 45s-9 30-28 45" opacity=".35"/>
  </g>
  <!-- left earbud -->
  <g transform="translate(176 112) rotate(-14)">
    <rect x="-17" y="-6" width="34" height="96" rx="17" fill="var(--ink)" opacity=".9"/>
    <rect x="-11" y="14" width="22" height="44" rx="11" fill="var(--viz-c)" opacity=".55"/>
    <ellipse cx="0" cy="-34" rx="42" ry="37" fill="var(--viz-c)" stroke="var(--ink)" stroke-opacity=".22" stroke-width="2"/>
    <ellipse cx="-8" cy="-38" rx="17" ry="14" fill="var(--ink)" opacity=".88"/>
    <circle cx="6" cy="-52" r="4.5" fill="var(--blue)"/>
  </g>
  <!-- right earbud -->
  <g transform="translate(304 112) rotate(14)">
    <rect x="-17" y="-6" width="34" height="96" rx="17" fill="var(--ink)" opacity=".9"/>
    <rect x="-11" y="14" width="22" height="44" rx="11" fill="var(--viz-c)" opacity=".55"/>
    <ellipse cx="0" cy="-34" rx="42" ry="37" fill="var(--viz-c)" stroke="var(--ink)" stroke-opacity=".22" stroke-width="2"/>
    <ellipse cx="8" cy="-38" rx="17" ry="14" fill="var(--ink)" opacity=".88"/>
    <circle cx="-6" cy="-52" r="4.5" fill="var(--blue)"/>
  </g>
</svg>
"""


def _viz_appliance() -> str:
    return """
<svg class="viz-svg" viewBox="0 0 480 230" role="img" aria-label="드라이기와 무선청소기를 추상화한 그래픽">
  <circle cx="86" cy="42" r="110" fill="var(--blue)" opacity=".12"/>
  <circle cx="410" cy="200" r="120" fill="var(--blue)" opacity=".10"/>
  <g opacity=".28" stroke="var(--blue)" stroke-width="1">
    <path d="M0 46h480M0 92h480M0 138h480M0 184h480M60 0v230M120 0v230M180 0v230M240 0v230M300 0v230M360 0v230M420 0v230"/>
  </g>
  <!-- hair dryer -->
  <g transform="translate(130 110)">
    <circle cx="0" cy="-18" r="50" fill="var(--viz-c)" stroke="var(--ink)" stroke-opacity=".22" stroke-width="2"/>
    <circle cx="0" cy="-18" r="24" fill="none" stroke="var(--blue)" stroke-width="4" opacity=".8"/>
    <circle cx="0" cy="-18" r="8" fill="var(--blue)"/>
    <rect x="-24" y="18" width="48" height="92" rx="20" fill="var(--ink)" opacity=".9"/>
    <rect x="-11" y="36" width="22" height="30" rx="9" fill="var(--viz-c)" opacity=".6"/>
    <circle cx="-8" cy="80" r="4" fill="var(--viz-c)" opacity=".8"/>
    <circle cx="8" cy="80" r="4" fill="var(--blue)"/>
  </g>
  <!-- air lines from dryer -->
  <g fill="none" stroke="var(--blue)" stroke-width="3.5" stroke-linecap="round" opacity=".6">
    <path d="M196 82c18-10 36-10 54 0"/>
    <path d="M200 100c22-8 44-8 66 0"/>
    <path d="M196 118c18 10 36 10 54 0"/>
  </g>
  <!-- cordless stick vacuum -->
  <g transform="translate(350 108)">
    <rect x="-8" y="-96" width="16" height="150" rx="8" fill="var(--ink)" opacity=".9" transform="rotate(12)"/>
    <rect x="-14" y="-118" width="70" height="26" rx="13" fill="var(--viz-c)" stroke="var(--ink)" stroke-opacity=".22" stroke-width="2" transform="rotate(12)"/>
    <rect x="-16" y="52" width="84" height="22" rx="11" fill="var(--ink)" opacity=".9"/>
    <rect x="8" y="36" width="34" height="20" rx="8" fill="var(--blue)"/>
    <circle cx="30" cy="-100" r="13" fill="var(--blue)" opacity=".9"/>
  </g>
  <!-- W vs Pa bars -->
  <g transform="translate(224 186)">
    <rect x="0" y="-10" width="150" height="8" rx="4" fill="var(--ink)" opacity=".14"/>
    <rect x="0" y="-10" width="34" height="8" rx="4" fill="var(--blue)"/>
    <rect x="0" y="8" width="150" height="8" rx="4" fill="var(--ink)" opacity=".14"/>
    <rect x="0" y="8" width="118" height="8" rx="4" fill="var(--ink)" opacity=".55"/>
  </g>
</svg>
"""


def _viz_desk() -> str:
    return """
<svg class="viz-svg" viewBox="0 0 480 230" role="img" aria-label="책상 위 키보드·모니터 조명·마우스·충전기를 추상화한 그래픽">
  <circle cx="400" cy="40" r="110" fill="var(--blue)" opacity=".12"/>
  <circle cx="64" cy="200" r="110" fill="var(--blue)" opacity=".10"/>
  <g opacity=".28" stroke="var(--blue)" stroke-width="1">
    <path d="M0 46h480M0 92h480M0 138h480M0 184h480M60 0v230M120 0v230M180 0v230M240 0v230M300 0v230M360 0v230M420 0v230"/>
  </g>
  <!-- desk line -->
  <rect x="34" y="186" width="412" height="5" rx="2.5" fill="var(--ink)" opacity=".28"/>
  <!-- monitor light bar glow -->
  <g transform="translate(240 62)">
    <rect x="-168" y="0" width="336" height="24" rx="12" fill="var(--ink)" opacity=".92"/>
    <rect x="-152" y="24" width="304" height="46" rx="8" fill="var(--blue)" opacity=".16"/>
    <path d="M-146 28h292l-30 34h-232z" fill="var(--blue)" opacity=".14"/>
    <circle cx="-140" cy="12" r="4.5" fill="var(--blue)"/>
  </g>
  <!-- keyboard -->
  <g transform="translate(136 156)">
    <rect x="-98" y="-16" width="196" height="52" rx="14" fill="var(--viz-c)" stroke="var(--ink)" stroke-opacity=".25" stroke-width="2"/>
    <g fill="var(--ink)" opacity=".62">
      <rect x="-82" y="-4" width="18" height="10" rx="3"/><rect x="-58" y="-4" width="18" height="10" rx="3"/><rect x="-34" y="-4" width="18" height="10" rx="3"/><rect x="-10" y="-4" width="18" height="10" rx="3"/><rect x="14" y="-4" width="18" height="10" rx="3"/><rect x="38" y="-4" width="18" height="10" rx="3"/><rect x="62" y="-4" width="18" height="10" rx="3"/>
      <rect x="-74" y="12" width="148" height="10" rx="3"/>
    </g>
    <rect x="-40" y="16" width="80" height="4" rx="2" fill="var(--blue)"/>
  </g>
  <!-- mouse -->
  <g transform="translate(306 166)">
    <rect x="-24" y="-38" width="48" height="76" rx="24" fill="var(--viz-c)" stroke="var(--ink)" stroke-opacity=".25" stroke-width="2"/>
    <path d="M0 -38v30" stroke="var(--ink)" stroke-opacity=".3" stroke-width="2"/>
    <rect x="-5" y="-28" width="10" height="16" rx="5" fill="var(--blue)"/>
  </g>
  <!-- charger -->
  <g transform="translate(396 154)">
    <rect x="-30" y="-32" width="60" height="70" rx="14" fill="var(--ink)" opacity=".92"/>
    <rect x="-17" y="-18" width="14" height="8" rx="3" fill="var(--viz-c)" opacity=".8"/>
    <rect x="3" y="-18" width="14" height="8" rx="3" fill="var(--viz-c)" opacity=".8"/>
    <path d="M4 2 -10 20h10l-4 14 16-20H2z" fill="var(--blue)"/>
  </g>
</svg>
"""


VIZ = {"earbuds": _viz_earbuds, "appliance": _viz_appliance, "desk": _viz_desk}


# ---------------------------------------------------------------- shared parts
THEME_INIT = (
    "(function(){try{var t=localStorage.getItem('speccut-theme');"
    "if(t==='light'||t==='dark'){document.documentElement.setAttribute('data-theme',t);}}catch(e){}})();"
)


def head(title, desc, rel, canonical, jsonld, og_type="website"):
    ld = json.dumps(jsonld, ensure_ascii=False).replace("</", "<\\/")
    return (
        "<!doctype html>\n"
        '<html lang="ko">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        f"<title>{esc(title)}</title>\n"
        f'<meta name="description" content="{esc(desc)}">\n'
        '<meta name="theme-color" content="#FFFFFF" media="(prefers-color-scheme: light)">\n'
        '<meta name="theme-color" content="#0E0F11" media="(prefers-color-scheme: dark)">\n'
        '<meta name="robots" content="index,follow">\n'
        '<meta name="google-site-verification" content="5RvsvsR64VHCj_TL8sM86ozY5esU7T32fuI7zP2XYZs">\n'
        '<meta name="naver-site-verification" content="ee0d6a6a05c3c4f27ab85a658deb6623bc2fd6d7">\n'
        f'<link rel="canonical" href="{esc(canonical)}">\n'
        f'<meta property="og:type" content="{og_type}">\n'
        f'<meta property="og:site_name" content="{esc(CONFIG["brand"])}">\n'
        '<meta property="og:locale" content="ko_KR">\n'
        f'<meta property="og:title" content="{esc(title)}">\n'
        f'<meta property="og:description" content="{esc(desc)}">\n'
        f'<meta property="og:url" content="{esc(canonical)}">\n'
        '<meta name="twitter:card" content="summary">\n'
        f'<meta name="twitter:title" content="{esc(title)}">\n'
        f'<meta name="twitter:description" content="{esc(desc)}">\n'
        f'<link rel="icon" href="{rel}favicon.svg" type="image/svg+xml">\n'
        f'<link rel="stylesheet" href="{rel}assets/style.css">\n'
        f"<script>{THEME_INIT}</script>\n"
        f'<script type="application/ld+json">{ld}</script>\n'
        "</head>\n"
    )


def header(home_href: str) -> str:
    return f"""
<a class="skip" href="#main">본문으로 건너뛰기</a>
<header class="site-header">
  <div class="header-inner">
    <a class="brand" href="{home_href}" aria-label="{esc(CONFIG['brand'])} 홈">
      <span class="brand-mark">{BRAND_MARK_SVG}</span>
      <span class="brand-text">
        <span class="brand-name">{esc(CONFIG['brand'])}</span>
        <span class="brand-sub">{esc(CONFIG['brand_ko'])} · {esc(CONFIG['tagline'])}, 테크 &amp; 가전 매거진</span>
      </span>
    </a>
    <nav class="nav" aria-label="주요 메뉴">
      <a href="{home_href}#articles">전체 글</a>
      <a href="{home_href}#brands">브랜드관</a>
      <a href="{home_href}#about">소개</a>
    </nav>
    <button class="theme-btn" type="button" data-theme-toggle aria-label="테마 전환(라이트/다크)" title="테마 전환">
      <svg class="ico-moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20.5 14.2A8.4 8.4 0 0 1 9.8 3.5a8.5 8.5 0 1 0 10.7 10.7Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>
      <svg class="ico-sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 2.5v2.3M12 19.2v2.3M2.5 12h2.3M19.2 12h2.3M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M18.7 5.3l-1.6 1.6M6.9 17.1l-1.6 1.6" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>
    </button>
  </div>
</header>
"""


def aff_bar() -> str:
    """Page-top Coupang Partners disclosure bar (shown on every page with affiliate links)."""
    return f"""
<div class="aff-bar" role="note" aria-label="쿠팡 파트너스 대가성 안내">
  <div class="container aff-bar-inner">
    <span class="aff-bar-tag">광고</span>
    <p>{esc(COUPANG_DISCLOSURE)}</p>
  </div>
</div>
"""


def buy_link(key: str, label: str = "쿠팡 가격 확인") -> str:
    p = PARTNER_PRODUCTS[key]
    return (
        '<div class="buy-inline-wrap"><a class="buy-link" '
        f'href="{esc(p["link"])}" target="_blank" rel="noopener nofollow sponsored" '
        f'data-coupang-link="{esc(key)}">{esc(label)} <span aria-hidden="true">↗</span></a></div>'
    )


def buy_box(keys, title: str, note: str = "") -> str:
    pid = esc(CONFIG["coupang_partner_id"])
    rows = ""
    for k in keys:
        p = PARTNER_PRODUCTS[k]
        rows += f"""
  <li class="buy-item">
    <div class="buy-info">
      <span class="buy-name">{esc(p['name'])}</span>
      <span class="buy-price">{esc(p['price'])} <em>{esc(p['meta'])}</em></span>
    </div>
    <a class="buy-link" href="{esc(p['link'])}" target="_blank" rel="noopener nofollow sponsored" data-coupang-link="{esc(k)}">쿠팡 가격 확인 <span aria-hidden="true">↗</span></a>
  </li>"""
    note_html = f'<span class="buy-box-note">{esc(note)}</span>' if note else ""
    return f"""
<div class="buy-box" data-affiliate="coupang" data-partner="{pid}">
  <div class="buy-box-head">
    <span class="buy-box-title">{esc(title)}</span>{note_html}
  </div>
  <ul class="buy-list">{rows}
  </ul>
  <p class="buy-box-disc">{esc(COUPANG_DISCLOSURE)} <span class="buy-box-sub">가격은 본문 확인일 기준 · 버튼을 누르면 쿠팡 검색 결과로 이동합니다.</span></p>
</div>
"""


BUY_RE = re.compile(r"<!--BUY:([a-z0-9\-]+(?:,[a-z0-9\-]+)*):(.*?)-->")
BUYLINK_RE = re.compile(r"<!--BUYLINK:([a-z0-9\-]+)-->")


def expand_buy_markers(body: str) -> str:
    for m in BUY_RE.finditer(body):
        for k in m.group(1).split(","):
            if k not in PARTNER_PRODUCTS:
                raise KeyError(f"unknown partner product key: {k}")
    for m in BUYLINK_RE.finditer(body):
        if m.group(1) not in PARTNER_PRODUCTS:
            raise KeyError(f"unknown partner product key: {m.group(1)}")
    body = BUY_RE.sub(lambda m: buy_box(m.group(1).split(","), m.group(2), note="본문 확인일 기준"), body)
    body = BUYLINK_RE.sub(lambda m: buy_link(m.group(1)), body)
    return body


def partner_hub() -> str:
    blocks = ""
    for a in ARTICLES:
        blocks += f"""
<div class="hub-group">
  <h3 class="hub-heading"><a href="posts/{a['slug']}.html">{esc(a['card_title'])}</a></h3>
  {buy_box(a["products"], "쿠팡 가격 확인", note="본문 확인일 기준")}
</div>"""
    return f"""
<section class="container section partner-hub" id="shop" aria-label="이번 호 상품 쿠팡 가격 확인">
  <div class="section-head">
    <div><p class="eyebrow">SHOP THE ISSUE</p><h2 class="section-title">이번 호에 다룬 상품 11종</h2></div>
    <p class="section-sub">쿠팡 파트너스 검색 링크 · 가격은 본문 확인일 기준</p>
  </div>
  {blocks}
</section>
"""


def live_picks(container: bool = True) -> str:
    """쿠팡 파트너스 공식 다이나믹 배너 (카테고리 베스트 · 가전디지털).

    실물 상품 사진·실시간 가격·AF4104738 트래킹이 쿠팡 공식 위젯 안에서 갱신된다(합법).
    개별 11종 상품 실사진 위젯은 파트너 최종 승인 후 이 자리에서 교체한다.
    """
    w = COUPANG_WIDGET
    cls = "container section live-picks" if container else "live-picks live-picks-inline"
    return f"""
<section class="{cls}" id="live" aria-label="{esc(w['title'])}">
  <div class="live-head">
    <div><p class="eyebrow">{esc(w['eyebrow'])}</p><h2 class="section-title">{esc(w['title'])}</h2></div>
    <p class="live-sub">{esc(w['sub'])}</p>
  </div>
  <div class="live-widget" data-coupang-widget="{esc(w['id'])}" data-template="{esc(w['template'])}" data-tracking="{esc(w['tracking_code'])}">
    <script src="https://ads-partners.coupang.com/g.js"></script>
    <script>(function(){{var h=window.matchMedia('(max-width: 639px)').matches?{int(w['height_mobile'])}:{int(w['height_desktop'])};new PartnersCoupang.G({{"id":{int(w['id'])},"template":"{esc(w['template'])}","trackingCode":"{esc(w['tracking_code'])}","width":"100%","height":h,"tsource":""}});}})();</script>
  </div>
  <p class="live-disc">{esc(COUPANG_DISCLOSURE)} <span class="live-disc-sub">{esc(w['note'])}</span></p>
</section>
"""


def footer(home_href: str) -> str:
    return f"""
<footer class="site-footer">
  <div class="footer-inner">
    <div class="footer-brand">
      <a class="brand brand-footer" href="{home_href}">
        <span class="brand-mark">{BRAND_MARK_SVG}</span>
        <span class="brand-text"><span class="brand-name">{esc(CONFIG['brand'])}</span><span class="brand-sub">{esc(CONFIG['brand_ko'])} · {esc(CONFIG['tagline'])}, 테크 &amp; 가전 매거진</span></span>
      </a>
      <p class="footer-tagline">{esc(CONFIG['subtitle'])}<br>공식 자료와 시험 수치만으로 테크·가전을 비교합니다.</p>
    </div>
    <div class="footer-col">
      <h4>채널</h4>
      <a href="{home_href}#articles">발행 글</a>
      <a href="{home_href}#brands">브랜드관</a>
      <a href="{home_href}#curation">큐레이션</a>
    </div>
    <div class="footer-col">
      <h4>안내</h4>
      <a href="mailto:{esc(CONFIG['contact_email'])}">문의하기</a>
      <span>발행일 {kr_date(CONFIG['published'])}</span>
      <span>유료 API·결제 ₩0</span>
    </div>
    <div class="disclosure" id="disclosure">
      <span class="disclosure-label">대가성 안내 · 공정위 표시</span>
      <p>{esc(DISCLOSURE)}</p>
      <p>문의: <a href="mailto:{esc(CONFIG['contact_email'])}">{esc(CONFIG['contact_email'])}</a> · 제휴 파트너 ID: <span class="mono">{esc(CONFIG['coupang_partner_id'])}</span></p>
    </div>
    <p class="copyright">© 2026 {esc(CONFIG['brand'])} ({esc(CONFIG['brand_ko'])}). All rights reserved.</p>
  </div>
</footer>
"""


def filter_options() -> dict:
    opts = {}
    for a in ARTICLES:
        for f in a["filters"]:
            opts.setdefault(f, 0)
            opts[f] += 1
    return opts


# ---------------------------------------------------------------- home page
def render_card(a, home="", lead=False):
    facts = "".join(f'<span class="fact">{esc(x)}</span>' for x in a["key_facts"])
    tags = "".join(f'<span class="tag">{esc(t)}</span>' for t in a["tags"])
    fl = " ".join(a["filters"])
    return f"""
<article class="article-card{' card-lead' if lead else ''}" data-article="{esc(a['slug'])}" data-filters="{esc(fl)}">
  <div class="card-body">
    <div class="card-kicker"><span class="kicker-text">{esc(a['kicker'])}</span>{tags}</div>
    <h3 class="card-title"><a href="posts/{a['slug']}.html">{esc(a['card_title'])}</a></h3>
    <p class="card-dek">{esc(a['dek'])}</p>
    <div class="card-facts">{facts}</div>
    <div class="card-meta">
      <span>{kr_date(a['published'])} · 읽는 시간 {a['read_min']}분</span>
      <span class="card-more" aria-hidden="true">읽기 →</span>
    </div>
  </div>
</article>"""


def render_home():
    cfg = CONFIG
    base = cfg["base_url"].rstrip("/")
    opts = filter_options()
    total_sources = sum(len(a["sources"]) for a in ARTICLES)

    # filter pills
    brand_pills = f'<button class="pill" type="button" data-filter="all" aria-pressed="true">전체 <span class="cnt">{len(ARTICLES)}</span></button>'
    for b in BRANDS:
        n = opts.get(b["key"], 0)
        if n == 0:
            continue  # 글이 0편인 빈 탭은 숨김 — 글이 추가되면 빌드 시 자동으로 다시 보인다
        brand_pills += (
            f'<button class="pill" type="button" data-filter="{b["key"]}" aria-pressed="false">'
            f'{esc(b["label"])} <span class="cnt">{n}</span></button>'
        )
    cur_pills = ""
    for c in CURATIONS:
        n = opts.get(c["key"], 0)
        if n == 0:
            continue  # 글이 0편인 빈 탭은 숨김 — 글이 추가되면 빌드 시 자동으로 다시 보인다
        cur_pills += (
            f'<button class="pill" type="button" data-filter="{c["key"]}" aria-pressed="false">'
            f'<span aria-hidden="true">{c["emoji"]}</span> {esc(c["label"])} <span class="cnt">{n}</span></button>'
        )

    cards = "\n".join(render_card(a, lead=(i == 0)) for i, a in enumerate(ARTICLES))

    brand_tiles = ""
    for b in BRANDS:
        n = opts.get(b["key"], 0)
        if n == 0:
            continue  # 글이 0편인 빈 탭은 숨김
        soon = "" if n else " is-soon"
        meta = f"글 {n}편" if n else "첫 글 준비 중"
        brand_tiles += (
            f'<button class="dir-tile{soon}" type="button" data-filter-jump="{b["key"]}">'
            f'<span class="dir-mono">{esc(b["mono"])}</span>'
            f'<span class="dir-name">{esc(b["label"])}</span>'
            f'<span class="dir-note">{esc(b["note"])}</span>'
            f'<span class="dir-meta">{meta}</span></button>'
        )
    cur_tiles = ""
    for c in CURATIONS:
        n = opts.get(c["key"], 0)
        if n == 0:
            continue  # 글이 0편인 빈 탭은 숨김
        soon = "" if n else " is-soon"
        meta = f"글 {n}편" if n else "첫 글 준비 중"
        cur_tiles += (
            f'<button class="dir-tile{soon}" type="button" data-filter-jump="{c["key"]}">'
            f'<span class="dir-emoji" aria-hidden="true">{c["emoji"]}</span>'
            f'<span class="dir-name">{esc(c["label"])}</span>'
            f'<span class="dir-note">{esc(c["en"])} · {esc(c["note"])}</span>'
            f'<span class="dir-meta">{meta}</span></button>'
        )

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "name": cfg["brand"],
                "alternateName": cfg["brand_ko"],
                "url": base + "/",
                "description": cfg["description"],
                "inLanguage": "ko",
                "publisher": {"@type": "Organization", "name": cfg["brand"], "url": base + "/"},
            },
            {
                "@type": "ItemList",
                "name": f"{cfg['brand']} 최신 글",
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": i + 1,
                        "url": f"{base}/posts/{a['slug']}.html",
                        "name": a["title"],
                    }
                    for i, a in enumerate(ARTICLES)
                ],
            },
        ],
    }

    return (
        head(
            f"{cfg['brand']} ({cfg['brand_ko']}) — {cfg['tagline']} · 테크 & 가전 매거진",
            cfg["description"],
            "",
            base + "/",
            jsonld,
        )
        + header("index.html")
        + aff_bar()
        + f"""
<main id="main">
  <section class="hero container">
    <p class="hero-kicker">TECH &amp; APPLIANCE — VOL.01 · {kr_date(TODAY)}</p>
    <h1 class="hero-title">거품 빼고,<br><span class="cut">스펙만.</span></h1>
    <p class="hero-desc">공식 스펙과 시험 수치만으로 테크·가전을 비교합니다. 큰 숫자 뒤에 숨은 단위와 조건까지 함께 읽습니다.</p>
  </section>

  <section class="container section" id="articles">
    <div class="section-head">
      <div><p class="eyebrow">LATEST</p><h2 class="section-title">이번 주 스펙컷</h2></div>
      <p class="section-sub" id="filterCount" aria-live="polite">전체 {len(ARTICLES)}편</p>
    </div>
    <div class="filter-panel pill-row" role="group" aria-label="브랜드·큐레이션 필터">{brand_pills}{cur_pills}</div>
    <div class="article-grid" id="articleGrid">
{cards}
    </div>
    <div class="empty-state" id="emptyState" hidden>
      <p class="empty-title">이 카테고리는 첫 글을 준비 중입니다.</p>
      <p class="empty-desc">다른 브랜드·큐레이션을 눌러 발행된 글을 보거나, '전체'로 돌아가세요.</p>
      <button class="btn-ghost" type="button" data-filter-reset>전체 글 보기</button>
    </div>
  </section>

  <section class="container section" id="brands">
    <div class="section-head">
      <div><p class="eyebrow">DIRECTORY</p><h2 class="section-title">브랜드관 &amp; 큐레이션</h2></div>
      <p class="section-sub">큰 기업은 브랜드별로, 중소·인디는 감도 있게</p>
    </div>
    <h3 class="dir-heading">대기업 브랜드관 <span>스테디셀러 · 신제품 태그로 구분</span></h3>
    <div class="dir-grid">{brand_tiles}</div>
    <h3 class="dir-heading" id="curation">중소·인디 큐레이션관 <span>감도 있게 골라 담은 이름</span></h3>
    <div class="dir-grid dir-grid-3">{cur_tiles}</div>
  </section>

  <section class="container section" id="about">
    <div class="section-head">
      <div><p class="eyebrow">HOW WE WRITE</p><h2 class="section-title">스펙컷은 이렇게 씁니다</h2></div>
    </div>
    <div class="principle-grid">
      <div class="principle-card"><h3><span class="principle-no">01</span> 공식 자료만</h3><p>제조사 공식 사양, 한국소비자원 시험 결과, 가격비교 사이트 실판매가만 사용합니다. 가짜 후기·임의 평점은 쓰지 않습니다.</p></div>
      <div class="principle-card"><h3><span class="principle-no">02</span> 단점까지</h3><p>좋은 점만 나열하지 않습니다. 무게·소음·출력 분배·A/S 조건처럼 사기 전에 알아야 할 아쉬운 점을 함께 적습니다.</p></div>
      <div class="principle-card"><h3><span class="principle-no">03</span> 가격은 날짜와 함께</h3><p>모든 가격에 확인 날짜를 붙입니다. 가격은 매일 바뀌므로 결제 전 판매 페이지에서 다시 확인하도록 안내합니다.</p></div>
    </div>
  </section>

  {partner_hub()}

  {live_picks()}
</main>
"""
        + footer("index.html")
        + """
<script src="assets/app.js" defer></script>
</body>
</html>
"""
    )


# ---------------------------------------------------------------- article page
def build_toc(body_html: str):
    items = []
    for m in re.finditer(r'<h2 id="([^"]+)">(.*?)</h2>', body_html, flags=re.S):
        text = re.sub(r"^\d+\.\s*", "", strip_tags(m.group(2)))
        items.append((m.group(1), text))
    items.append(("faq", "자주 묻는 질문"))
    items.append(("sources", "출처"))
    return items


def render_faq(a) -> str:
    if not a["faq"]:
        return ""
    rows = "".join(
        f'<details class="faq-item"><summary>{esc(x["q"])}</summary><p>{esc(x["a"])}</p></details>'
        for x in a["faq"]
    )
    return f"""
<h2 id="faq">자주 묻는 질문</h2>
<div class="faq-list">{rows}</div>
"""


def render_sources(a) -> str:
    rows = "".join(
        f'<li><a href="{esc(s["url"])}" target="_blank" rel="noopener nofollow">{esc(s["label"])}</a>'
        f'<span class="src-url">{esc(s["url"])}</span></li>'
        for s in a["sources"]
    )
    return f"""
<h2 id="sources">출처 · 참고 자료</h2>
<ol class="sources-list">{rows}</ol>
<p class="note">모든 수치는 위 자료에서 2026년 12월 24일 전후로 확인한 값입니다. 가격은 판매처·시점에 따라 달라집니다.</p>
"""


def render_related(cur):
    others = [a for a in ARTICLES if a["slug"] != cur["slug"]]
    cards = ""
    for a in others:
        cards += f"""
<article class="related-card">
  <a class="related-viz viz-{a['hero_kind']}" href="{a['slug']}.html" tabindex="-1" aria-hidden="true">{VIZ[a['hero_kind']]()}</a>
  <div class="related-body">
    <span class="card-kicker">{esc(a['kicker'])}</span>
    <h3><a href="{a['slug']}.html">{esc(a['card_title'])}</a></h3>
    <p>{esc(a['key_facts'][0])} · 읽는 시간 {a['read_min']}분</p>
  </div>
</article>"""
    return f"""
<section class="related" aria-label="관련 글">
  <div class="section-head"><div><p class="eyebrow">NEXT</p><h2 class="section-title">이어서 읽기</h2></div></div>
  <div class="related-grid">{cards}</div>
</section>
"""


def render_article(a):
    cfg = CONFIG
    base = cfg["base_url"].rstrip("/")
    canonical = f"{base}/posts/{a['slug']}.html"
    rel = "../"
    toc = build_toc(a["body"])
    toc_html = "".join(f'<a href="#{tid}">{esc(t)}</a>' for tid, t in toc)
    summary_html = "".join(f"<li>{s}</li>" for s in a["summary"])
    tags_html = "".join(f'<span class="tag">{esc(t)}</span>' for t in a["tags"])

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "headline": a["title"],
                "description": a["dek"],
                "datePublished": a["published"],
                "dateModified": a["updated"],
                "inLanguage": "ko",
                "articleSection": a["kicker"],
                "keywords": ", ".join(a["tags"] + [FILTER_LABEL.get(f, f) for f in a["filters"]]),
                "author": {"@type": "Organization", "name": cfg["brand"], "url": base + "/"},
                "publisher": {"@type": "Organization", "name": cfg["brand"], "url": base + "/"},
                "mainEntityOfPage": canonical,
                "isAccessibleForFree": True,
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": cfg["brand"], "item": base + "/"},
                    {"@type": "ListItem", "position": 2, "name": a["card_title"], "item": canonical},
                ],
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": q["a"]}}
                    for q in a["faq"]
                ],
            },
        ],
    }

    body_with_tail = expand_buy_markers(a["body"]) + render_faq(a) + render_sources(a)

    return (
        head(
            f"{a['title']} | {cfg['brand']} {cfg['brand_ko']}",
            a["dek"],
            rel,
            canonical,
            jsonld,
            og_type="article",
        )
        + header("../index.html")
        + aff_bar()
        + f"""
<div class="progress" id="progress" aria-hidden="true"></div>
<main id="main">
  <article class="article container">
    <nav class="breadcrumb" aria-label="브레드크럼">
      <a href="../index.html">{esc(cfg['brand'])}</a><span aria-hidden="true">/</span>
      <span>{esc(a['kicker'])}</span>
    </nav>
    <header class="article-head">
      <div class="kicker-row">
        <span class="pill-tag pill-brand">{esc(a['kicker'])}</span>
        {tags_html}
      </div>
      <h1 class="article-title">{esc(a['title'])}</h1>
      <p class="article-dek">{esc(a['dek'])}</p>
      <div class="article-meta">
        <span>발행 {kr_date(a['published'])}</span><span>읽는 시간 {a['read_min']}분</span><span>공식 자료 {len(a['sources'])}건</span>
      </div>
      <div class="article-viz viz-{a['hero_kind']}">{VIZ[a['hero_kind']]()}</div>
    </header>

    <div class="article-body">
      <section class="summary-box" aria-label="3줄 요약">
        <span class="summary-label">3줄 요약</span>
        <ol>{summary_html}</ol>
      </section>

      <nav class="toc" aria-label="목차"><span class="toc-label">목차</span>{toc_html}</nav>

      <div class="prose">
{body_with_tail}
      </div>

      {buy_box(a["products"], "이 글의 상품 — 쿠팡 가격 확인", note="본문 확인일 기준")}
      {live_picks(container=False)}
      {render_related(a)}

      <div class="back-home"><a class="btn-ghost" href="../index.html">← {esc(cfg['brand'])} 홈으로</a></div>
    </div>
  </article>
</main>
"""
        + footer("../index.html")
        + """
<script src="../assets/app.js" defer></script>
</body>
</html>
"""
    )


# ---------------------------------------------------------------- build
def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def build():
    # clean generated html (keep static assets copied fresh)
    if os.path.isdir(SITE):
        shutil.rmtree(SITE)
    os.makedirs(os.path.join(SITE, "posts"), exist_ok=True)
    os.makedirs(os.path.join(SITE, "assets"), exist_ok=True)

    # copy static
    for name in os.listdir(STATIC):
        src = os.path.join(STATIC, name)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(SITE, name), dirs_exist_ok=True)
        else:
            shutil.copy2(src, os.path.join(SITE, name))

    base = CONFIG["base_url"].rstrip("/")

    # home
    write(os.path.join(SITE, "index.html"), render_home())

    # posts
    for a in ARTICLES:
        write(os.path.join(SITE, "posts", f"{a['slug']}.html"), render_article(a))

    # sitemap
    urls = [f'  <url><loc>{base}/</loc><lastmod>{TODAY}</lastmod><changefreq>weekly</changefreq><priority>1.0</priority></url>']
    for a in ARTICLES:
        urls.append(
            f'  <url><loc>{base}/posts/{a["slug"]}.html</loc><lastmod>{a["updated"]}</lastmod>'
            f'<changefreq>monthly</changefreq><priority>0.8</priority></url>'
        )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls) + "\n</urlset>\n"
    )
    write(os.path.join(SITE, "sitemap.xml"), sitemap)

    robots = f"User-agent: *\nAllow: /\n\nSitemap: {base}/sitemap.xml\n"
    write(os.path.join(SITE, "robots.txt"), robots)

    # summary print
    print(f"[build] {CONFIG['brand']} ({CONFIG['brand_ko']}) → {SITE}")
    for p in ["index.html"] + [f"posts/{a['slug']}.html" for a in ARTICLES] + ["sitemap.xml", "robots.txt"]:
        fp = os.path.join(SITE, p)
        print(f"  - {p}  ({os.path.getsize(fp):,} bytes)")


if __name__ == "__main__":
    build()

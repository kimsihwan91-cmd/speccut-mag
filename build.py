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
    '<rect width="32" height="32" rx="9" fill="var(--blue-btn)"/>'
    '<path d="M22.5 10.5H14c-2.4 0-4.2 1.8-4.2 4s1.8 4 4.2 4h3.5c1 0 1.8.7 1.8 1.6s-.8 1.6-1.8 1.6H9.5" '
    'fill="none" stroke="#fff" stroke-width="3.2" stroke-linecap="round"/>'
    '<path d="M25.5 6 18.5 26" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity=".92"/>'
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
        '<meta name="theme-color" content="#F6F7F9" media="(prefers-color-scheme: light)">\n'
        '<meta name="theme-color" content="#0B0F17" media="(prefers-color-scheme: dark)">\n'
        '<meta name="robots" content="index,follow">\n'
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


def slot_html() -> str:
    pid = esc(CONFIG["coupang_partner_id"])
    return f"""
<aside class="slot" data-coupang-slot data-partner="{pid}" aria-label="제휴 링크 슬롯">
  <div class="slot-copy">
    <span class="slot-badge">PARTNER SLOT · 쿠팡 파트너스 <span class="mono">{pid}</span></span>
    <p class="slot-title">최저가 확인 링크 자리입니다</p>
    <p class="slot-desc">쿠팡 파트너스 승인·상품 링크 생성 후 이 슬롯에 실제 제휴 링크가 연결됩니다. (현재 MVP: 슬롯만 배치)</p>
  </div>
  <span class="slot-btn" aria-disabled="true">최저가 확인 →</span>
</aside>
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
  <a class="card-viz viz-{a['hero_kind']}" href="posts/{a['slug']}.html" tabindex="-1" aria-hidden="true">{VIZ[a['hero_kind']]()}</a>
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
        brand_pills += (
            f'<button class="pill" type="button" data-filter="{b["key"]}" aria-pressed="false">'
            f'{esc(b["label"])} <span class="cnt">{n}</span></button>'
        )
    cur_pills = ""
    for c in CURATIONS:
        n = opts.get(c["key"], 0)
        cur_pills += (
            f'<button class="pill" type="button" data-filter="{c["key"]}" aria-pressed="false">'
            f'<span aria-hidden="true">{c["emoji"]}</span> {esc(c["label"])} <span class="cnt">{n}</span></button>'
        )

    cards = "\n".join(render_card(a, lead=(i == 0)) for i, a in enumerate(ARTICLES))

    brand_tiles = ""
    for b in BRANDS:
        n = opts.get(b["key"], 0)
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
        + f"""
<main id="main">
  <section class="hero container">
    <div class="hero-panel">
      <div class="hero-copy">
        <span class="hero-kicker"><span class="dot" aria-hidden="true"></span> TECH &amp; APPLIANCE MAGAZINE · VOL.01</span>
        <h1 class="hero-title">거품 빼고,<br><span class="cut">스펙만.</span></h1>
        <p class="hero-desc">공식 스펙과 시험 수치만으로 테크·가전을 비교합니다. 큰 숫자 뒤에 숨은 단위와 조건까지 함께 읽습니다.</p>
        <div class="hero-actions">
          <a class="btn-primary" href="#articles">첫 글 3편 보기</a>
          <a class="btn-ghost" href="#brands">브랜드관 둘러보기</a>
        </div>
        <dl class="hero-stats">
          <div><dt>발행 글</dt><dd>{len(ARTICLES)}편</dd></div>
          <div><dt>브랜드·큐레이션</dt><dd>{len(BRANDS) + len(CURATIONS)}곳</dd></div>
          <div><dt>공식 자료 출처</dt><dd>{total_sources}건</dd></div>
        </dl>
      </div>
      <div class="hero-visual" aria-hidden="true">
        <div class="spec-card">
          <div class="spec-card-head"><span>SPEC SHEET</span><span class="spec-card-date">2026.12.24</span></div>
          <div class="spec-row"><span class="spec-name">에어팟 프로 3</span><span class="spec-val">272,290<small>원</small></span></div>
          <div class="spec-bar"><i style="width:74%"></i></div>
          <div class="spec-row"><span class="spec-name">갤럭시 버즈4 프로</span><span class="spec-val">308,410<small>원</small></span></div>
          <div class="spec-bar"><i style="width:84%; background:var(--ink)"></i></div>
          <div class="spec-divider"></div>
          <div class="spec-mini-row"><span class="spec-mini-k">Pa 48,000</span><span class="spec-arrow">→</span><span class="spec-mini-v">실제 58~160W</span></div>
          <div class="spec-mini-row"><span class="spec-mini-k">1,600W</span><span class="spec-arrow">→</span><span class="spec-mini-v">열풍 52~85°C</span></div>
        </div>
      </div>
    </div>
  </section>

  <section class="container section" id="articles">
    <div class="section-head">
      <div><p class="eyebrow">LATEST</p><h2 class="section-title">이번 주 스펙컷</h2></div>
      <p class="section-sub" id="filterCount" aria-live="polite">전체 {len(ARTICLES)}편</p>
    </div>
    <div class="filter-panel" role="group" aria-label="브랜드·큐레이션 필터">
      <div class="filter-row"><span class="filter-label">브랜드관</span>{brand_pills}</div>
      <div class="filter-row"><span class="filter-label">큐레이션</span>{cur_pills}</div>
    </div>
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
      <div class="principle-card"><span class="principle-no">01</span><h3>공식 자료만</h3><p>제조사 공식 사양, 한국소비자원 시험 결과, 가격비교 사이트 실판매가만 사용합니다. 가짜 후기·임의 평점은 쓰지 않습니다.</p></div>
      <div class="principle-card"><span class="principle-no">02</span><h3>단점까지</h3><p>좋은 점만 나열하지 않습니다. 무게·소음·출력 분배·A/S 조건처럼 사기 전에 알아야 할 아쉬운 점을 함께 적습니다.</p></div>
      <div class="principle-card"><span class="principle-no">03</span><h3>가격은 날짜와 함께</h3><p>모든 가격에 확인 날짜를 붙입니다. 가격은 매일 바뀌므로 결제 전 판매 페이지에서 다시 확인하도록 안내합니다.</p></div>
    </div>
  </section>

  <section class="container section">
    {slot_html()}
  </section>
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

    body_with_tail = a["body"] + render_faq(a) + render_sources(a)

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

      {slot_html()}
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

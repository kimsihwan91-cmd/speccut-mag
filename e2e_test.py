# -*- coding: utf-8 -*-
"""SPECCUT (스펙컷) — 정적 MVP 검증 + Playwright E2E (390px 모바일, 라이트/다크, 오프라인)."""
import os
import sys
import json
import time
import re
import threading
import functools
import http.server
import socketserver
import xml.etree.ElementTree as ET
from urllib.parse import urlparse

os.environ['LD_LIBRARY_PATH'] = '/workspace/work/chromedeps/sys/usr/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', '')
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(ROOT, 'site')
PORT = 8171
CH = '/workspace/work/chrome/chrome-headless-shell-linux64/chrome-headless-shell'
DL = '/workspace/downloads'
SHOTS = os.path.join(ROOT, '_shots')
os.makedirs(SHOTS, exist_ok=True)

SLUGS = [
    'airpods-pro-3-vs-buds4-pro-2026',
    'dryer-vacuum-spec-numbers-guide',
    'desk-value-picks-30k-50k',
]

RESULTS = []


SPECCUT_HTML = None
BUY_LINKS = {
    'airpods-pro-3': 'https://link.coupang.com/a/jMNoZKL7bE',
    'buds4-pro': 'https://link.coupang.com/a/jMNqazpQ84',
    'buds3-pro': 'https://link.coupang.com/a/jMNqYB1m8a',
    'dyson-gen5': 'https://link.coupang.com/a/jMNrOtJthQ',
    'lg-a9s-ax9984ge': 'https://link.coupang.com/a/jMNsrUpDz2',
    'lg-a9s-ax947awe': 'https://link.coupang.com/a/jMNs1F9CP6',
    'dyson-hd15': 'https://link.coupang.com/a/jMNtAUBodg',
    'logitech-k380s': 'https://link.coupang.com/a/jMNt5xwjXE',
    'xiaomi-light-1s': 'https://link.coupang.com/a/jMNuI7ZLHw',
    'logitech-g304': 'https://link.coupang.com/a/jMNvAhWW5c',
    'belkin-70w': 'https://link.coupang.com/a/jMNwaj4wdE',
}
ARTICLE_LINKS = {
    'airpods-pro-3-vs-buds4-pro-2026': ['airpods-pro-3', 'buds4-pro', 'buds3-pro'],
    'dryer-vacuum-spec-numbers-guide': ['dyson-gen5', 'lg-a9s-ax9984ge', 'lg-a9s-ax947awe', 'dyson-hd15'],
    'desk-value-picks-30k-50k': ['logitech-k380s', 'xiaomi-light-1s', 'logitech-g304', 'belkin-70w'],
}
DISCLOSURE_TEXT = '이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.'
WIDGET_ID = '1072538'
WIDGET_TRACKING = 'AF4104738'
WIDGET_G_JS = 'https://ads-partners.coupang.com/g.js'
WIDGET_TITLE = '쿠팡 실시간 가전·디지털 인기상품'


def is_coupang_widget_url(u):
    host = (urlparse(u).hostname or '').lower()
    return (host == 'coupang.com' or host.endswith('.coupang.com')
            or host.endswith('.coupangcdn.com') or host.endswith('.coupangcdn.net'))


def wait_widget(pg, timeout=25):
    """쿠팡 다이나믹 배너 iframe이 생기고 상품 실사진이 로드될 때까지 기다린다."""
    end = time.time() + timeout
    last = 0
    while time.time() < end:
        for fr in pg.frames:
            if 'ads-partners.coupang.com/widgets.html' in fr.url:
                try:
                    last = fr.evaluate("() => Array.from(document.images).filter(i => i.naturalWidth > 0 && i.getBoundingClientRect().width >= 40).length")
                    if last >= 2:
                        return fr, last
                except Exception:
                    pass
        pg.wait_for_timeout(400)
    return None, last


def widget_checks(pg, G, label, expect_h):
    fr, n = wait_widget(pg)
    check(G, f'쿠팡 다이나믹 배너 iframe 로드 + 상품 실사진 {n}장 · {label}', fr is not None and n >= 2, str(n))
    info = pg.evaluate("""() => {
      const f = document.querySelector('iframe[src*="ads-partners.coupang.com/widgets.html"]');
      if (!f) return null;
      const r = f.getBoundingClientRect();
      return {w: Math.round(r.width), h: Math.round(r.height), left: Math.round(r.left), right: Math.round(r.right), vw: innerWidth, src: f.src};
    }""")
    ok_box = bool(info) and info['left'] >= 0 and info['right'] <= info['vw'] + 0.5 and info['w'] >= 280 and abs(info['h'] - expect_h) <= 2
    check(G, f'위젯 iframe 크기·위치 (높이 {expect_h}px) · {label}', ok_box, json.dumps(info, ensure_ascii=False))
    check(G, f'위젯 URL에 id={WIDGET_ID} · trackingCode={WIDGET_TRACKING} · {label}', bool(info) and f'id={WIDGET_ID}' in info['src'] and f'trackingCode={WIDGET_TRACKING}' in info['src'], (info or {}).get('src', ''))
    if info:
        pg.locator('.live-widget').scroll_into_view_if_needed()
        pg.wait_for_timeout(250)
        no_overflow(pg, G, f'위젯 위치 · {label}')
    return fr, n


def check(group, name, ok, detail=''):
    RESULTS.append((group, name, bool(ok), str(detail)))
    print(('  PASS ' if ok else '  FAIL ') + f'[{group}] {name}' + ('' if ok else f'  -> {detail}'))


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    handler = functools.partial(Quiet, directory=SITE)
    socketserver.TCPServer.allow_reuse_address = True
    socketserver.TCPServer(('127.0.0.1', PORT), handler).serve_forever()


threading.Thread(target=serve, daemon=True).start()
time.sleep(0.3)

CONSOLE_ERRORS, PAGE_ERRORS, EXTERNAL_REQS, WIDGET_REQS = [], [], [], []

OVERFLOW_JS = """() => {
  const vw = window.innerWidth;
  const doc = document.documentElement;
  const scrollOver = Math.max(doc.scrollWidth, document.body.scrollWidth) - vw;
  const inScroller = (el) => {
    let p = el.parentElement;
    while (p && p !== document.body) {
      const cs = getComputedStyle(p);
      if (cs.overflowX === 'auto' || cs.overflowX === 'scroll') return true;
      p = p.parentElement;
    }
    return false;
  };
  const clipped = (el) => {
    if (el.closest('svg')) return true;
    let p = el.parentElement;
    while (p && p !== document.body) {
      const cs = getComputedStyle(p);
      if (cs.overflowX === 'hidden' || cs.overflowX === 'clip') return true;
      p = p.parentElement;
    }
    return false;
  };
  let worst = null, worstR = 0, worstL = 0, tooWide = null, tooWideW = 0;
  const all = document.querySelectorAll('body *');
  for (const el of all) {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    if (el.classList.contains('skip')) continue;
    if (clipped(el)) continue;
    if (inScroller(el)) continue;  /* intentional horizontal-scroll tab strip / tables */
    const r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    if (r.right > vw + 0.5) {
      if (r.right - vw > worstR) { worstR = r.right - vw; worst = el.tagName + '.' + (el.className || '').toString().slice(0, 48); }
    }
    if (r.left < -0.5 && -r.left > worstL) { worstL = -r.left; }
    if (r.width > vw + 0.5 && r.width - vw > tooWideW) { tooWideW = r.width - vw; tooWide = el.tagName + '.' + (el.className || '').toString().slice(0, 48); }
  }
  let badScroller = null;
  for (const el of document.querySelectorAll('.table-scroll, .table-wrap')) {
    const r = el.getBoundingClientRect();
    if (r.width > vw + 0.5 || r.right > vw + 0.5 || r.left < -0.5) badScroller = el.className + ' w=' + Math.round(r.width);
  }
  return {vw, scrollOver, worstR: Math.round(worstR*10)/10, worst, worstL: Math.round(worstL*10)/10,
          tooWideW: Math.round(tooWideW*10)/10, tooWide, badScroller};
}"""


def no_overflow(pg, group, label):
    rep = pg.evaluate(OVERFLOW_JS)
    ok = (rep['scrollOver'] <= 0 and rep['worstR'] <= 0.5 and rep['worstL'] <= 0.5
          and rep['tooWideW'] <= 0.5 and not rep['badScroller'])
    check(group, f'가로 오버플로 0px · {label}', ok, json.dumps(rep, ensure_ascii=False))
    return rep


def attach(pg):
    pg.on('console', lambda m: CONSOLE_ERRORS.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: PAGE_ERRORS.append(str(e)))


def make_ctx(browser, scheme='light', width=390, height=844):
    ctx = browser.new_context(viewport={'width': width, 'height': height}, locale='ko-KR',
                              is_mobile=(width < 700), has_touch=(width < 700),
                              color_scheme=scheme, device_scale_factor=2)

    def route_h(r, req):
        u = req.url
        if u.startswith(f'http://127.0.0.1:{PORT}') or u.startswith('blob:') or u.startswith('data:'):
            r.continue_()
        elif is_coupang_widget_url(u):
            WIDGET_REQS.append(u)
            r.continue_()   # 쿠팡 파트너스 공식 다이나믹 배너(실사진·실시간 가격) — 승인된 외부 요청
        else:
            EXTERNAL_REQS.append(u)
            r.abort()

    ctx.route('**/*', route_h)
    return ctx


def full_shot(browser, path, out, scheme='light', width=390, height=844):
    ctx = browser.new_context(viewport={'width': width, 'height': height}, locale='ko-KR',
                              color_scheme=scheme, device_scale_factor=1)
    pg = ctx.new_page()
    pg.goto(f'http://127.0.0.1:{PORT}{path}', wait_until='load')
    wait_widget(pg)
    pg.wait_for_timeout(350)
    pg.screenshot(path=out, full_page=True)
    ctx.close()


# ==================================================================== 1. 정적 산출물
G = '정적:파일'
need = ['index.html', 'sitemap.xml', 'robots.txt', 'favicon.svg', 'assets/style.css', 'assets/app.js',
        'assets/fonts/PretendardVariable.woff2'] + [f'posts/{s}.html' for s in SLUGS]
for rel in need:
    fp = os.path.join(SITE, rel)
    check(G, f'파일 존재 · {rel}', os.path.isfile(fp) and os.path.getsize(fp) > 0, fp)

html_all = {}
for rel in ['index.html'] + [f'posts/{s}.html' for s in SLUGS]:
    html_all[rel] = open(os.path.join(SITE, rel), encoding='utf-8').read()

check(G, '임시 이름(SPECNOTE/테크노트) 잔존 없음', not any(('SPECNOTE' in h or '테크노트' in h) for h in html_all.values()))
check(G, '브랜드명 SPECCUT·스펙컷 전 페이지 반영', all(('SPECCUT' in h and '스펙컷' in h) for h in html_all.values()))
check(G, '서브 태그라인 전 페이지 반영', all(('거품 빼고 핵심만' in h) for h in html_all.values()))
check(G, '가짜 후기·가짜 별점 문구 없음', not any(re.search(r'(★\s*\d\.\d|리뷰\s*\d+건|평점\s*\d\.\d)', h) for h in html_all.values()))
check(G, '외부 <script src>는 쿠팡 파트너스 다이나믹 배너 g.js 하나뿐', all(
    sorted(set(re.findall(r'<script[^>]+src="(https?://[^"]+)"', h))) == [WIDGET_G_JS] for h in html_all.values()),
    str({rel: re.findall(r'<script[^>]+src="(https?://[^"]+)"', h) for rel, h in html_all.items()}))
GW = '쿠팡:위젯'
for rel, h in html_all.items():
    check(GW, f'공식 다이나믹 배너 위젯 1개(중복 0) · {rel}', h.count('data-coupang-widget="' + WIDGET_ID + '"') == 1 and h.count(WIDGET_G_JS) == 1 and h.count('new PartnersCoupang.G(') == 1,
          f"widget={h.count('data-coupang-widget')} gjs={h.count(WIDGET_G_JS)} G={h.count('new PartnersCoupang.G(')}")
    check(GW, f'위젯 코드에 id {WIDGET_ID} · trackingCode {WIDGET_TRACKING} · width 100% · template carousel · {rel}',
          all(x in h for x in ['"id":' + WIDGET_ID, '"trackingCode":"' + WIDGET_TRACKING + '"', '"width":"100%"', '"template":"carousel"']))
    check(GW, f'위젯 섹션 제목·대가성 문구 인접 · {rel}',
          WIDGET_TITLE in h and bool(re.search(r'<div class="live-widget"[^>]*>.*?</div>\s*<p class="live-disc">' + re.escape(DISCLOSURE_TEXT), h, flags=re.S)), rel)
    check(GW, f'위젯이 기존 제휴 링크·대가성 고지를 대체하지 않음 · {rel}',
          'class="aff-bar"' in h and h.count('class="buy-box-disc">' + DISCLOSURE_TEXT) == h.count('class="buy-box"'))
    if rel == 'index.html':
        pos_ok = h.find('id="shop"') < h.find('data-coupang-widget') < h.find('<footer')
    else:
        pos_ok = h.find('이 글의 상품 — 쿠팡 가격 확인') < h.find('data-coupang-widget') < h.find('class="related"')
    check(GW, f'위젯 위치: 홈은 #shop 뒤·푸터 앞 / 글은 하단 buy-box 뒤·관련 글 앞 · {rel}', pos_ok,
          f"widget={h.find('data-coupang-widget')}")
check(G, '외부 <link rel="stylesheet" href="http> 없음(오프라인)', not any(re.search(r'<link[^>]+rel="stylesheet"[^>]+href="https?://', h) for h in html_all.values()))

sitemap = open(os.path.join(SITE, 'sitemap.xml'), encoding='utf-8').read()
try:
    root = ET.fromstring(sitemap)
    locs = [e.text for e in root.iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
    check(G, 'sitemap.xml 파싱 · URL 4개', len(locs) == 4 and all(l.startswith('https://') for l in locs), str(locs))
    check(G, 'sitemap URL이 실제 글 slug와 일치', all(any(s in l for l in locs) for s in SLUGS) and any(l.rstrip('/').endswith('speccut-mag.vercel.app') for l in locs))
except Exception as e:
    check(G, 'sitemap.xml 파싱', False, str(e))
robots = open(os.path.join(SITE, 'robots.txt'), encoding='utf-8').read()
check(G, 'robots.txt Allow + Sitemap', 'Allow: /' in robots and 'Sitemap: https://' in robots, robots)

for rel, h in html_all.items():
    check(G, f'SEO 메타 완비 · {rel}', all(x in h for x in ['<meta name="description"', 'property="og:title"', 'property="og:description"', 'property="og:url"', 'rel="canonical"', 'application/ld+json', 'name="twitter:card"']))

# ---------------------------------------------------------------- 쿠팡 파트너스 실링크
GA = '쿠팡:정적'
all_hrefs = re.findall(r'href="(https://link\.coupang\.com/a/[A-Za-z0-9]+)"', ''.join(html_all.values()))
check(GA, '단일 11개 링크 전부 사이트에 존재', set(all_hrefs) == set(BUY_LINKS.values()), str(sorted(set(BUY_LINKS.values()) - set(all_hrefs))))
check(GA, '어떤 페이지에도 모든 링크 href에 target=_blank + rel="noopener nofollow sponsored"', all(
    'target="_blank" rel="noopener nofollow sponsored" data-coupang-link=' in tag
    for h in html_all.values() for tag in re.findall(r'<a[^>]*link\.coupang\.com[^>]*>', h)))
check(GA, '빈 제휴 슬롯·플레이스홀더 제거', not any(('파트너 슬롯' in h or '슬롯만 표기' in h or 'data-coupang-slot' in h) for h in html_all.values()))
for rel, h in html_all.items():
    bar = re.search(r'<div class="aff-bar"[^>]*>(.*?)</div>\s*</div>', h, flags=re.S)
    check(GA, f'상단 대가성 문구(표준 문구 그대로) · {rel}', bool(bar) and DISCLOSURE_TEXT in bar.group(1), (bar.group(1)[:120] if bar else '없음'))
    check(GA, f'모든 제휴 박스에 대가성 문구 인접 · {rel}', h.count('class="buy-box-disc">' + DISCLOSURE_TEXT) == h.count('class="buy-box"'), f"box={h.count('class=\"buy-box\"')} disc={h.count('buy-box-disc')}")
    check(GA, f'푸터 대가성 문구 + 파트너 ID · {rel}', DISCLOSURE_TEXT in h and 'AF4104738' in h)
check(GA, '홈 링크 = 11개 상품 전부', set(re.findall(r'href="(https://link\.coupang\.com/a/[A-Za-z0-9]+)"', html_all['index.html'])) == set(BUY_LINKS.values()))
for s, keys in ARTICLE_LINKS.items():
    h = html_all[f'posts/{s}.html']
    got = set(re.findall(r'href="(https://link\.coupang\.com/a/[A-Za-z0-9]+)"', h))
    want = {BUY_LINKS[k] for k in keys}
    check(GA, f'글 링크 매칭(누락·잘못된 상품 링크 0) · {s}', got == want, f'got={len(got)} want={len(want)} diff={sorted(got ^ want)}')
    check(GA, f'상단·중간·하단 CTA 각 1개 이상 · {s}', h.count('class="buy-box"') >= 2 and 'class="buy-inline-wrap"' in h, f"box={h.count('class=\"buy-box\"')} inline={h.count('buy-inline-wrap')}")
    check(G, '링크가 다른 글 상품에 섞이지 않음(교집합 0)', not (set(re.findall(r'href="(https://link\.coupang\.com/a/[A-Za-z0-9]+)"', html_all['posts/airpods-pro-3-vs-buds4-pro-2026.html'])) & set(re.findall(r'href="(https://link\.coupang\.com/a/[A-Za-z0-9]+)"', html_all['posts/desk-value-picks-30k-50k.html']))))

# ---------------------------------------------------------------- 빈 0 탭 숨김 + 드라이기 영상 링크
GV = '숨김·영상:정적'
home_h = html_all['index.html']
check(GV, '빈 0 탭 숨김: SONY·숨은 데스크템·삶의 질 상승템이 홈에 없음',
      not any(x in home_h for x in ['data-filter="sony"', 'data-filter="desk"', 'data-filter="indie"', 'data-filter-jump="sony"', 'data-filter-jump="desk"', 'data-filter-jump="indie"']))
check(GV, '빈 탭 조건: 브랜드 5 + 큐레이션 1 알약만 · 타일 6개',
      home_h.count('class="pill"') == 7 and home_h.count('class="dir-tile') == 6, f"pill={home_h.count('class=\"pill\"')} tile={home_h.count('class=\"dir-tile')}")
check(GV, '빈 탭 데이터(BRANDS/CURATIONS)는 유지되어 글 추가 시 자동 복귀', 'sony' in open(os.path.join(ROOT, 'content', 'common.py'), encoding='utf-8').read() and 'SONY' not in home_h)
dryer_h = html_all['posts/dryer-vacuum-spec-numbers-guide.html']
TT = 'https://www.tiktok.com/@odapnote_kr/video/7722063491481292053'
IG = 'https://www.instagram.com/odapnote_kr/reel/DhPw9P8hzfh'
check(GV, '드라이기 글 1분 영상 블록 + 틱톡·인스타 링크', '"watch"' in dryer_h or 'class="watch"' in dryer_h)
check(GV, '드라이기 영상 링크 2종 href 정확', f'href="{TT}"' in dryer_h and f'href="{IG}"' in dryer_h)
check(GV, '영상 링크 새 탭 + noopener+ noreferrer, sponsored 아님',
      all('target="_blank" rel="noopener noreferrer"' in tag for tag in re.findall(r'<a[^>]*class="watch-link"[^>]*>', dryer_h)))
check(GV, '영상 링크는 다른 글에는 없음', not any(('odapnote_kr/video/7722063491481292053' in html_all[f'posts/{s}.html'] or 'odapnote_kr/reel/DhPw9P8hzfh' in html_all[f'posts/{s}.html']) for s in SLUGS if s != 'dryer-vacuum-spec-numbers-guide'))
check(GV, '목차에 영상 블록 링크 포함', 'href="#watch-title"' in dryer_h)

# JSON-LD validity
for rel, h in html_all.items():
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', h, flags=re.S)
    try:
        obj = json.loads(m.group(1))
        types = [x.get('@type') for x in obj.get('@graph', [])]
        ok = ('WebSite' in types and 'ItemList' in types) if rel == 'index.html' else ('Article' in types and 'FAQPage' in types and 'BreadcrumbList' in types)
        check(G, f'JSON-LD 구조 · {rel}', ok, str(types))
    except Exception as e:
        check(G, f'JSON-LD 파싱 · {rel}', False, str(e))

# ==================================================================== 2. Playwright
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=CH, args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'])

    # ---------- HOME (mobile 390 light)
    G = 'E2E:홈390-라이트'
    ctx = make_ctx(browser, 'light', 390, 844)
    pg = ctx.new_page(); attach(pg)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='load')
    pg.wait_for_timeout(350)

    check(G, '타이틀 SPECCUT·스펙컷', 'SPECCUT' in pg.title() and '스펙컷' in pg.title(), pg.title())
    check(G, '헤더 브랜드명 SPECCUT + 서브', 'SPECCUT' in pg.locator('.site-header .brand-name').first.inner_text() and '거품 빼고 핵심만' in pg.locator('.site-header .brand-sub').first.inner_text())
    check(G, 'hero 카피 "거품 빼고, 스펙만."', '거품 빼고' in pg.locator('.hero-title').inner_text() and '스펙만' in pg.locator('.hero-title').inner_text())
    hero_box = pg.evaluate("() => { const r = document.querySelector('.hero-title').getBoundingClientRect(); return {l: Math.round(r.left), r: Math.round(r.right), vw: window.innerWidth}; }")
    check(G, 'hero 타이틀 좌우 잘림 0 (좌 ≥ 12px)', hero_box['l'] >= 12 and hero_box['r'] <= hero_box['vw'] - 12, json.dumps(hero_box))
    check(G, '발행 글 카드 3장', pg.locator('.article-card').count() == 3, str(pg.locator('.article-card').count()))
    check(G, '기본 상태 전체 3편 표시', pg.evaluate('window.SPECCUT.getState()')['visible'] == SLUGS, str(pg.evaluate('window.SPECCUT.getState()')))
    check(G, '필터 알약: 전체 + 글 있는 탭 6개(브랜드 5 + 큐레이션 1) = 7개', pg.locator('.pill[data-filter]').count() == 7, str(pg.locator('.pill[data-filter]').count()))
    check(G, '브랜드관 타일 5개 + 큐레이션 타일 1개 = 6개', pg.locator('#brands .dir-tile').count() == 6, str(pg.locator('#brands .dir-tile').count()))
    check(G, '빈 0 탭 숨김(SONY·숨은 데스크템·삶의 질 상승템 알약·타일 0)',
          pg.locator('.pill[data-filter="sony"], .pill[data-filter="desk"], .pill[data-filter="indie"], [data-filter-jump="sony"], [data-filter-jump="desk"], [data-filter-jump="indie"]').count() == 0)
    check(G, '쿠팡 실링크 11종 + 상단 대가성 문구',
          set(pg.evaluate("() => Array.from(document.querySelectorAll('a[href*=\"link.coupang.com\"]')).map(a => a.href)")) == set(BUY_LINKS.values())
          and DISCLOSURE_TEXT in pg.locator('.aff-bar').inner_text() and pg.locator('.aff-bar').first.is_visible())
    check(G, '공정위 대가성 안내 푸터', '쿠팡 파트너스' in pg.locator('#disclosure').inner_text() and '수수료' in pg.locator('#disclosure').inner_text() and DISCLOSURE_TEXT in pg.locator('#disclosure').inner_text())
    check(G, '폰트 Pretendard 로드', pg.evaluate("() => document.fonts.check('16px \"Pretendard Variable\"')") is True, str(pg.evaluate("() => document.fonts.status")))
    check(G, '외부 <img> 0개', pg.evaluate('document.images.length') == 0)
    no_overflow(pg, G, '홈 390 라이트')
    check(G, '쿠팡 실시간 위젯 섹션 제목·대가성 문구', pg.locator('#live .section-title').inner_text() == WIDGET_TITLE and DISCLOSURE_TEXT in pg.locator('#live .live-disc').inner_text())
    widget_checks(pg, G, '홈 390 라이트', 96)
    pg.evaluate('window.scrollTo(0, 0)'); pg.wait_for_timeout(120)

    # filter interactions
    G = 'E2E:필터'
    pg.locator('.pill[data-filter="apple"]').click(); pg.wait_for_timeout(150)
    st = pg.evaluate('window.SPECCUT.getState()')
    check(G, 'APPLE → 1편', st['visible'] == [SLUGS[0]] and st['countText'] == 'APPLE 1편', json.dumps(st, ensure_ascii=False))
    check(G, 'APPLE 알약 aria-pressed=true', pg.locator('.pill[data-filter="apple"]').get_attribute('aria-pressed') == 'true')
    pg.locator('.pill[data-filter="samsung"]').click(); pg.wait_for_timeout(150)
    check(G, 'SAMSUNG → 1편', pg.evaluate('window.SPECCUT.getState()')['visible'] == [SLUGS[0]])
    pg.locator('.pill[data-filter="dyson"]').click(); pg.wait_for_timeout(150)
    check(G, 'DYSON → 1편(기사2)', pg.evaluate('window.SPECCUT.getState()')['visible'] == [SLUGS[1]])
    pg.locator('.pill[data-filter="lg"]').click(); pg.wait_for_timeout(150)
    check(G, 'LG → 1편(기사2)', pg.evaluate('window.SPECCUT.getState()')['visible'] == [SLUGS[1]])
    pg.locator('.pill[data-filter="logitech"]').click(); pg.wait_for_timeout(150)
    check(G, 'LOGITECH → 1편(기사3)', pg.evaluate('window.SPECCUT.getState()')['visible'] == [SLUGS[2]])
    pg.locator('.pill[data-filter="value"]').click(); pg.wait_for_timeout(150)
    check(G, '가성비 끝판왕 → 1편(기사3)', pg.evaluate('window.SPECCUT.getState()')['visible'] == [SLUGS[2]])
    no_overflow(pg, G, '필터 결과(가성비)')
    check(G, '빈 상태 영역은 숨김 상태로 유지', pg.locator('#emptyState').is_hidden())
    pg.locator('.pill[data-filter="all"]').click(); pg.wait_for_timeout(150)
    check(G, '전체 필터 복귀', pg.evaluate('window.SPECCUT.getState()')['visible'] == SLUGS)
    check(G, '전체 필터 복귀 후 전 편 표시', pg.evaluate('window.SPECCUT.getState()')['total'] == 3)

    # card link → article
    pg.locator('.article-card[data-article="%s"] .card-title a' % SLUGS[0]).click()
    pg.wait_for_load_state('load'); pg.wait_for_timeout(200)
    check(G, '카드 클릭 → 기사1 이동', pg.url.endswith(f'/posts/{SLUGS[0]}.html'), pg.url)
    pg.evaluate('window.scrollTo(0,0)'); pg.wait_for_timeout(250)
    pg.screenshot(path=os.path.join(DL, 'channel-tech-article.png'))
    ctx.close()

    # ---------- ARTICLE pages (mobile light/dark + desktop)
    for i, slug in enumerate(SLUGS):
        for scheme in (['light', 'dark'] if i == 0 else ['light']):
            G = f'E2E:기사{i+1}-{scheme}'
            ctx = make_ctx(browser, scheme, 390, 844)
            pg = ctx.new_page(); attach(pg)
            pg.goto(f'http://127.0.0.1:{PORT}/posts/{slug}.html', wait_until='load')
            pg.wait_for_timeout(300)
            check(G, 'h1 1개 존재', pg.locator('h1').count() == 1)
            check(G, '타이틀에 SPECCUT', 'SPECCUT' in pg.title(), pg.title())
            check(G, '3줄 요약 3항목', pg.locator('.summary-box ol li').count() == 3, str(pg.locator('.summary-box ol li').count()))
            n_toc = pg.locator('.toc a').count()
            targets_ok = pg.evaluate("""() => Array.from(document.querySelectorAll('.toc a')).every(a => !!document.querySelector(a.getAttribute('href')))""")
            check(G, f'목차 링크 {n_toc}개 전부 대상 존재', n_toc >= 5 and targets_ok, str(n_toc))
            check(G, '스펙 비교표 1개 이상', pg.locator('.prose table').count() >= 1, str(pg.locator('.prose table').count()))
            check(G, '출처 링크 https', pg.evaluate("() => Array.from(document.querySelectorAll('.sources-list a')).every(a => a.href.startsWith('https://'))"))
            hrefs = pg.evaluate("() => Array.from(document.querySelectorAll('.buy-box a, .buy-inline-wrap a')).map(a => a.href)")
            want = {BUY_LINKS[k] for k in ARTICLE_LINKS[slug]}
            check(G, f'제휴 실링크 {len(want)}종 정확 매칭 · 상단 대가성 문구', set(hrefs) == want and DISCLOSURE_TEXT in pg.locator('.aff-bar').inner_text() and '쿠팡 파트너스' in pg.locator('#disclosure').inner_text(), str(sorted(set(hrefs) ^ want)))
            check(G, '제휴 링크 새 탭 + sponsored', pg.evaluate("() => Array.from(document.querySelectorAll('a[href*=\"link.coupang.com\"]')).every(a => a.target === '_blank' && a.rel.includes('nofollow') && a.rel.includes('sponsored') && a.rel.includes('noopener'))"))
            check(G, '문구만 있던 슬롯 잔존 0', pg.locator('[data-coupang-slot], .slot').count() == 0)
            check(G, '제휴 박스 대가성 문구 인접', pg.evaluate("() => Array.from(document.querySelectorAll('.buy-box-disc')).every(p => p.textContent.includes('%s'))" % DISCLOSURE_TEXT))
            if slug == 'dryer-vacuum-spec-numbers-guide':
                check(G, '드라이기 1분 영상 블록 보임 + 링크 2개', pg.locator('.watch').is_visible() and pg.locator('.watch-link').count() == 2 and pg.evaluate("() => Array.from(document.querySelectorAll('.watch-link')).every(a => a.target === '_blank' && a.rel.includes('noopener'))"))
                pg.locator('.watch').scroll_into_view_if_needed(); pg.wait_for_timeout(200)
                no_overflow(pg, G, f'기사{i+1} 영상 블록 390 {scheme}')
                pg.evaluate('window.scrollTo(0,0)'); pg.wait_for_timeout(150)
            check(G, '관련 글 2개', pg.locator('.related-card').count() == 2, str(pg.locator('.related-card').count()))
            check(G, '외부 요청 0건', len(EXTERNAL_REQS) == 0, str(EXTERNAL_REQS[:3]))
            no_overflow(pg, G, f'기사{i+1} 상단 390 {scheme}')
            check(G, '쿠팡 실시간 위젯 섹션 제목·대가성 문구', pg.locator('#live .section-title').inner_text() == WIDGET_TITLE and DISCLOSURE_TEXT in pg.locator('#live .live-disc').inner_text())
            widget_checks(pg, G, f'기사{i+1} 390 {scheme}', 96)
            pg.evaluate('window.scrollTo(0, 0)'); pg.wait_for_timeout(120)

            # table scroll & sticky first column
            if pg.locator('.table-scroll').count() > 0:
                ti = pg.evaluate("""() => { const s = document.querySelector('.table-scroll'); const before = s.scrollLeft; s.scrollLeft = 400; const th = s.querySelector('tbody th'); const r = th.getBoundingClientRect(); const sr = s.getBoundingClientRect(); return {canScroll: s.scrollWidth > s.clientWidth + 4, after: s.scrollLeft, thLeft: Math.round(r.left), srLeft: Math.round(sr.left)}; }""")
                check(G, '표 내부 가로 스크롤 + 첫 열 고정(sticky)', ti['canScroll'] and ti['after'] > 0 and abs(ti['thLeft'] - ti['srLeft']) <= 2, json.dumps(ti))
                pg.evaluate("() => { document.querySelectorAll('.table-scroll').forEach(s => s.scrollLeft = 0); }")
            # FAQ open
            if pg.locator('.faq-item').count() > 0:
                first = pg.locator('.faq-item').first
                first.locator('summary').click(); pg.wait_for_timeout(120)
                check(G, 'FAQ 아코디언 열림', first.get_attribute('open') is not None and len(first.locator('p').inner_text()) > 10)
                no_overflow(pg, G, f'기사{i+1} FAQ 열림 390 {scheme}')
                first.locator('summary').click(); pg.wait_for_timeout(100)
            # progress bar
            pg.evaluate("() => { document.documentElement.style.scrollBehavior = 'auto'; }"); pg.wait_for_timeout(80)
            pg.evaluate("() => window.scrollTo(0, 0)"); pg.wait_for_timeout(300)
            before = pg.evaluate("() => parseFloat(document.getElementById('progress').style.width) || 0")
            pg.evaluate("() => window.scrollTo(0, (document.documentElement.scrollHeight - window.innerHeight) * 0.5)"); pg.wait_for_timeout(350)
            mid = pg.evaluate("() => parseFloat(document.getElementById('progress').style.width) || 0")
            check(G, '읽기 진행 바 스크롤에 따라 증가', mid > before and 30 < mid < 70, f'{before} → {mid}')
            pg.evaluate("() => window.scrollTo(0, 0)"); pg.wait_for_timeout(150)

            # meta
            desc = pg.locator('meta[name="description"]').get_attribute('content')
            can = pg.locator('link[rel="canonical"]').get_attribute('href')
            check(G, 'description·canonical 존재', bool(desc) and can.endswith(f'/posts/{slug}.html'), str(can))
            if scheme == 'dark':
                pg.screenshot(path=os.path.join(SHOTS, f'article-{i+1}-mobile-dark.png'))
            ctx.close()

    full_shot(browser, f'/posts/{SLUGS[0]}.html', os.path.join(SHOTS, 'article-1-mobile-light-full.png'), 'light', 390, 844)
    full_shot(browser, f'/posts/{SLUGS[0]}.html', os.path.join(SHOTS, 'article-1-mobile-dark-full.png'), 'dark', 390, 844)
    full_shot(browser, f'/posts/{SLUGS[1]}.html', os.path.join(SHOTS, 'article-2-mobile-light-full.png'), 'light', 390, 844)
    full_shot(browser, f'/posts/{SLUGS[2]}.html', os.path.join(SHOTS, 'article-3-mobile-light-full.png'), 'light', 390, 844)

    # ---------- HOME dark + desktop
    G = 'E2E:홈-다크'
    ctx = make_ctx(browser, 'dark', 390, 844)
    pg = ctx.new_page(); attach(pg)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='load')
    pg.wait_for_timeout(300)
    bg = pg.evaluate("() => getComputedStyle(document.body).backgroundColor")
    check(G, 'prefers-color-scheme: dark → 배경 #0E0F11', bg == 'rgb(14, 15, 17)', bg)
    check(G, '다크 모드 아이콘 선 전환', pg.locator('.ico-sun').first.is_visible() and not pg.locator('.ico-moon').first.is_visible())
    no_overflow(pg, G, '홈 390 다크')
    pg.screenshot(path=os.path.join(SHOTS, 'home-mobile-dark.png'))
    # theme toggle to light, persists
    pg.locator('[data-theme-toggle]').click(); pg.wait_for_timeout(150)
    check(G, '토글 → data-theme=light', pg.evaluate("() => document.documentElement.getAttribute('data-theme')") == 'light')
    bg2 = pg.evaluate("() => getComputedStyle(document.body).backgroundColor")
    check(G, '토글 후 배경 #FFFFFF', bg2 == 'rgb(255, 255, 255)', bg2)
    pg.reload(wait_until='load'); pg.wait_for_timeout(200)
    check(G, '새로고침 후에도 라이트 유지', pg.evaluate("() => document.documentElement.getAttribute('data-theme')") == 'light')
    pg.locator('[data-theme-toggle]').click(); pg.wait_for_timeout(150)
    check(G, '다시 토글 → dark 저장', pg.evaluate("() => document.documentElement.getAttribute('data-theme')") == 'dark')
    ctx.close()

    # ---------- HOME desktop light (screenshot for review) + 768
    G = 'E2E:홈-데스크톱'
    ctx = make_ctx(browser, 'light', 1280, 900)
    pg = ctx.new_page(); attach(pg)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='load')
    pg.wait_for_timeout(300)
    no_overflow(pg, G, '홈 1280')
    check(G, '데스크톱 내비 노출', pg.locator('.nav').first.is_visible())
    pg.screenshot(path=os.path.join(SHOTS, 'home-desktop-light-fold.png'))
    widget_checks(pg, G, '홈 1280', 140)
    # article desktop
    pg.goto(f'http://127.0.0.1:{PORT}/posts/{SLUGS[0]}.html', wait_until='load'); pg.wait_for_timeout(250)
    no_overflow(pg, G, '기사1 1280')
    pg.screenshot(path=os.path.join(SHOTS, 'article-desktop-light-fold.png'))
    widget_checks(pg, G, '기사1 1280', 140)
    # click related card
    pg.locator('.related-card a.related-viz').first.click(); pg.wait_for_load_state('load'); pg.wait_for_timeout(200)
    check(G, '관련 글 클릭 → 다른 기사 이동', '/posts/' in pg.url and not pg.url.endswith(SLUGS[0] + '.html'), pg.url)
    ctx.close()

    # ---------- HOME mobile light screenshot (deliverable) + 768 check
    G = 'E2E:홈390-캡처'
    ctx = make_ctx(browser, 'light', 390, 844)
    pg = ctx.new_page(); attach(pg)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='load')
    pg.wait_for_timeout(400)
    pg.screenshot(path=os.path.join(DL, 'channel-tech-home.png'))
    ctx.close()
    full_shot(browser, '/index.html', os.path.join(SHOTS, 'home-mobile-light-full.png'), 'light', 390, 844)
    full_shot(browser, '/index.html', os.path.join(SHOTS, 'home-mobile-dark-full.png'), 'dark', 390, 844)
    full_shot(browser, '/index.html', os.path.join(SHOTS, 'home-desktop-light-full.png'), 'light', 1280, 900)
    full_shot(browser, f'/posts/{SLUGS[0]}.html', os.path.join(SHOTS, 'article-desktop-light-full.png'), 'light', 1280, 900)

    for w, h in [(768, 900)]:
        G = f'E2E:홈-{w}'
        ctx = make_ctx(browser, 'light', w, h)
        pg = ctx.new_page(); attach(pg)
        pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='load'); pg.wait_for_timeout(250)
        no_overflow(pg, G, f'홈 {w}')
        widget_checks(pg, G, f'홈 {w}', 140)
        pg.goto(f'http://127.0.0.1:{PORT}/posts/{SLUGS[1]}.html', wait_until='load'); pg.wait_for_timeout(250)
        no_overflow(pg, G, f'기사2 {w}')
        widget_checks(pg, G, f'기사2 {w}', 140)
        ctx.close()

    browser.close()

# ==================================================================== 3. 콘솔/외부 요청
G = 'E2E:전역'
check(G, '콘솔 에러 0건', len(CONSOLE_ERRORS) == 0, str(CONSOLE_ERRORS[:5]))
check(G, '페이지 에러 0건', len(PAGE_ERRORS) == 0, str(PAGE_ERRORS[:5]))
check(G, '외부 네트워크 요청 0건(쿠팡 공식 위젯 외)', len(EXTERNAL_REQS) == 0, str(EXTERNAL_REQS[:5]))
check(G, '쿠팡 공식 위젯 요청 실제 발생(g.js·widgets.html·상품 썸네일)',
      any('ads-partners.coupang.com/g.js' in u for u in WIDGET_REQS) and any('ads-partners.coupang.com/widgets.html' in u for u in WIDGET_REQS)
      and any('coupangcdn.com' in u for u in WIDGET_REQS), f'{len(WIDGET_REQS)} reqs')
for f in ['channel-tech-home.png', 'channel-tech-article.png']:
    fp = os.path.join(DL, f)
    check(G, f'스크린샷 저장 · downloads/{f}', os.path.isfile(fp) and os.path.getsize(fp) > 10000, str(os.path.getsize(fp) if os.path.isfile(fp) else 0))

# ==================================================================== summary
fails = [r for r in RESULTS if not r[2]]
print('\n' + '=' * 64)
print(f'TOTAL {len(RESULTS)} · PASS {len(RESULTS) - len(fails)} · FAIL {len(fails)}')
for g, n, ok, d in fails:
    print(f'  FAIL [{g}] {n} -> {d}')
print('=' * 64)
sys.exit(1 if fails else 0)

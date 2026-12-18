#!/usr/bin/env python3
"""Build the public-only Pages tree. Python standard library; no network or secrets."""
import hashlib
import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs'
DATA = json.loads((ROOT / 'web/content.json').read_text())
BASE = DATA['siteUrl'].rstrip('/')
e = html.escape

def valid_slug(value):
    if not isinstance(value,str) or not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,63}',value):
        raise ValueError('Content identifiers must be safe, stable slugs')

for category in ['resources','challenges']:
    identifiers = [x['id'] for x in DATA[category]]
    if len(set(identifiers)) != len(identifiers): raise ValueError('Duplicate content identifier')
    for identifier in identifiers: valid_slug(identifier)

PUBLIC_RESOURCES=[x for x in DATA['resources'] if x['state']=='published']
LEARNING=[x for x in PUBLIC_RESOURCES if x['kind']=='learning']
PUBLIC_CHALLENGES=[x for x in DATA['challenges'] if x.get('state')=='published']

def page(path, title, description, body, active=''):
    depth = len(Path(path).parts) - 1
    prefix = '../' * depth or './'
    def link(target):
        return prefix + target
    nav = ''.join(f'<a href="{link(href)}"'+(' aria-current="page"' if key == active else '')+f'>{label}</a>' for key, href, label in [('about','index.html#about','소개'),('topics','index.html#topics','이야기'),('resources','resources/','자료실'),('challenges','challenges/','챌린지')])
    body = body.replace('{{ROOT}}', prefix)
    canonical_path = path.removesuffix('index.html')
    result = f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>{e(title)}</title><meta name="description" content="{e(description)}"><meta name="theme-color" content="#F5F3EC"><meta name="referrer" content="no-referrer"><link rel="canonical" href="{BASE}/{canonical_path}"><meta property="og:type" content="website"><meta property="og:locale" content="ko_KR"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{BASE}/{canonical_path}"><meta property="og:image" content="{BASE}/assets/tapick-logo.png"><meta name="twitter:card" content="summary_large_image"><link rel="icon" href="{link('assets/tapick-mark.svg')}" type="image/svg+xml"><link rel="stylesheet" href="{link('style.css')}"><script src="{link('app.js')}" defer></script></head><body>
<a class="skip" href="#main">본문으로 건너뛰기</a><header class="wrap header"><a class="brand" href="{link('')}" aria-label="태픽 홈"><img src="{link('assets/tapick-logo.svg')}" width="1400" height="340" alt="tapick.mag"></a><nav class="nav" aria-label="주요 메뉴">{nav}</nav></header>
<main id="main">{body}</main><footer class="wrap footer"><div class="footer-top"><a href="{link('')}" aria-label="태픽 홈"><img src="{link('assets/tapick-logo.svg')}" width="1400" height="340" alt="tapick.mag"></a><p>알아둘 변화와 써볼 도구를 고릅니다.</p></div><div class="footer-bottom"><span>태픽 · AI 뉴스·툴 매거진<br>© tapick.mag</span><div class="footer-links"><a href="{link('resources/')}">자료실</a><a href="{link('challenges/')}">챌린지</a><a href="{link('resources/brand-assets/')}">브랜드 에셋</a><a href="{link('privacy/')}">이용 안내</a></div></div></footer></body></html>'''
    target = OUT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(result)

def intro(label, title, description):
    return f'<div class="wrap page-intro"><p class="eyebrow"><span class="dot"></span>{label}</p><h1>{title}</h1><p>{description}</p></div>'

# Only this generated directory is published. Legacy source/history stays outside it.
OUT.mkdir(exist_ok=True)
for path in OUT.iterdir():
    if path.is_dir(): shutil.rmtree(path)
    else: path.unlink()
(OUT / '.nojekyll').touch()
(OUT/'assets').mkdir()
for name in ['PretendardVariable.woff2','Pretendard-LICENSE.txt']:
    shutil.copyfile(ROOT/'answer/assets'/name,OUT/'assets'/name)
for name in ['style.css', 'app.js']:
    shutil.copyfile(ROOT / 'web' / name, OUT / name)
for source, name in [('1-mark.svg','tapick-mark.svg'),('1-logo.svg','tapick-logo.svg'),('1-logo.png','tapick-logo.png'),('1-avatar.png','tapick-avatar.png')]:
    shutil.copyfile(ROOT / 'brand' / source, OUT / 'assets' / name)
# Preserve the existing standalone /answer/ service at its new host.
shutil.copytree(ROOT / 'answer', OUT / 'answer')

home = '''<div class="wrap topline"><span>AI NEWS & TOOLS MAGAZINE</span><span>좋은 선택을 위한 작은 매거진</span></div>
<section class="hero"><div class="wrap hero-inner"><div><div class="eyebrow"><span class="dot"></span>HELLO, WE ARE TAPICK</div><h1>AI,<br>골라 <em>읽다.</em></h1><p>빠르게 쌓이는 AI 소식 사이,<br>알아둘 변화와 써볼 도구를 고릅니다.<br>당신의 다음 클릭이 조금 더 쓸모 있도록.</p><div class="actions"><a class="button" href="{{ROOT}}resources/">무료 자료 보기 <span aria-hidden="true">↗</span></a><a class="text-link" href="#about">태픽 소개 <span aria-hidden="true">↓</span></a></div></div><div class="hero-art"><span class="art-tag">A GOOD PICK.</span><img src="{{ROOT}}assets/tapick-avatar.png" width="1080" height="1080" alt="검정 바탕의 태픽 t 심볼과 라임색 점"><div class="art-note"><span>TAP INTO WHAT MATTERS</span><span>tapick.mag</span></div></div></div></section>
<div class="ticker"><div class="wrap"><span>NEWS, WITH CONTEXT.</span><span>TOOLS, WITH PURPOSE.</span><span>MAKE YOUR NEXT CLICK COUNT.</span></div></div>
<section class="wrap section" id="topics"><div class="section-head"><div><span class="label">01 / WHAT WE PICK</span><h2>흐름은 짚고,<br>도구는 가깝게.</h2></div><p>새 소식의 맥락부터 도구의 쓰임까지.<br>태픽이 다룰 두 가지 이야기입니다.</p></div><div class="category-grid"><article class="category"><div class="category-top"><span class="label">THE CONTEXT</span><span class="status">첫 콘텐츠 준비 중</span></div><div class="category-letters" aria-hidden="true">AI <span>NEWS</span></div><h3>알아둘 변화</h3><p>무엇이 달라졌는지, 왜 살펴볼 만한지.<br>빠른 소식에 필요한 맥락을 더합니다.</p></article><article class="category"><div class="category-top"><span class="label">THE PRACTICE</span><span class="status">첫 콘텐츠 준비 중</span></div><div class="category-letters" aria-hidden="true">AI <span>TOOLS</span></div><h3>써볼 도구</h3><p>어떤 일에 쓸 수 있는지, 어디서 시작할지.<br>도구를 고르는 데 필요한 정보를 모읍니다.</p></article></div></section>
<section class="wrap section" id="about"><div class="manifesto"><div><span class="label">02 / OUR POINT OF VIEW</span><h2>많은 정보보다,<br>쓸모 있는 선택.</h2></div><div><p class="statement">AI가 바꾸는 일상을<br>조금 더 쉽게 읽고,<br><strong>내 일에 연결할 수 있도록.</strong></p><div class="principles"><div><h3>맥락을 함께</h3><p>새롭다는 말에서 한 걸음 더. 변화의 배경과 쓰임을 짚습니다.</p></div><div><h3>출처를 분명히</h3><p>사실과 의견, 확인한 내용과 아직 모르는 부분을 구분합니다.</p></div><div><h3>시작은 가볍게</h3><p>한 번에 다 알기보다 작은 시도를 돕는 정보를 고릅니다.</p></div></div></div></div></section>
<section class="wrap section"><div class="section-head"><div><span class="label">03 / THE LIBRARY</span><h2>읽고, 받아서,<br>직접 해볼 수 있도록.</h2></div><a class="text-link" href="{{ROOT}}resources/">자료실 둘러보기 <span aria-hidden="true">↗</span></a></div><div class="feature-row"><div class="resource-art"><img src="{{ROOT}}assets/tapick-logo.svg" width="1400" height="340" alt="태픽 공식 로고"></div><div class="feature-copy"><span class="status">무료 학습 자료 준비 중</span><h3>첫 자료를 준비하고 있습니다.</h3><p>게시물에서 소개한 내용을 다시 찾고, 작은 실습으로 이어갈 수 있는 자료실입니다. 공개 자료가 준비되면 여기에 안내합니다.</p><a class="text-link" href="{{ROOT}}resources/brand-assets/">지금 받을 수 있는 브랜드 에셋 <span aria-hidden="true">↗</span></a></div></div></section>
<section class="wrap section"><div class="section-head"><div><span class="label">04 / MAKE SOMETHING</span><h2>읽는 데서,<br>만드는 데로.</h2></div></div><div class="challenge-panel"><div class="challenge-type"><span class="eyebrow">COMING LATER</span><div class="big">VIBE<br><em>CODING</em><br>CHALLENGE.</div></div><div class="challenge-copy"><span class="status">준비 중 · 모집 전</span><h3>작게 만들고,<br>배운 것을 나누는 시간.</h3><p>바이브 코딩 챌린지를 준비하고 있습니다. 일정과 참여 방법은 확정된 뒤 이곳에서 안내합니다.</p><a class="text-link" href="{{ROOT}}challenges/">챌린지 안내 <span aria-hidden="true">↗</span></a></div></div></section>'''
page('index.html','태픽 tapick.mag · AI 뉴스·툴 매거진','알아둘 변화와 써볼 도구를 고르는 AI 뉴스·툴 매거진, 태픽.',home)

resources = intro('THE LIBRARY','다음 시도를 위한<br>작은 자료실.','게시물에서 만난 내용을 다시 찾고, 내려받고, 직접 해보는 곳입니다.') + '''<section class="wrap section"><span class="label">FREE LEARNING RESOURCES</span><div class="empty"><span class="status">준비 중</span><h2>첫 무료 자료를 준비하고 있습니다.</h2><p>아직 공개된 학습 자료는 없습니다. 자료가 준비되면 내용과 형식, 직접 해볼 작은 실습을 함께 안내합니다.</p></div></section><section class="wrap section"><div class="section-head"><div><span class="label">BRAND ASSETS / 공개 자료</span><h2>태픽을 소개한다면.</h2></div></div><a class="feature-row" href="{{ROOT}}resources/brand-assets/"><div class="resource-art"><img src="{{ROOT}}assets/tapick-logo.svg" width="1400" height="340" alt="태픽 공식 로고"></div><div class="feature-copy"><span class="status lime">공개 · 다운로드 가능</span><h3>태픽 브랜드 에셋 <span aria-hidden="true">↗</span></h3><p>공식 로고, 심볼, 프로필 이미지.<br>SVG와 PNG 원본을 개별 파일로 받을 수 있습니다.</p></div></a></section><section class="wrap section"><h2>자료 수령 안내</h2><p class="body-copy">DM으로 받은 링크는 해당 자료의 수령 화면으로 바로 연결됩니다. 현재 공개된 브랜드 에셋은 팔로우 확인 없이 받을 수 있습니다. 무료 학습 자료의 댓글·DM 수령 기능은 아직 운영 전입니다.</p><a class="text-link" href="{{ROOT}}receive/">받은 링크 확인하기 <span aria-hidden="true">↗</span></a></section>'''
if LEARNING:
    learning_list=''.join(f'<a class="full-link" href="{{{{ROOT}}}}resources/{e(x["id"])}/">{e(x["title"])} <span aria-hidden="true">↗</span></a>' for x in LEARNING)
    start=resources.index('<div class="empty">')
    end=resources.index('</section>',start)
    resources=resources[:start]+learning_list+resources[end:]
page('resources/index.html','자료실 · 태픽 tapick.mag','태픽의 공개 자료와 브랜드 에셋을 확인하고 내려받으세요.',resources,'resources')

for item in DATA['resources']:
    if item['state'] != 'published': continue
    if not item.get('files'): raise ValueError('Published resources require real files')
    if item['kind']=='learning' and any(not item.get(k) for k in ['version','updated','format','contents','exercise','preview']):
        raise ValueError('Learning resources require version, update, format, contents, preview and exercise')
    resource_dir = OUT / 'resources' / item['id'] / 'downloads'
    resource_dir.mkdir(parents=True,exist_ok=True)
    downloads = ''
    hashes=[]
    for file in item['files']:
        source_root = ROOT / ('brand' if item['kind']=='brand' else 'web/materials')
        source = (source_root / file['source']).resolve()
        if not source.is_relative_to(source_root.resolve()) or not source.is_file(): raise ValueError('Missing or unsafe resource source')
        if Path(file['path']).name != file['path']: raise ValueError('Download filename must have no directories')
        target = resource_dir / file['path']
        shutil.copyfile(source,target)
        size=target.stat().st_size
        hashes.append({'file':file['path'],'bytes':size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
        downloads += f'<a class="download" href="downloads/{quote(file["path"])}" download="{e(file["path"])}"><span>{e(file["name"])}<br><small>{size:,} bytes</small></span><span aria-hidden="true">↓</span></a>'
    (resource_dir/'manifest.json').write_text(json.dumps(hashes,ensure_ascii=False,indent=2)+'\n')
    body=intro('BRAND ASSETS / v1','태픽 브랜드 에셋',e(item['description']))+f'''<section class="wrap section"><div class="narrow"><div class="breadcrumb"><a href="{{{{ROOT}}}}resources/">자료실</a> / 브랜드 에셋</div><span class="status lime">공개 자료 · 팔로우 확인 없이 다운로드</span><p class="body-copy">구성: 로고 2종(SVG·PNG), 심볼 1종(SVG), 프로필 이미지 1종(PNG)<br>버전 1 · 수정일 2026.12.06</p><div class="asset-preview"><img src="{{{{ROOT}}}}assets/tapick-logo.svg" width="1400" height="340" alt="태픽 로고 미리보기"></div><div class="asset-preview avatar"><img src="{{{{ROOT}}}}assets/tapick-avatar.png" width="1080" height="1080" alt="태픽 프로필 이미지 미리보기"></div><h2>필요한 파일을 받으세요.</h2><div class="downloads">{downloads}</div><p class="notice">공개 파일은 링크를 가진 누구나 열고 공유할 수 있습니다. SVG는 크기를 바꿔 쓸 때, PNG는 일반 이미지가 필요할 때 선택하세요. 모바일에서 미리보기로 열리면 공유 메뉴의 파일 저장을 이용하세요.</p><div class="caption"><span class="label">소개 문구 제안</span><p data-caption>태픽 tapick.mag · 알아둘 변화와 써볼 도구를 고르는 AI 뉴스·툴 매거진.</p><button class="button secondary" type="button" data-copy-caption>소개 문구 복사 <span aria-hidden="true">↗</span></button><div class="caption-status" role="status" data-copy-status></div></div><h2>바로 해볼 작은 작업</h2><p class="body-copy">태픽을 소개할 문서에 로고 PNG를 넣고 위 소개 문구를 붙여보세요. 이미지의 비율과 색을 유지하고, 글자가 작은 화면에서도 읽히는지 확인하면 됩니다.</p><details><summary>파일이 열리지 않거나 저장되지 않아요.</summary><p>링크를 길게 누르거나 새 탭에서 열어 다시 저장해 보세요. 앱 안의 브라우저에서 막히면 기본 브라우저로 열어 주세요. 개인정보나 이메일 입력은 필요하지 않습니다.</p></details><details><summary>팔로워 전용 자료인가요?</summary><p>아닙니다. 현재 브랜드 에셋은 누구나 받을 수 있는 공개 파일입니다. 이 페이지는 팔로우 상태를 조회하거나 DM을 보내지 않습니다.</p></details><a class="full-link" href="{{{{ROOT}}}}resources/">다른 자료 보기 <span aria-hidden="true">↗</span></a><a class="full-link" href="{{{{ROOT}}}}challenges/">바이브 코딩 챌린지 · 준비 중 <span aria-hidden="true">↗</span></a></div></section>'''
    if item['kind']=='learning':
        preview_path=(ROOT/'web/materials'/item['preview']).resolve()
        if not preview_path.is_relative_to((ROOT/'web/materials').resolve()) or not preview_path.is_file(): raise ValueError('Missing or unsafe resource preview')
        shutil.copyfile(preview_path,resource_dir/preview_path.name)
        caption=''
        if item.get('caption'):
            caption=f'<div class="caption"><span class="label">복사해서 사용하기</span><p data-caption>{e(item["caption"])}</p><button class="button secondary" type="button" data-copy-caption>문구 복사</button><div role="status" data-copy-status></div></div>'
        body=intro('FREE RESOURCE / v'+e(item['version']),e(item['title']),e(item['description']))+f'<section class="wrap section"><div class="narrow"><span class="status lime">공개 자료</span><p class="body-copy">형식: {e(item["format"])} · 버전 {e(item["version"])} · 수정일 {e(item["updated"])}</p><h2>자료 구성</h2><p class="body-copy">{e(item["contents"])}</p><div class="asset-preview"><img src="downloads/{quote(preview_path.name)}" alt="{e(item["title"])} 미리보기"></div><div class="downloads">{downloads}</div>{caption}<h2>바로 해볼 실습</h2><p class="body-copy">{e(item["exercise"])}</p><p class="notice">현재 자료는 URL로 직접 열고 공유할 수 있는 공개 파일입니다. 모바일에서 미리보기로 열리면 공유 메뉴에서 파일을 저장하세요.</p><a class="full-link" href="{{{{ROOT}}}}resources/">관련 자료 찾기 ↗</a><a class="full-link" href="{{{{ROOT}}}}challenges/">챌린지 · 준비 중 ↗</a></div></section>'
    page(f'resources/{item["id"]}/index.html',item['title']+' · 태픽 tapick.mag',item['description'],body,'resources')

receive = intro('RESOURCE RECEIPT','받으러 오셨나요?','받은 링크에 연결된 자료와 현재 공개 상태를 확인하세요.')+'''<section class="wrap section" data-receive><div class="narrow"><div class="receive-panel empty" data-receive-empty><span class="status">자료 확인 필요</span><h2>연결된 자료를 찾지 못했습니다.</h2><p>링크의 자료 정보가 없거나 아직 공개되지 않은 자료입니다. DM에 있는 링크 전체를 다시 열거나 자료실에서 공개된 자료를 확인해 주세요.</p><a class="button" href="{{ROOT}}resources/">공개 자료 보기 <span aria-hidden="true">↗</span></a></div><div class="receive-panel" data-receive-brand hidden><span class="status lime">공개 자료 · 다운로드 가능</span><h2>태픽 브랜드 에셋</h2><p class="body-copy">로고와 심볼, 프로필 이미지가 준비돼 있습니다. 팔로우 확인 없이 누구나 받을 수 있는 공개 자료입니다.</p><a class="button" href="{{ROOT}}resources/brand-assets/">미리보기·파일 받기 <span aria-hidden="true">↗</span></a></div><noscript><p class="notice">링크 자동 확인에는 JavaScript가 필요합니다. <a href="{{ROOT}}resources/">자료실에서 공개된 자료를 직접 확인해 주세요.</a></p></noscript><div class="notice">자료 수령에 이메일이나 개인 정보를 요구하지 않습니다. 링크를 열었다는 사실만으로 팔로우가 확인되거나 DM이 발송되지는 않습니다.</div><details><summary>댓글을 남겼는데 DM이 오지 않았어요.</summary><p>태픽의 댓글·DM 자동 자료 수령은 아직 운영 전입니다. 현재 공개된 자료는 자료실에서 바로 받을 수 있습니다. 운영을 시작하면 게시물별 요청 키워드와 수령 방법을 안내합니다.</p></details><details><summary>뒤로 가거나 새로고침해도 괜찮나요?</summary><p>받은 링크를 다시 열어 같은 공개 자료를 확인할 수 있습니다. 별도 신청이나 수령 이력을 저장하지 않으므로 중복 신청은 생기지 않습니다.</p></details></div></section>'''
receive=receive.replace('<h2>태픽 브랜드 에셋</h2>','<h2 data-receive-title>태픽 브랜드 에셋</h2>').replace('<p class="body-copy">로고와 심볼,','<p class="body-copy" data-receive-description>로고와 심볼,').replace('<a class="button" href="{{ROOT}}resources/brand-assets/">','<a class="button" data-receive-link href="{{ROOT}}resources/brand-assets/">')
catalog=[{k:x[k] for k in ['id','version','title','description']} for x in PUBLIC_RESOURCES]
receive+='<script type="application/json" data-resource-catalog>'+json.dumps(catalog,ensure_ascii=False).replace('<','\\u003c')+'</script>'
page('receive/index.html','자료 수령 · 태픽 tapick.mag','받은 링크에 연결된 공개 자료를 확인하세요.',receive,'resources')

challenges=intro('MAKE SOMETHING','바이브 코딩,<br>작은 시작을 함께.','AI와 대화하며 작은 결과물을 만들고, 배운 것을 나누는 챌린지를 준비하고 있습니다.')+'''<section class="wrap section"><div class="challenge-panel"><div class="challenge-type"><span class="eyebrow">COMING LATER</span><div class="big">IDEA.<br>BUILD.<br><em>SHARE.</em></div></div><div class="challenge-copy"><span class="status">준비 중 · 모집 전</span><h3>열린 챌린지는<br>아직 없습니다.</h3><p>일정, 진행 방식, 준비물과 참여 규칙은 확정된 뒤 공개합니다. 현재 신청·사전등록·참가비 결제는 받지 않습니다.</p><a class="text-link" href="{{ROOT}}challenges/guide/">참여 안내 확인 <span aria-hidden="true">↗</span></a></div></div><p class="notice">첫 챌린지가 준비되면 이 목록에서 기수별 안내와 참여 방법을 확인할 수 있습니다.</p></section>'''
if PUBLIC_CHALLENGES:
    challenges=intro('MAKE SOMETHING','바이브 코딩 챌린지','각 기수의 상세 안내에서 일정과 참여 조건을 확인하세요.')+'<section class="wrap section">'+''.join(f'<a class="full-link" href="{{{{ROOT}}}}challenges/{e(x["id"])}/">{e(x["title"])} ↗</a>' for x in PUBLIC_CHALLENGES)+'</section>'
page('challenges/index.html','챌린지 · 태픽 tapick.mag','바이브 코딩 챌린지의 현재 상태와 참여 안내를 확인하세요.',challenges,'challenges')
guide=intro('CHALLENGE GUIDE','함께 만들기 전,<br>알아둘 것들.','현재 챌린지는 준비 중입니다. 아래 내용은 진행 방향이며 확정된 모집 안내가 아닙니다.')+'''<section class="wrap section"><div class="narrow"><span class="status">준비 중 · 참가 접수 없음</span><ol class="steps"><li><div><h3>기수와 미션 확인</h3><p>모집이 시작되면 상세 페이지에 만들 것, 준비물, 일정과 규칙을 안내합니다.</p></div></li><li><div><h3>참여 방법 확인</h3><p>참가 자격과 신청 방법, 비용이 있다면 해당 조건까지 확정된 안내를 확인한 뒤 참여할 수 있습니다.</p></div></li><li><div><h3>만들고, 제출하고, 나누기</h3><p>진행 기수별로 미션과 제출 방법, 결과를 공유할 범위를 안내할 예정입니다.</p></div></li></ol><p class="notice">현재 이름·이메일·신청 정보를 수집하지 않습니다. 모집 알림이나 등록 완료를 약속하는 기능도 운영하지 않습니다.</p><a class="full-link" href="{{ROOT}}challenges/">챌린지 목록으로 <span aria-hidden="true">↗</span></a><a class="full-link" href="{{ROOT}}resources/">자료실 둘러보기 <span aria-hidden="true">↗</span></a></div></section>'''
page('challenges/guide/index.html','챌린지 참여 안내 · 태픽 tapick.mag','바이브 코딩 챌린지의 준비 상태와 향후 안내 항목을 확인하세요.',guide,'challenges')
# The same entry schema can publish each approved cohort at its own stable URL.
for challenge in DATA['challenges']:
    if challenge.get('state') != 'published': continue
    required=['id','title','description','schedule','rules','participation','submission']
    if any(not challenge.get(k) for k in required): raise ValueError('Incomplete published challenge')
    sections=''.join(f'<section class="wrap section"><h2>{e(label)}</h2><p class="body-copy">{e(challenge[key])}</p></section>' for key,label in [('schedule','일정'),('rules','참여 규칙'),('participation','참여 방법'),('submission','제출과 결과 공유')])
    page(f'challenges/{challenge["id"]}/index.html',challenge['title']+' · 태픽',challenge['description'],intro('CHALLENGE',e(challenge['title']),e(challenge['description']))+sections,'challenges')

privacy=intro('SITE INFORMATION','가볍게 읽고,<br>필요한 파일만.','현재 사이트의 공개 범위와 이용 방식을 안내합니다.')+'''<section class="wrap section"><div class="narrow"><h2>이 사이트는 개인 정보를 저장하지 않습니다.</h2><p class="body-copy">이 사이트는 회원가입·결제·개별 방문 분석은 운영하지 않습니다. 사이트 코드에서 쿠키나 브라우저 저장소에 방문 정보를 기록하지 않습니다. 사이트 제공 플랫폼인 GitHub Pages의 기본 요청 처리는 GitHub의 개인정보 정책을 따릅니다.</p><h2 id="challenge-waitlist">챌린지 알림 신청</h2><p class="body-copy">챌린지 페이지의 '시작 전날 알림 받기'는 구글 폼으로 연결됩니다. 받는 것은 이메일이나 인스타그램 아이디, 제미나이를 써 본 적 있는지 고른 답뿐이고, 챌린지가 열릴 때 한 번 알려 드리는 데만 씁니다. 알림을 보낸 뒤 바로 지우고, 챌린지를 열지 않게 되면 2027년 6월 30일까지 지웁니다. 지워 달라는 요청은 인스타그램 <a href="https://www.instagram.com/tapick.mag/" rel="noreferrer">@tapick.mag</a> DM으로 받습니다. 폼 응답은 Google의 개인정보처리방침을 따라 처리됩니다.</p><a class="text-link" href="https://policies.google.com/privacy?hl=ko" rel="noreferrer">Google 개인정보처리방침 <span aria-hidden="true">↗</span></a><h2>공개 자료는 공유할 수 있습니다.</h2><p class="body-copy">현재 파일은 누구나 열 수 있는 공개 자료입니다. 자료 링크를 전달받거나 열었다는 사실이 팔로우 확인을 뜻하지 않습니다. 댓글·DM 수령과 팔로우 확인 기능은 운영 전입니다.</p><h2>링크에 붙은 자료 정보</h2><p class="body-copy">자료 수령 링크에는 자료와 게시물, 캠페인을 구분하기 위한 정보가 포함될 수 있습니다. 이 사이트는 해당 정보를 저장하거나 별도 분석 서비스로 보내지 않습니다. 링크에 이름·이메일 등 개인 정보를 넣지 마세요.</p><a class="text-link" href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" rel="noreferrer">GitHub 개인정보 정책 <span aria-hidden="true">↗</span></a></div></section>'''
page('privacy/index.html','이용 안내 · 태픽 tapick.mag','태픽 사이트의 공개 파일과 이용 방식, 챌린지 알림 신청(구글 폼)에서 받는 정보를 안내합니다.',privacy)
page('404.html','페이지를 찾을 수 없습니다 · 태픽', '자료실이나 태픽 홈에서 다시 찾아보세요.',intro('PAGE NOT FOUND','찾는 페이지가 없습니다.','주소가 바뀌었거나 아직 공개되지 않은 페이지일 수 있습니다.')+'<section class="wrap section"><a class="button" href="'+BASE+'/resources/">자료실로 가기 <span aria-hidden="true">↗</span></a></section>')
(OUT/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
urls=[BASE+'/'+str(p.relative_to(OUT)).removesuffix('index.html') for p in OUT.rglob('index.html') if 'answer' not in p.parts]
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{e(url)}</loc></url>' for url in urls)+'</urlset>')
print(f'Built {len(urls)} brand pages in docs/; preserved /answer/.')

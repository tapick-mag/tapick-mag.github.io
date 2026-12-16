"""Public home (root and /home/), resource index and whole-image views."""
import json,html
from content import V3
e=lambda s:html.escape(str(s),quote=True)
def home_next(standalone,path,to):
    # Home card: the first standalone resource (resources.json), e.g. the '모두의 AI' sheet. Nothing when there is none.
    if not standalone:return ''
    r=standalone[0];link=to('resources/'+r['slug']+'/',path)
    return f'''<section class="home-next wrap"><div><p class="eyebrow">자료</p><h2>{e(r['title'])}</h2><p>{e(r['intro'])}</p><a class="read" href="{link}">자료 보기 ↗</a></div><a href="{link}"><img src="{to('downloads/'+r['file'],path)}" width="{r['width']}" height="{r['height']}" alt="{e(r['alt'])}" style="border:1px solid var(--rule)"></a></section>'''
def build_landing(data,posts,page,head,foot,to,write,art,captions,standalone=()):
    config=json.loads((V3/'inputs/presentation.json').read_text());maker=config['maker'];roles=''.join(f'<span style="display:block">{e(role)}</span>' for role in maker['roles'])
    for path in ['index.html','home/index.html']:
        body=head(path,'홈')+f'''<main id="main"><section class="intro-home wrap"><p class="eyebrow"><span class="dot"></span>태픽 · AI 소식과 도구</p><h1>읽고 써 보고,<br>다시 쓰는 AI 자료.</h1><p class="lead">AI 소식과 직접 써 본 도구,<br>다시 쓰는 자료를 나눕니다.</p><nav class="entry-links" aria-label="태픽에서 할 일"><a class="button primary" href="{to('posts/',path)}">글 읽기 <span>↗</span></a><a class="button" href="{to('resources/',path)}">자료 찾기 <span>↓</span></a><a class="button" href="{to('challenges/',path)}">챌린지 보기 <span>↗</span></a></nav></section><section class="maker wrap" aria-labelledby="maker-title"><p class="eyebrow" id="maker-title">만드는 사람</p><div class="maker-heading"><h2>{e(maker['name'])}</h2></div><p class="maker-intro" style="font-size:clamp(15px,4vw,21px);line-height:1.8">{roles}</p></section>{home_next(standalone,path,to)}</main>'''+foot(path)
        write(path,page('태픽 소개와 만드는 사람',body,path,page_type='intro'))
    path='resources/index.html';resources=[p for p in posts if p.get('resource') and p['state']=='published']
    cards=''.join(f'''<article class="resource-index-card"><p class="eyebrow">{'SKILL.md' if p['resource']['kind']=='skill' else 'TXT·복사'}</p><h2>{e(p['resource']['title'])}</h2><p>{e(p['resource']['intro'])}</p><a class="button" href="{to('resources/'+p['slug']+'/',path)}">읽기·받기 <span>↗</span></a><a class="read" href="{to('posts/'+p['slug']+'/',path)}">관련 글 읽기 ↗</a></article>''' for p in resources)
    # Standalone resources (resources.json) come first; post resources keep their order and wording.
    cards=''.join(f'''<article class="resource-index-card"><p class="eyebrow">PNG·그림</p><h2>{e(r['title'])}</h2><p>{e(r['intro'])}</p><a class="button" href="{to('resources/'+r['slug']+'/',path)}">보기·받기 <span>↗</span></a></article>''' for r in standalone)+cards
    body=head(path,'자료')+f'''<main class="wrap" id="main"><section class="category-head"><p class="eyebrow">자료</p><h1>읽고 다시 쓰는 파일</h1><p>사용 조건과 내용을 확인한 뒤 받으세요.</p></section><div data-resource-list class="resource-index">{cards}</div><section class="public-assets"><h2>브랜드 자료</h2><p>태픽 로고·심볼·프로필 이미지는 브랜드 자료 페이지에서 받을 수 있습니다.</p><a class="read" href="{to('resources/brand-assets/',path)}">브랜드 자료 받기 ↗</a></section></main>'''+foot(path)
    write(path,page('태픽 자료 목록',body,path))
    for name in art:
        path='images/'+name.removesuffix('.svg')+'/index.html';caption=captions.get(name,'태픽 자체 그림')
        body=head(path)+f'''<main class="wrap image-page" id="main"><a class="read" href="{to('posts/',path)}">← 글 목록 읽기</a><h1>그림 전체보기</h1><p>태픽 자체 그림 · 960×600 · 원본 비율</p><button class="copy" data-zoom>원본 크기로 확대</button><div class="image-view" data-image-view tabindex="0" aria-label="확대한 그림은 이 안에서 옆으로 스크롤"><img src="{to('assets/'+name,path)}" width="960" height="600" alt="{e(caption)}"></div><a class="button" download href="{to('assets/'+name,path)}">이미지 받기 ↓</a><section data-copy-scope><p data-copy-text>{e(caption)}</p><button class="copy" data-copy="caption">짧은 설명 복사</button><p data-copy-status class="copy-status" role="status"></p></section></main>'''+foot(path)
        write(path,page('태픽 자체 그림 전체보기',body,path))

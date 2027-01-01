#!/usr/bin/env python3
"""Generate the public tapick site (v4 design) into docs/. Leaves /answer/ and brand-asset routes untouched."""
from pathlib import Path
from posixpath import dirname,relpath
import json,html,hashlib,shutil,argparse
from content import V3,load,validate,load_resources
ROOT=V3.parent
# Retired public addresses that may still be shared. Each keeps a small page that sends visitors home; none is in sitemap.xml.
MOVED_HOME=['challenges/','challenges/topics/prompt-lab/','challenges/topics/vibe-coding/','images/prompt-lab/','images/vibe-coding/']

def e(text):return html.escape(str(text),quote=True)
def to(target,path):
    value=relpath(target,dirname(path) or '.')
    return value+('/' if target.endswith('/') else '')
def page(title,body,path,category='',page_type='',extra=''):
    return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer"><title>{e(title)} · 태픽</title><link rel="icon" href="{to('assets/tapick-mark.svg',path)}"><link rel="stylesheet" href="{to('site.css',path)}"><script src="{to('data.js',path)}" defer></script><script src="{to('site.js',path)}" defer></script></head><body data-category="{e(category)}" data-page="{page_type}" {extra}><a class="skip" href="#main">본문으로 건너뛰기</a>{body}</body></html>'''
def head(path,current='글'):
    return f'''<header class="header wrap"><a class="logo" href="{to('./',path)}" aria-label="태픽 홈"><img src="{to('assets/tapick-logo.svg',path)}" width="1400" height="340" alt="tapick.mag"></a><nav aria-label="주요 메뉴"><a href="{to('posts/',path)}" {'aria-current="page"' if current=='글' else ''}>글</a><a href="{to('resources/',path)}" {'aria-current="page"' if current=='자료' else ''}>자료</a></nav></header>'''
def foot(path):
    return f'''<footer class="footer wrap"><span>태픽 · tapick.mag</span><a href="{to('privacy/',path)}">사이트 안내</a></footer>'''
def moved_home(path):
    # GitHub Pages has no server redirects: meta refresh, plus a plain link where refresh is blocked.
    home=to('./',path)
    return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>태픽</title><meta http-equiv="refresh" content="0; url={home}"><link rel="canonical" href="https://tapick-mag.github.io/"></head><body><p>태픽 홈으로 이동합니다. <a href="{home}">태픽 홈</a></p></body></html>'''
def meta(post):return f'<p class="meta">{e(post["author"])} · {e(post.get("published_at") or post["created_at"])}</p>'
def card(post,categories,path,level='h2'):
    category=next(c for c in categories if c['key']==post['primary_category'])
    return f'''<article class="post-card" data-slug="{post['slug']}" data-primary-category="{category['key']}"><a href="{to('posts/'+post['slug']+'/',path)}"><div><p class="eyebrow">{e(category['name'])}</p><{level}>{e(post['title'])}</{level}><p class="summary">{e(post['summary'])}</p>{meta(post)}</div><img src="{to('assets/'+post['art'],path)}" width="960" height="600" alt="{e(post['title'])}를 설명하는 태픽 자체 그림"></a></article>'''
def tabs(categories,path,active=''):
    links=[('','전체')]+[(c['key'],c['name']) for c in categories]
    return '<nav class="tabs" aria-label="글 분류">'+''.join(f'<a href="{to("category/"+key+"/" if key else "posts/",path)}" data-cat-link="{"category/"+key+"/" if key else "posts/"}" '+('aria-current="page"' if key==active else '')+'>'+e(name)+'</a>' for key,name in links)+'</nav>'
def search(path):return f'''<form class="search" role="search" method="get"><div class="field"><label for="q">글 찾기</label><input id="q" name="q" type="search" placeholder="제목·내용·도구 이름" autocomplete="off"></div><button type="submit">찾기</button><a class="reset" data-reset href="{to('posts/',path)}">초기화</a></form>'''
def copybox(text,label='요청문 복사',kind='prompt',hint=''):
    hint=f'<p class="copy-hint">{e(hint)}</p>' if hint else ''
    return f'''<section class="copy-scope" data-copy-scope><pre class="copy-text" data-copy-text>{e(text)}</pre><button class="copy" type="button" data-copy="{kind}">{label}</button>{hint}<p class="copy-status" data-copy-status role="status"></p></section>'''
def resource_guide(guide):
    # Optional text version of an image resource (resources.json "guide"): facts, steps and one copy box per prompt ("prompts" is optional too). Empty when absent.
    if not guide:return ''
    facts=''.join(f'<dt>{e(k)}</dt><dd>{e(v)}</dd>' for k,v in guide['facts'])
    steps=''.join(f'<li>{e(x)}</li>' for x in guide['steps'])
    prompts='<h3>이렇게 시켜 보세요</h3>'+''.join(copybox(x,'이 말 복사') for x in guide['prompts']) if 'prompts' in guide else ''
    return f'''<section class="resource-guide"><p class="eyebrow">{e(guide['eyebrow'])}</p><h2>{e(guide['heading'])}</h2><dl class="facts">{facts}</dl><h3>시작하는 법</h3><ol>{steps}</ol>{prompts}<p class="notice">{e(guide['note'])}</p></section>'''
def resource_action(action):
    # Optional main button right below the intro (resources.json "action"): an outside link that opens in a new tab, with an optional "hint" paragraph under it. Empty when absent.
    if not action:return ''
    hint=f'<p class="action-hint">{e(action["hint"])}</p>' if 'hint' in action else ''
    return f'''<a class="button primary resource-action" href="{e(action['url'])}" target="_blank" rel="noopener"><strong>{e(action['label'])}<small>{e(action['note'])}</small></strong><span aria-hidden="true">↗</span></a>{hint}'''
def resource_copy(copy):
    # Optional copy box above the image (resources.json "copy"): the text to copy, a one-line template and a caution. Empty when absent.
    if not copy:return ''
    examples=''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k,v in copy.get('examples',[]))
    if examples:examples=f'<dl class="copy-examples">{examples}</dl>'
    template_hint=f'<p class="copy-hint">{e(copy["template_hint"])}</p>' if 'template_hint' in copy else ''
    box=f'''<h2>{e(copy['heading'])}</h2>{copybox(copy['text'],e(copy['button']),hint=copy.get('hint',''))}'''
    template=f'''<h2>{e(copy['template_heading'])}</h2><p><strong>{e(copy['template'])}</strong></p>{template_hint}{examples}'''
    # Optional "template_first" puts the one-line template group above the copy box.
    body=template+box if copy.get('template_first') else box+template
    return f'''<section class="resource-copy">{body}<p class="notice">{e(copy['note'])}</p></section>'''
def resource_title(r):
    # h1 of a resource page. Optional "title_lines" only sets where a narrow screen may break it; the text stays the title.
    return ' '.join(f'<span class="title-line">{e(x)}</span>' for x in r['title_lines']) if 'title_lines' in r else e(r['title'])
def resource_source(r):
    # Optional source line (resources.json "fact" + "link"). Empty when absent.
    if 'fact' not in r:return ''
    return f'''<p class="hint">{e(r['fact'])} <a href="{e(r['link']['url'])}">{e(r['link']['label'])} <span aria-hidden="true">↗</span></a></p>'''
def empty_state(filtered,any_posts,path):
    # No posts at all: say the first post is coming and point to resources. Otherwise the per-category / search wording.
    if not any_posts:
        return f'''<section class="empty" data-empty><h2>첫 글을 준비하고 있어요.</h2><p>그동안 자료를 둘러보세요.</p><a href="{to('resources/',path)}">자료 보기 ↗</a></section>'''
    return f'''<section class="empty" data-empty {'hidden' if filtered else ''}><h2>{'찾는 글이 없어요.' if filtered else '아직 이 분류의 글이 없습니다.'}</h2><p>{'검색어를 바꾸거나 전체 글로 돌아가 보세요.' if filtered else '새 글을 준비하고 있어요. 다른 분류의 글을 먼저 읽어 보세요.'}</p><a href="{to('posts/',path)}">전체 글 읽기 ↗</a></section>'''
def blocks(post):
    output=''
    for item in post['sections']:
        kind=item['type']
        if kind=='p':output+='<p>'+e(item['text'])+'</p>'
        elif kind=='h2':output+='<h2'+(' id="'+e(item['id'])+'"' if item.get('id') else '')+'>'+e(item['text'])+'</h2>'
        elif kind=='code':output+=f'''<div class="code" tabindex="0" role="region" aria-label="{e(item['label'])}"><pre><code>{e(item['text'])}</code></pre></div><p class="hint">{e(item['label'])}. 긴 줄은 이 안에서 옆으로 스크롤하세요.</p>'''
        elif kind=='prompt':output+=copybox(post['prompt'])
        elif kind=='table':
            heads=''.join('<th scope="col">'+e(x)+'</th>' for x in item['headers'])
            rows=''.join('<tr>'+''.join('<td>'+e(x)+'</td>' for x in row)+'</tr>' for row in item['rows'])
            output+=f'<div class="table-scroll" tabindex="0" role="region" aria-label="{e(item["caption"])}"><table><thead><tr>{heads}</tr></thead><tbody>{rows}</tbody></table></div><p class="hint">{e(item["caption"])}. 긴 표는 이 안에서 옆으로 스크롤하세요.</p>'
    return output
def related(post,posts):
    pool=[p for p in posts if p['slug']!=post['slug'] and p['state']==post['state']]
    return sorted(pool,key=lambda p: (-(100 if p['primary_category']==post['primary_category'] else 0)-len(set(p['tags'])&set(post['tags'])),p['slug']))[:2]
from graphics import graphics,CAPTIONS
def illustration(post,path):
    art=post['art'];caption=CAPTIONS.get(art,post['summary'])
    return f'''<figure class="post-figure"><a href="{to('images/'+art.removesuffix('.svg')+'/',path)}" aria-label="그림 전체보기"><img class="cover" src="{to('assets/'+art,path)}" width="960" height="600" alt="{e(caption)}"></a><figcaption>태픽 자체 그림</figcaption><details class="image-actions"><summary>그림 전체보기·받기·설명 복사</summary><p>{e(caption)}</p><div class="action-row"><a href="{to('images/'+art.removesuffix('.svg')+'/',path)}">전체보기·확대 ↗</a><a download href="{to('assets/'+art,path)}">이미지 받기 ↓</a></div><div data-copy-scope><span data-copy-text hidden>{e(caption)}</span><button class="copy" data-copy="caption">짧은 설명 복사</button><p data-copy-status role="status" class="copy-status"></p></div></details></figure>'''

def build(data,out,resources=None):
    validate(data);out=Path(out)
    resources=load_resources(V3/'inputs/resources.json',data) if resources is None else resources;out.mkdir(parents=True,exist_ok=True)
    generated=[]
    def write(path,text):
        file=out/path;file.parent.mkdir(parents=True,exist_ok=True);file.write_text(text);generated.append(path)
    cats=sorted(data['categories'],key=lambda c:c['order'])
    posts=[dict(p) for p in data['posts'] if p['state']!='draft']
    art=graphics()
    for post in posts:
        post['art']=post.get('art') if post.get('art') in art else 'generic.svg'
        category=next(c for c in cats if c['key']==post['primary_category'])
        post['search_text']=' '.join([post['title'],post['summary'],category['name']]+post['tags']+[json.dumps(b,ensure_ascii=False) for b in post['sections']])
    write('data.js','window.TAPICK_ROOT=new URL("./",document.currentScript.src).href;window.TAPICK_DATA='+json.dumps({'categories':cats,'posts':posts},ensure_ascii=False)+';')
    for name,target in [('style.css','site.css'),('app.js','site.js')]:write(target,(V3/'source'/name).read_text()+((V3/'source/v4.css').read_text() if name=='style.css' else ''))
    used={p['art'] for p in posts}
    art={name:text for name,text in art.items() if name in used}
    for name,text in art.items():write('assets/'+name,text)
    # Logo, mark and Pretendard are the same bytes already published by the brand build (brand/, answer/assets/).
    for source,name in [(ROOT/'brand/1-logo.svg','tapick-logo.svg'),(ROOT/'brand/1-mark.svg','tapick-mark.svg'),(ROOT/'answer/assets/PretendardVariable.woff2','PretendardVariable.woff2'),(ROOT/'answer/assets/Pretendard-LICENSE.txt','Pretendard-LICENSE.txt')]:
        target=out/'assets'/name;target.parent.mkdir(exist_ok=True);shutil.copyfile(source,target);generated.append('assets/'+name)
    visible=[p for p in posts if p['state']=='published']
    for cat in [None]+cats:
        path='category/'+cat['key']+'/index.html' if cat else 'posts/index.html'
        intro=f'<section class="category-head"><p class="eyebrow">글 분류</p><h1>{e(cat["name"])}</h1><p>{e(cat["description"])}</p></section>' if cat else ''
        if not cat:
            intro='<section class="category-head"><p class="eyebrow">글</p><h1>읽고, 다시 써 보기</h1><p>AI 소식과 도구를 읽고 필요한 자료를 찾아보세요.</p></section>'
        filtered=[p for p in visible if not cat or p['primary_category']==cat['key']]
        body=head(path)+f'''<main class="wrap" id="main">{intro}{tabs(cats,path,cat['key'] if cat else '')}<div class="section-title"><h2>{'최근 글' if not cat else '전체 글'}</h2><span class="meta" data-count>{len(filtered)}개</span></div>{search(path) if visible else ''}<div class="list" data-list>{''.join(card(p,cats,path) for p in filtered)}</div>{empty_state(filtered,bool(visible),path)}</main>'''+foot(path)
        write(path,page(cat['name'] if cat else '태픽 글 모음',body,path,cat['key'] if cat else ''))
    for post in posts:
        path='posts/'+post['slug']+'/index.html';cat=next(c for c in cats if c['key']==post['primary_category'])
        related_posts=related(post,posts)
        extra=''
        if post.get('source'):
            source=post['source'];extra=f'''<section class="resource-box"><h2>출처와 날짜</h2><p>발표 {source['announced']} · 예정 {source['scheduled']}<br>원문 확인 {source['checked']}</p><a class="source-link" data-source-link href="{e(source['url'])}">{e(source['label'])} <span aria-hidden="true">↗</span></a><p class="hint">GitHub의 1차 출처로 이동합니다.</p></section>'''
        if post.get('resource'):
            r=post['resource'];extra+=f'''<aside class="resource-box"><p class="eyebrow">관련 자료</p><h2>{e(r['title'])}</h2><p>{e(r['intro'])}</p><a class="read" data-resource-link href="{to('resources/'+post['slug']+'/',path)}">관련 자료 읽기·받기 <span aria-hidden="true">↗</span></a></aside>'''
            resource_text=(V3/'inputs'/r['source']).read_text() if r['kind']=='skill' else post['prompt']+'\n'
            write('downloads/'+r['file'],resource_text)
            resource_path='resources/'+post['slug']+'/index.html'
            resource_body=head(resource_path,'자료')+f'''<main class="reading resource-page" id="main"><a class="back" href="{to('posts/'+post['slug']+'/',resource_path)}">← 글로 돌아가기</a><p class="eyebrow">관련 자료</p><h1>{e(r['title'])}</h1><p class="intro">{e(r['intro'])}</p><div class="body"><details class="resource-preview"><summary>파일 미리보기</summary><pre data-file-preview>{e(resource_text)}</pre></details><a class="download" data-download href="{to('downloads/'+r['file'],resource_path)}" download="{Path(r['file']).name}"><span>{Path(r['file']).name} 받기<small>{len(resource_text.encode()):,} bytes · UTF-8</small></span><span aria-hidden="true">↓</span></a><p>미리보기로 열리면 기기의 공유 메뉴에서 파일로 저장하세요.</p><p><a class="read" href="{to('posts/'+post['slug']+'/',resource_path)}">글 다시 읽기 ↗</a></p></div></main>'''+foot(resource_path)
            write(resource_path,page(r['title'],resource_body,resource_path))
        body=head(path)+f'''<main class="reading" id="main"><a class="back" href="{to('category/'+cat['key']+'/',path)}">← {e(cat['name'])} 글 읽기</a><p class="eyebrow" data-post-category="{cat['key']}">{e(cat['name'])}</p><h1>{e(post['title'])}</h1>{illustration(post,path)}<p class="intro">{e(post['summary'])}</p>{meta(post)}<div class="tags">{''.join('<span>#'+e(tag)+'</span>' for tag in post['tags'])}</div><div class="body">{blocks(post)}{extra}<section class="related" data-related><h2>관련 글</h2>{''.join(card(p,cats,path,'h3') for p in related_posts)}</section></div></main>'''+foot(path)
        write(path,page(post['title'],body,path))
    for r in resources['resources']:
        # Standalone image resource: the page shows the original PNG (long-press to save on phones) and a download button.
        target=out/'downloads'/r['file'];target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(V3/'inputs'/r['source'],target);generated.append('downloads/'+r['file'])
        resource_path='resources/'+r['slug']+'/index.html';image=to('downloads/'+r['file'],resource_path);size=target.stat().st_size
        resource_body=head(resource_path,'자료')+f'''<main class="reading resource-page" id="main"><a class="back" href="{to('resources/',resource_path)}">← 자료 목록 보기</a><p class="eyebrow">그림 자료</p><h1>{resource_title(r)}</h1><p class="intro">{e(r['intro'])}</p><div class="body">{resource_action(r.get('action'))}{resource_copy(r.get('copy'))}<img src="{image}" width="{r['width']}" height="{r['height']}" alt="{e(r['alt'])}" style="width:100%;border:1px solid var(--rule);margin:23px 0 0"><a class="download" data-download href="{image}" download="{e(r['file'])}"><span>{e(r['button'])}<small>{e(r['file'])} · {r['width']}×{r['height']} PNG · {size:,} bytes</small></span><span aria-hidden="true">↓</span></a><p>{e(r['hint'])}</p>{resource_guide(r.get('guide'))}{resource_source(r)}</div></main>'''+foot(resource_path)
        write(resource_path,page(r['title'],resource_body,resource_path))
    from landing import build_landing
    build_landing(data,posts,page,head,foot,to,write,art,CAPTIONS,resources['resources'])
    for moved in MOVED_HOME:write(moved+'index.html',moved_home(moved+'index.html'))
    # Pages kept from the first public build (legacy style): brand assets, receipt route, site notice.
    legacy=['privacy/','receive/','resources/brand-assets/']
    pages=sorted({p.removesuffix('index.html') for p in generated if p.endswith('index.html') and not p.startswith('home/')}-set(MOVED_HOME)|set(legacy))
    write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>https://tapick-mag.github.io/{p}</loc></url>' for p in pages)+'</urlset>\n')
    manifest=V3/'generated.json'
    old=json.loads(manifest.read_text()).get('files',[]) if manifest.exists() else []
    for previous in set(old)-set(generated):
        stale=out/previous
        if stale.is_file() and stale.resolve().is_relative_to(out.resolve()):
            stale.unlink()
            # Drop folders the removed file leaves empty (e.g. posts/<slug>/), never out itself.
            folder=stale.parent
            while folder!=out and folder.resolve().is_relative_to(out.resolve()) and not any(folder.iterdir()):folder.rmdir();folder=folder.parent
    manifest.write_text(json.dumps({'files':sorted(generated)},indent=2))
    print(json.dumps({'output':str(out),'categories':len(cats),'listedPosts':len(visible),'publishedPosts':sum(p['state']=='published' for p in posts),'generatedFiles':len(generated)},ensure_ascii=False))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--data',type=Path,default=V3/'inputs/content.json');parser.add_argument('--out',type=Path,default=ROOT/'docs');parser.add_argument('--resources',type=Path,default=V3/'inputs/resources.json');args=parser.parse_args();data=load(args.data);build(data,args.out,load_resources(args.resources,data))

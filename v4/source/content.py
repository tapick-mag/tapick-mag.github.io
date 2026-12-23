#!/usr/bin/env python3
"""Public tapick site data (v4 design). Validate before changing data or generated pages."""
from pathlib import Path
from datetime import date,datetime
import argparse,json,re,sys
V3=Path(__file__).resolve().parents[1]
STATES={'upcoming':'모집 예정','open':'모집 중','full':'정원 마감','closed':'접수 종료','running':'진행 중','ended':'종료'}

def require(ok,message):
    if not ok:raise ValueError(message)
def key(value):return isinstance(value,str) and re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',value)
def validate(data,challenges):
    cats=data.get('categories',[]);require(isinstance(cats,list) and cats,'중앙 분류 등록 목록이 필요합니다.')
    keys=[];orders=[]
    for category in cats:
        require(key(category.get('key')),'분류 키는 영문 소문자·숫자·하이픈으로 적습니다.')
        require(all(isinstance(category.get(f),str) and category[f].strip() for f in ['name','description']),'분류 이름·설명이 필요합니다.')
        require(type(category.get('order')) is int,'분류 노출 순서는 정수여야 합니다.')
        keys.append(category['key']);orders.append(category['order'])
    require(len(keys)==len(set(keys)),'중복된 분류 키입니다.');require(len(orders)==len(set(orders)),'분류 노출 순서가 중복됐습니다.')
    slugs=[]
    for post in data.get('posts',[]):
        slug=post.get('slug');require(key(slug),'글 주소 키가 올바르지 않습니다.')
        category=post.get('primary_category')
        require(isinstance(category,str) and category, f'{slug}: 주 분류는 정확히 한 개의 문자열이어야 합니다.')
        require(category in keys,f'{slug}: 등록되지 않은 주 분류 {category!r}입니다.')
        require(post.get('state') in ['published','draft'],f'{slug}: state는 published/draft 중 하나입니다.')
        require(all(isinstance(post.get(f),str) and post[f].strip() for f in ['title','summary','author','created_at']),f'{slug}: 제목·요약·작성자·작성일이 필요합니다.')
        date.fromisoformat(post['created_at'])
        if post['state']=='published':date.fromisoformat(post.get('published_at',''))
        require(isinstance(post.get('tags'),list) and all(isinstance(t,str) for t in post['tags']),f'{slug}: 도구 태그는 문자열 목록입니다.')
        require(isinstance(post.get('sections'),list) and post['sections'],f'{slug}: 본문이 필요합니다.')
        for block in post['sections']:
            require(block.get('type') in ['p','h2','code','table','prompt'],f'{slug}: 알 수 없는 본문 블록입니다.')
            if block['type'] in ['p','h2','code']:require(isinstance(block.get('text'),str) and block['text'],f'{slug}: 본문 블록 내용이 필요합니다.')
            if block['type']=='table':require(block.get('headers') and all(len(row)==len(block['headers']) for row in block.get('rows',[])),f'{slug}: 표의 열 수가 다릅니다.')
            if block['type']=='prompt':require(post.get('prompt'),f'{slug}: 요청문 원문이 없습니다.')
        if post.get('resource'):
            resource=post['resource'];require(resource.get('kind') in ['skill','prompt'],f'{slug}: 자료 종류가 올바르지 않습니다.')
            file=Path(resource.get('file',''));require(str(file)!='.' and not file.is_absolute() and '..' not in file.parts,f'{slug}: 자료 경로가 올바르지 않습니다.')
            if resource['kind']=='skill':
                src=(V3/'inputs'/resource.get('source','')).resolve();require(src.is_relative_to((V3/'inputs').resolve()) and src.is_file(),f'{slug}: inputs 안의 SKILL.md 원본이 필요합니다.')
            else:require(post.get('prompt'),f'{slug}: TXT로 받을 요청문이 없습니다.')
        slugs.append(slug)
    require(len(slugs)==len(set(slugs)),'중복된 글 주소 키입니다.')
    require(data.get('featured') is None or data['featured'] in slugs,'대표 글 주소 키를 확인하세요.')
    require(challenges.get('registration')=='preparing','접수 서버가 없으므로 챌린지 신청은 preparing 상태만 허용합니다.')
    require(not challenges.get('cohorts'),'확정된 기수가 없으므로 공개 데이터에 기수를 넣지 않습니다.')
    topic_ids=[]
    for topic in challenges.get('topics',[]):
        require(key(topic.get('id')) and topic.get('title') and topic.get('description'),'챌린지 주제 ID·제목·설명이 필요합니다.');topic_ids.append(topic['id'])
    require(len(topic_ids)==len(set(topic_ids)),'챌린지 주제 ID가 중복됐습니다.')
    require(challenges.get('waitlist_url','').startswith('https://docs.google.com/forms/'),'알림 신청 주소는 https://docs.google.com/forms/ 로 시작하는 구글 폼이어야 합니다.')
    challenge=challenges.get('challenge');require(isinstance(challenge,dict),'확정된 챌린지(challenge)가 필요합니다.')
    require(all(isinstance(challenge.get(f),str) and challenge[f].strip() for f in ['eyebrow','title','summary','button','when','needs','how','keeps']),'챌린지 표시·제목·한 줄·버튼·언제·준비물·어떻게·남는 것이 비어 있습니다.')
    days=challenge.get('days');require(isinstance(days,list) and len(days)==3 and all(isinstance(d,str) and d.strip() for d in days),'챌린지 days는 빈 값 없는 3개여야 합니다.')
    ids=[];pairs=[]
    for cohort in challenges.get('cohorts',[]):
        require(key(cohort.get('id')),'기수 고유 ID가 올바르지 않습니다.')
        require(cohort.get('topic_id') in topic_ids,'등록되지 않은 챌린지 주제입니다.')
        require(type(cohort.get('number')) is int and cohort['number']>0,'기수 번호는 양의 정수입니다.')
        require(type(cohort.get('capacity')) is int and cohort['capacity']>0,'정원은 양의 정수입니다.')
        require(cohort.get('state') in STATES,'모집 상태를 확인하세요.')
        times=[datetime.fromisoformat(cohort.get(f,'')) for f in ['registration_start','registration_end','starts_at','ends_at']]
        require(all(t.tzinfo for t in times) and times[0]<times[1]<=times[2]<times[3],'모집·진행 일정의 순서와 시간대가 올바르지 않습니다.')
        require(not any(f in cohort for f in ['applicants','applications','email','phone','members']),'정적 데이터에 개인정보·개인 접수 내역을 넣지 않습니다.')
        ids.append(cohort['id']);pairs.append((cohort['topic_id'],cohort['number']))
    require(len(ids)==len(set(ids)),'기수 고유 ID가 중복됐습니다.')
    require(len(pairs)==len(set(pairs)),'같은 주제의 기수 번호가 중복됐습니다.')
    return data,challenges

def validate_resources(resources,data):
    """Standalone resources (not attached to a post), e.g. an image guide. Shown first on /resources/."""
    items=resources.get('resources',[]);require(isinstance(items,list),'resources는 목록이어야 합니다.')
    taken={p['slug'] for p in data.get('posts',[]) if p.get('resource')}|{'brand-assets'};files=set()
    for item in items:
        slug=item.get('slug');require(key(slug),'자료 주소 키가 올바르지 않습니다.')
        require(slug not in taken,f'{slug}: 이미 쓰는 자료 주소 키입니다.');taken.add(slug)
        require(item.get('kind')=='image',f'{slug}: 따로 두는 자료는 image만 허용합니다.')
        require(all(isinstance(item.get(f),str) and item[f].strip() for f in ['title','intro','alt','button','hint']),f'{slug}: 제목·설명·대체 글·단추·안내가 필요합니다.')
        require(all(type(item.get(f)) is int and item[f]>0 for f in ['width','height']),f'{slug}: 그림 크기는 양의 정수입니다.')
        file=item.get('file','');require(re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*\.png',file or '') and file not in files,f'{slug}: 받을 파일 이름은 겹치지 않는 영문 소문자 .png입니다.');files.add(file)
        src=(V3/'inputs'/item.get('source','')).resolve();require(src.is_relative_to((V3/'inputs').resolve()) and src.is_file() and src.suffix=='.png',f'{slug}: inputs 안의 PNG 원본이 필요합니다.')
        head=src.read_bytes()[:24];require(head[:8]==b'\x89PNG\r\n\x1a\n' and (int.from_bytes(head[16:20],'big'),int.from_bytes(head[20:24],'big'))==(item['width'],item['height']),f'{slug}: PNG 원본이 아니거나 크기가 width·height와 다릅니다.')
        guide=item.get('guide')
        if guide is not None:
            # Optional text version shown under the image: strings, [label, value] facts, and non-empty string lists.
            text=lambda v:isinstance(v,str) and v.strip()
            require(isinstance(guide,dict) and all(text(guide.get(f)) for f in ['eyebrow','heading','note']),f'{slug}: guide의 머리·제목·주의는 글이어야 합니다.')
            require(isinstance(guide.get('facts'),list) and guide['facts'] and all(isinstance(x,list) and len(x)==2 and all(text(v) for v in x) for x in guide['facts']),f'{slug}: guide.facts는 [이름, 값] 글 짝의 목록입니다.')
            # prompts is optional; when present it must be a non-empty string list like steps.
            require(all(isinstance(guide.get(f),list) and guide[f] and all(text(v) for v in guide[f]) for f in ['steps']+(['prompts'] if 'prompts' in guide else [])),f'{slug}: guide.steps·prompts는 글 목록입니다.')
        if 'title_lines' in item:
            # Optional line breaks for the page's h1: the lines joined by a space are the title.
            lines=item['title_lines']
            require(isinstance(lines,list) and lines and all(isinstance(x,str) and x.strip() for x in lines) and ' '.join(lines)==item['title'],f'{slug}: title_lines는 빈칸으로 이으면 title과 같은 글 목록이어야 합니다.')
        if 'action' in item:
            # Optional outside link shown as the main button right below the intro.
            action=item['action']
            require(isinstance(action,dict) and all(isinstance(action.get(f),str) and action[f].strip() for f in ['label','note','url']) and action['url'].startswith('https://'),f'{slug}: action의 단추 글·작은 글·주소(https)는 비지 않은 글이어야 합니다.')
            if 'hint' in action:require(isinstance(action['hint'],str) and action['hint'].strip(),f'{slug}: action.hint는 비지 않은 글이어야 합니다.')
        if 'copy' in item:
            copy=item['copy']
            # Optional copy box shown above the image: the text to copy, a one-line template and a caution.
            require(isinstance(copy,dict) and all(isinstance(copy.get(f),str) and copy[f].strip() for f in ['heading','text','button','template_heading','template','note']),f'{slug}: copy의 제목·글·단추·틀 제목·틀·주의는 비지 않은 글이어야 합니다.')
            if 'hint' in copy:require(isinstance(copy['hint'],str) and copy['hint'].strip(),f'{slug}: copy.hint는 비지 않은 글이어야 합니다.')
            if 'template_hint' in copy:require(isinstance(copy['template_hint'],str) and copy['template_hint'].strip(),f'{slug}: copy.template_hint는 비지 않은 글이어야 합니다.')
            if 'examples' in copy:require(isinstance(copy['examples'],list) and copy['examples'] and all(isinstance(x,list) and len(x)==2 and all(isinstance(v,str) and v.strip() for v in x) for x in copy['examples']),f'{slug}: copy.examples는 [이름, 글] 짝의 목록이어야 합니다.')
        if 'fact' in item or 'link' in item:
            # Optional source line: fact and link come together or not at all.
            fact,link=item.get('fact'),item.get('link')
            require(isinstance(fact,str) and fact.strip() and isinstance(link,dict) and isinstance(link.get('label'),str) and link['label'] and str(link.get('url','')).startswith('https://'),f'{slug}: 사실 표기(fact)와 공식 안내 링크(link, https)는 둘 다 있거나 둘 다 없어야 합니다.')
    return resources
def load_resources(path,data):return validate_resources(json.loads(Path(path).read_text()),data) if Path(path).exists() else {'resources':[]}

def load(path,challenge_path):return validate(json.loads(Path(path).read_text()),json.loads(Path(challenge_path).read_text()))
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data',type=Path,default=V3/'inputs/content.json')
    parser.add_argument('--challenge-data',type=Path,default=V3/'inputs/challenges.json')
    sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('validate')
    for name in ['add','category-add','topic-add','cohort-add']:sub.add_parser(name).add_argument('--file',type=Path,required=True)
    change=sub.add_parser('set-category');change.add_argument('slug');change.add_argument('category')
    build=sub.add_parser('build');build.add_argument('--out',type=Path,default=V3.parent/'docs')
    args=parser.parse_args()
    try:
        data,challenges=load(args.data,args.challenge_data)
        if args.command=='validate':print(json.dumps({'valid':True,'categories':len(data['categories']),'posts':len(data['posts']),'topics':len(challenges['topics']),'cohorts':len(challenges['cohorts'])}));return
        if args.command=='build':
            from build_v4 import build
            build(data,challenges,args.out);return
        if args.command=='set-category':
            post=next((p for p in data['posts'] if p['slug']==args.slug),None);require(post is not None,'변경할 글이 없습니다.');post['primary_category']=args.category
        else:
            item=json.loads(args.file.read_text())
            if args.command=='add':data['posts'].append(item)
            elif args.command=='category-add':data['categories'].append(item)
            elif args.command=='topic-add':challenges['topics'].append(item)
            elif args.command=='cohort-add':challenges['cohorts'].append(item)
        validate(data,challenges)
        target=args.challenge_data if args.command in ['topic-add','cohort-add'] else args.data
        target.write_text(json.dumps(challenges if target==args.challenge_data else data,ensure_ascii=False,indent=2)+'\n')
        print(json.dumps({'updated':str(target),'command':args.command},ensure_ascii=False))
    except (ValueError,KeyError,TypeError) as error:parser.exit(2,'입력 오류: '+str(error)+'\n')
if __name__=='__main__':main()

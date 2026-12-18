"""Public challenge topics. Registration is 'preparing': the site takes no submission and stores no personal data;
the waitlist is an outside Google Form linked from the hero. Topics with "listed": false keep their pages but leave the list."""
import html
from graphics import CAPTIONS
e=lambda value:html.escape(str(value),quote=True)
PREPARING='신청 준비 중'
def build_challenges(data,page,head,foot,to,write):
    topics=data['topics']
    def notice():return '<p class="notice" data-registration="preparing">챌린지 신청은 준비 중입니다. 일정과 정원이 정해지면 이 페이지에서 알려 드릴게요. 대기 신청은 구글 폼으로 받아요. 연락처와 관심 주제만 받고, 열리면 한 번 알려 드린 뒤 지워요.</p>'
    def art(topic,path):
        name=topic.get('art','generic.svg')
        return f'''<img class="challenge-art" src="{to('assets/'+name,path)}" width="960" height="600" alt="{e(CAPTIONS.get(name,topic['description']))}">'''
    def card(topic,path,level='h3'):
        return f'''<article class="cohort state-upcoming" data-topic="{topic['id']}"><a class="art-link" href="{to('challenges/topics/'+topic['id']+'/',path)}" aria-label="{e(topic['title'])} 자세히 읽기">{art(topic,path)}</a><div class="cohort-info"><p class="state-label" data-registration="preparing">{PREPARING}</p><{level}>{e(topic['title'])}</{level}><p class="goal">{e(topic['description'])}</p><p>일정·정원은 정해지면 알려 드립니다.</p><a class="button primary" href="{to('challenges/topics/'+topic['id']+'/',path)}">주제 자세히 읽기 <span>↗</span></a></div></article>'''
    def art_actions(topic,path):
        name=topic.get('art','generic.svg');caption=CAPTIONS.get(name,topic['description'])
        return f'''<details class="image-actions"><summary>결과물 그림 전체보기·받기·설명 복사</summary><div class="action-row"><a data-challenge-image href="{to('images/'+name.removesuffix('.svg')+'/',path)}">전체보기·확대 ↗</a><a download href="{to('assets/'+name,path)}">이미지 받기 ↓</a></div><section data-copy-scope><p data-copy-text>{e(caption)}</p><button class="copy" data-copy="caption">짧은 설명 복사</button><p class="copy-status" data-copy-status role="status"></p></section></details>'''
    def waitlist_card(topic):
        return f'''<article class="cohort waitlist-topic state-upcoming" data-waitlist-topic="{e(topic['id'])}"><div class="cohort-info"><p class="state-label" data-registration="preparing">준비 중</p><h3>{e(topic['title'])}</h3><p class="dose">{e(topic['dose'])}</p><p class="keeps"><strong>남는 것</strong>{e(topic['keeps'])}</p></div></article>'''
    path='challenges/index.html';listed=[t for t in topics if t.get('listed',True)]
    body=head(path,'챌린지')+f'''<main id="main"><section class="challenge-hero"><div class="wrap"><p class="eyebrow">챌린지 · 준비 중</p><h1>보기만 한 AI,<br>내 일에 써먹기</h1><p>3일 동안 귀찮은 일 하나를 AI한테 넘겨 보고 결과물 하나를 남기는 챌린지를 준비 중이에요.</p><a class="button primary" data-waitlist href="{e(data['waitlist_url'])}" target="_blank" rel="noopener">열리면 알려 주세요 <span aria-hidden="true">↗</span></a><p class="challenge-disclaimer">연락처 하나와 관심 주제만 받아요. 열리면 한 번 알려 드리고 지워요. 자세한 건 <a href="{to('privacy/',path)}#challenge-waitlist">이용 안내</a></p></div></section><div class="wrap">'''
    body+='<section class="challenge-group" id="topics"><h2>준비 중인 주제</h2><p class="group-note">일정·정원은 정해지면 알려 드려요.</p><div class="cohorts waitlist-topics">'+''.join(waitlist_card(t) for t in data['waitlist_topics'])+'</div></section>'
    if listed:body+='<section class="challenge-group"><h2>챌린지 주제</h2><div class="cohorts">'+''.join(card(t,path) for t in listed)+'</div></section>'
    body+=notice()+'</div></main>'+foot(path)
    write(path,page('태픽 챌린지',body,path,page_type='challenge'))
    for topic in topics:
        topic_path='challenges/topics/'+topic['id']+'/index.html'
        topic_body=head(topic_path,'챌린지')+f'''<main class="reading challenge-reading" id="main"><p class="state-label" data-registration="preparing">{PREPARING}</p><h1>{e(topic['title'])}</h1><p class="goal">{e(topic['description'])}</p>{art(topic,topic_path)}{art_actions(topic,topic_path)}{notice()}<p><a class="read" href="{to('challenges/',topic_path)}">← 전체 챌린지 보기</a></p></main>'''+foot(topic_path)
        write(topic_path,page(topic['title'],topic_body,topic_path,page_type='challenge'))

"""Public challenge page. One confirmed challenge lives in challenges.json["challenge"]. Registration stays 'preparing':
the site takes no submission and stores no personal data; the start-day reminder is an outside Google Form linked
from the hero. Old topics with "listed": false keep their pages but are not linked from /challenges/."""
import html,re
from graphics import CAPTIONS
e=lambda value:html.escape(str(value),quote=True)
PREPARING='신청 준비 중'
def build_challenges(data,page,head,foot,to,write):
    topics=data['topics']
    def notice(topic=False):return '<p class="notice" data-registration="preparing">'+('챌린지 신청은 준비 중입니다. ' if topic else '')+'알림 신청은 구글 폼으로 받아요. 연락처와 제미나이를 써 본 적 있는지만 받고, 시작 전날 한 번 알려 드린 뒤 지워요.</p>'
    def art(topic,path):
        name=topic.get('art','generic.svg')
        return f'''<img class="challenge-art" src="{to('assets/'+name,path)}" width="960" height="600" alt="{e(CAPTIONS.get(name,topic['description']))}">'''
    def card(topic,path,level='h3'):
        return f'''<article class="cohort state-upcoming" data-topic="{topic['id']}"><a class="art-link" href="{to('challenges/topics/'+topic['id']+'/',path)}" aria-label="{e(topic['title'])} 자세히 읽기">{art(topic,path)}</a><div class="cohort-info"><p class="state-label" data-registration="preparing">{PREPARING}</p><{level}>{e(topic['title'])}</{level}><p class="goal">{e(topic['description'])}</p><p>일정·정원은 정해지면 알려 드립니다.</p><a class="button primary" href="{to('challenges/topics/'+topic['id']+'/',path)}">주제 자세히 읽기 <span>↗</span></a></div></article>'''
    def art_actions(topic,path):
        name=topic.get('art','generic.svg');caption=CAPTIONS.get(name,topic['description'])
        return f'''<details class="image-actions"><summary>결과물 그림 전체보기·받기·설명 복사</summary><div class="action-row"><a data-challenge-image href="{to('images/'+name.removesuffix('.svg')+'/',path)}">전체보기·확대 ↗</a><a download href="{to('assets/'+name,path)}">이미지 받기 ↓</a></div><section data-copy-scope><p data-copy-text>{e(caption)}</p><button class="copy" data-copy="caption">짧은 설명 복사</button><p class="copy-status" data-copy-status role="status"></p></section></details>'''
    c=data['challenge'];ig='<a href="https://www.instagram.com/tapick.mag/" target="_blank" rel="noopener">@tapick.mag</a>'
    title=e(c['title']).replace(', ',',<br>',1);how=ig.join(e(part) for part in c['how'].split('@tapick.mag'))
    path='challenges/index.html';listed=[t for t in topics if t.get('listed',True)]
    body=head(path,'챌린지')+f'''<main id="main"><section class="challenge-hero"><div class="wrap"><p class="eyebrow">{e(c['eyebrow'])}</p><h1>{title}</h1><p>{e(c['summary'])}</p><a class="button primary" data-waitlist href="{e(data['waitlist_url'])}" target="_blank" rel="noopener">{e(c['button'])} <span aria-hidden="true">↗</span></a><p class="challenge-disclaimer">연락처 하나와 제미나이를 써 본 적 있는지만 받아요. 시작 전날 한 번 알려 드리고 지워요. 자세한 건 <a href="{to('privacy/',path)}#challenge-waitlist">이용 안내</a></p></div></section><div class="wrap">'''
    keep=lambda text:re.sub(r'\((.*?)\)',r'<span class="nowrap">(\1)</span>',e(text))  # 괄호 안 말은 줄바꿈으로 가르지 않는다
    days=''.join(f'<li><strong>{i}일</strong><span>{keep(d)}</span></li>' for i,d in enumerate(c['days'],1))
    body+=f'''<section class="challenge-group challenge-plan" id="plan"><dl class="facts"><dt>언제</dt><dd>{e(c['when'])}</dd><dt>준비물</dt><dd>{e(c['needs'])}</dd><dt>어떻게</dt><dd>{how}</dd></dl><h2>3일 동안 하는 일</h2><ol class="challenge-days">{days}</ol><p class="challenge-keeps"><strong>끝나면 남는 것</strong>{e(c['keeps'])}</p></section>'''
    if listed:body+='<section class="challenge-group"><h2>챌린지 주제</h2><div class="cohorts">'+''.join(card(t,path) for t in listed)+'</div></section>'
    body+=notice()+'</div></main>'+foot(path)
    write(path,page('태픽 챌린지',body,path,page_type='challenge'))
    for topic in topics:
        topic_path='challenges/topics/'+topic['id']+'/index.html'
        topic_body=head(topic_path,'챌린지')+f'''<main class="reading challenge-reading" id="main"><p class="state-label" data-registration="preparing">{PREPARING}</p><h1>{e(topic['title'])}</h1><p class="goal">{e(topic['description'])}</p>{art(topic,topic_path)}{art_actions(topic,topic_path)}{notice(True)}<p><a class="read" href="{to('challenges/',topic_path)}">← 전체 챌린지 보기</a></p></main>'''+foot(topic_path)
        write(topic_path,page(topic['title'],topic_body,topic_path,page_type='challenge'))

"""Original tapick SVG scenes. No third-party image or logo content."""
import html
def txt(x,y,text,size=44,fill='#171717',weight=700):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}">{html.escape(text)}</text>'
def rect(x,y,w,h,fill='#F5F3EC',radius=18):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="#171717" stroke-width="3"/>'
def person(x,y):
    return f'<g transform="translate({x} {y})"><circle cx="0" cy="0" r="36" fill="#F5F3EC" stroke="#171717" stroke-width="4"/><path d="M-34 -9Q0 -65 35 -9" fill="#171717"/><circle cx="-12" cy="3" r="3"/><circle cx="12" cy="3" r="3"/><path d="M-9 18H9M-65 121Q-60 50 0 50Q60 50 65 121" fill="#D9FF43" stroke="#171717" stroke-width="4"/><path d="M-50 78L-100 126M50 78L100 126" fill="none" stroke="#171717" stroke-width="12" stroke-linecap="round"/></g>'
def scene(title,body,bg='#E6E5DB'):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="600" viewBox="0 0 960 600"><title>{html.escape(title)}</title><rect width="960" height="600" fill="{bg}"/><g font-family="Pretendard,Apple SD Gothic Neo,Noto Sans KR,sans-serif" fill="#171717">{body}</g></svg>'
def graphics():
    art={}
    art['vibe-coding.svg']=scene('만들어 볼 할 일 화면을 그린 태픽 자체 그림',txt(48,78,'작게 만드는 내 할 일 화면')+rect(49,128,862,355,'#171717')+rect(75,155,810,302)+txt(104,214,'오늘 할 일',46)+rect(105,245,363,75,'#D9FF43')+txt(126,296,'작은 기능 하나',42)+rect(105,344,363,75)+txt(126,394,'직접 눌러 보기',42)+person(712,280)+txt(48,556,'챌린지 목표 · 직접 만들어 볼 화면',30),'#D9FF43')
    art['prompt-lab.svg']=scene('같은 메모를 두 요청문으로 정리해 보는 챌린지 결과물',txt(48,78,'같은 메모, 다른 요청문')+rect(49,132,405,350)+rect(504,132,405,350)+txt(78,197,'요청문 A',46)+txt(533,197,'요청문 B',46)+rect(78,229,347,75,'#D9FF43')+txt(98,281,'결정만 모으기',42)+rect(533,229,347,75,'#D9FF43')+txt(553,281,'할 일 나누기',42)+'<path d="M81 347H408M81 393H350M536 347H860M536 393H801" stroke="#92988A" stroke-width="8"/>'+txt(48,556,'챌린지 목표 · 두 요청문 비교하기',30),'#D9FF43')
    art['generic.svg']=scene('새 글의 그림은 준비 중입니다',txt(56,252,'이 글의 그림은',62)+txt(56,342,'아직 준비 중입니다.',62)+txt(56,514,'임시 표시 · 다른 글의 그림을 대신 쓰지 않습니다',30))
    return art

CAPTIONS={'vibe-coding.svg':'할 일을 적고 상태를 바꾸는 작은 화면을 만드는 챌린지 목표입니다.','prompt-lab.svg':'같은 메모를 서로 다른 요청문으로 정리해 비교하는 챌린지 목표입니다.'}

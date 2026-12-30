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
    art['generic.svg']=scene('새 글의 그림은 준비 중입니다',txt(56,252,'이 글의 그림은',62)+txt(56,342,'아직 준비 중입니다.',62)+txt(56,514,'임시 표시 · 다른 글의 그림을 대신 쓰지 않습니다',30))
    return art

# Alt text per drawing, e.g. {'name.svg':'...'}. A post drawing without one uses the post summary.
CAPTIONS={}

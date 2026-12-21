const data=window.TAPICK_DATA;
const root=window.TAPICK_ROOT;
const esc=text=>String(text).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const href=path=>new URL(path,root).href;
function card(post){const cat=data.categories.find(c=>c.key===post.primary_category);return `<article class="post-card" data-slug="${post.slug}" data-primary-category="${cat.key}"><a href="${href('posts/'+post.slug+'/')}"><div><p class="eyebrow">${esc(cat.name)}</p><h2>${esc(post.title)}</h2><p class="summary">${esc(post.summary)}</p><p class="meta">${esc(post.author)} · ${esc(post.published_at||post.created_at)}</p></div><img src="${href('assets/'+post.art)}" width="960" height="600" alt="${esc(post.title)}를 설명하는 태픽 자체 그림"></a></article>`;}
function render(){
  const list=document.querySelector('[data-list]');if(!list)return;
  if(!data.posts.some(p=>p.state==='published'))return; // no posts yet: keep the page's "첫 글을 준비하고 있어요." state
  const query=(new URLSearchParams(location.search).get('q')||'').trim();
  const category=document.body.dataset.category||'';
  const visible=data.posts.filter(p=>p.state==='published'&&(!category||p.primary_category===category));
  const matches=visible.filter(p=>p.search_text.normalize('NFKC').toLocaleLowerCase('ko').includes(query.normalize('NFKC').toLocaleLowerCase('ko')));
  list.innerHTML=matches.map(card).join('');
  const input=document.querySelector('[name=q]');if(input)input.value=query;
  const count=document.querySelector('[data-count]');if(count)count.textContent=matches.length+'개';
  const empty=document.querySelector('[data-empty]');empty.hidden=matches.length!==0;
  empty.querySelector('h2').textContent=visible.length===0?'아직 이 분류의 글이 없습니다.':'찾는 글이 없어요.';
  empty.querySelector('p').textContent=visible.length===0?'새 글을 준비하고 있어요. 다른 분류의 글을 먼저 읽어 보세요.':'검색어를 바꾸거나 전체 글로 돌아가 보세요.';
  document.querySelectorAll('[data-cat-link]').forEach(a=>{const u=new URL(a.dataset.catLink,root);if(query)u.searchParams.set('q',query);a.href=u.href;});
  const reset=document.querySelector('[data-reset]');if(reset)reset.href=href('posts/');
}
const search=document.querySelector('.search');
if(search)search.addEventListener('submit',event=>{event.preventDefault();const u=new URL(location.href);const q=new FormData(search).get('q').trim();if(q)u.searchParams.set('q',q);else u.searchParams.delete('q');history.pushState(null,'',u);render();});
addEventListener('popstate',render);render();
// In-app browsers may lack or refuse navigator.clipboard: copy through a "copy" event instead. The selection is only there because WebKit needs one.
function copyByEvent(node,text){
  const selection=getSelection(),hidden=node.hidden;let copied=false;
  const put=event=>{event.clipboardData.setData('text/plain',text);event.preventDefault();copied=true;};
  document.addEventListener('copy',put);
  try{node.hidden=false;selection.selectAllChildren(node);return document.execCommand('copy')&&copied;}
  catch{return false;}
  finally{document.removeEventListener('copy',put);node.hidden=hidden;selection.removeAllRanges();}
}
document.querySelectorAll('[data-copy]').forEach(button=>button.addEventListener('click',async()=>{
  const scope=button.closest('[data-copy-scope]'),status=scope.querySelector('[data-copy-status]'),node=scope.querySelector('[data-copy-text]'),text=node.textContent.trim();
  let copied=true;
  try{await navigator.clipboard.writeText(text);}catch{copied=copyByEvent(node,text);}
  if(copied)getSelection().removeAllRanges();
  else if(node.getClientRects().length)getSelection().selectAllChildren(node); // leave the visible text selected for a manual copy
  status.textContent=copied?'복사했어요.':'위 내용을 선택해 복사해 주세요.';
}));
const zoom=document.querySelector("[data-zoom]");if(zoom)zoom.addEventListener("click",()=>{const view=document.querySelector("[data-image-view]");view.classList.toggle("zoomed");zoom.textContent=view.classList.contains("zoomed")?"화면에 맞추기":"원본 크기로 확대";});

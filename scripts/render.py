"""Generate self-contained, GitHub-ready SVGs from a public calendar snapshot."""
import base64, datetime as dt, html, json, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
A=ROOT/'assets'
P=json.loads((ROOT/'profile.json').read_text())
D=json.loads((A/'snapshot.json').read_text())
days=[(dt.date.fromisoformat(k),v) for k,v in sorted(D['days'].items())]
assert len(days)>=350 and all(type(v)==int and v>=0 for _,v in days)
assert all((b-a).days==1 for (a,_),(b,_) in zip(days,days[1:]))
esc=lambda s:html.escape(str(s),quote=True)
def text(x,y,s,size=20,color='#e8f1ff',weight=400,anchor='start'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{esc(s)}</text>'
def rect(x,y,w,h,fill,rx=0,extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {extra}/>'
def svg(h,body,title):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{h}" viewBox="0 0 1000 {h}" role="img" aria-label="{esc(title)}">
    <title>{esc(title)}</title><defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#101e35"/><stop offset=".55" stop-color="#0a1224"/><stop offset="1" stop-color="#101b2e"/></linearGradient><linearGradient id="accent"><stop stop-color="#32e6d2"/><stop offset="1" stop-color="#7189ff"/></linearGradient></defs>
    <g font-family="system-ui,Segoe UI,Arial,sans-serif">{rect(1,1,998,h-2,'url(#bg)',18,'stroke="#263b55" stroke-width="1.5"')}{body}</g></svg>'''
def save(name,h,body,title):
    (A/(name+'.svg')).write_text(svg(h,body,title))
def poly(points,c):
    return '<polygon points="'+' '.join(f'{x:.1f},{y:.1f}' for x,y in points)+f'" fill="{c}"/>'
# Banner: animated orbital motif, no portrait.
b=text(46,51,'AVAILABLE FOR OPPORTUNITIES',14,'#66e8d9',700)+text(46,113,P['name'],55,weight=750)+text(48,150,P['role'],23,'#a9c7e9',500)+text(48,193,P['location']+'  /  B.Tech CSE 2026',16,'#9db3cd')
b+=rect(48,218,216,4,'url(#accent)',2)
b+='<g transform="translate(797 126)"><circle r="75" fill="#0b1830" stroke="#314660"/><circle r="92" fill="none" stroke="#24415b" stroke-dasharray="4 8"/><circle r="113" fill="none" stroke="#20344c"/><g><circle r="92" fill="none" stroke="#47e0ce" stroke-width="3" stroke-dasharray="36 542" stroke-linecap="round"/><circle cx="92" r="5" fill="#79ffed"/><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="12s" repeatCount="indefinite"/></g>'+text(0,15,'RR',45,'#77fce7',750,'middle')+'</g>'
save('banner',260,b,'Rameez Raja, MERN stack developer')
b=text(34,45,'Tech stack',29,weight=700)+text(34,70,'Technologies I use and continue to explore',15,'#9db3cd')
for i,(label,skills) in enumerate(P['skills'].items()):
    col=i%2; row=i//2; x=34+col*473; y=90+row*114
    b+=rect(x,y,459,102,'#0d1a2e',11,'stroke="#253c57"')+text(x+17,y+26,label,15,'#68e9d7',700)
    xx=x+17; yy=y+41
    for s in skills:
        w=max(52,len(s)*7.3+22)
        if xx+w>x+442: xx=x+17; yy+=27
        b+=rect(xx,yy,w,23,'#1c3049',7)+text(xx+w/2,yy+16,s,12,'#dbeaff',550,'middle')
        xx+=w+6
save('stack',328,b,'Frontend, backend, databases and learning')
counts=[v for _,v in days]
active=sum(v>0 for v in counts); longest=run=0
for v in counts:
    run=run+1 if v else 0; longest=max(longest,run)
current=0
# today's zero does not break yesterday's ongoing streak
for v in reversed(counts[:-1] if counts[-1]==0 else counts):
    if not v: break
    current+=1
b=text(34,46,'GitHub activity',29,weight=700)+text(34,72,f'Public calendar · {days[0][0]} to {days[-1][0]}',15,'#9db3cd')
metrics=[('Contributions',sum(counts)),('Active days',active),('Longest streak',f'{longest} d'),('Current streak',f'{current} d'),('Public repos',D['repos']),('Followers',D['followers'])]
for i,(label,v) in enumerate(metrics):
    x=34+i*157
    b+=rect(x,94,147,100,'#0d1a2e',11,'stroke="#253c57"')+text(x+14,133,v,30,'#7df2e1',750)+text(x+14,169,label,13,'#a9bdd6')
save('stats',218,b,'GitHub contribution totals, streaks, repositories and followers')
# Isometric city: one building per active day, chronological week columns.
start=days[0][0]-dt.timedelta(days=(days[0][0].weekday()+1)%7)
cells=[(((d-start).days//7),((d-start).days%7),d,v) for d,v in days]
b=text(34,47,'Contribution city',30,weight=730)+text(34,73,'Every active day becomes a building. Height reflects contribution count.',15,'#a1b7cf')
b+=poly([(32,244),(850,244),(945,312),(127,312)],'#101f35')
for w,r,d,v in sorted(cells,key=lambda a:(a[1],a[0])):
    x=40+w*16+r*13; y=237+r*10
    # height in pixels, linear scale with cap only past 40 daily commits
    h=0 if v==0 else 8+min(40,v)*4.6
    b+=f'<g><title>{d}: {v} contributions</title>'
    b+=poly([(x,y),(x+14,y),(x+22,y+6),(x+8,y+6)],'#20344d')
    if v:
        b+=poly([(x,y-h),(x+14,y-h),(x+14,y),(x,y)],'#147d92')
        b+=poly([(x+14,y-h),(x+22,y-h+6),(x+22,y+6),(x+14,y)],'#245ab2')
        b+=poly([(x,y-h),(x+14,y-h),(x+22,y-h+6),(x+8,y-h+6)],'#6af1dc')
        for k in range(1,int(h//9)):
            b+=rect(x+3,y-h+9*k,3,2,'#a1ffec',1)+rect(x+8,y-h+9*k,3,2,'#a1ffec',1)
    b+='</g>'
b+=text(34,344,'0 contributions',13,'#a1b7cf')+rect(153,333,16,12,'#20344d',3)+text(189,344,'More activity → taller buildings',13,'#a1b7cf')+text(963,344,f'{sum(counts)} contributions',15,'#76f1de',650,'end')
save('city',369,b,'Isometric city of the public contribution calendar')
# Fish: travel only to zero-contribution cells and erase only their markers.
b=text(34,43,'Contribution reef',29,weight=700)+text(34,68,'The fish eats empty days. Active days remain untouched.',15,'#a1b7cf')
targets=[]
for w,r,d,v in cells:
    x=40+w*17; y=98+r*17
    fill=('#193149' if v==0 else ['#167e86','#20b7a6','#68e9d7','#b6ffe7'][min(3,(v-1)//3)])
    b+=f'<g><title>{d}: {v} contributions</title>'+rect(x,y,13,13,fill,3)+'</g>'
    if not v: targets.append((x+6.5,y+6.5))
if targets:
    # snake-like order avoids unnecessary travel; markers vanish as each is reached.
    targets.sort(key=lambda a:(a[1],a[0] if int((a[1]-104.5)/17)%2==0 else -a[0]))
    n=len(targets); dur=max(20,n*.35)
    # exact time of each arrival, with a final pause
    times=[(i+1)/(n+5) for i in range(n)]
    for (x,y),t in zip(targets,times):
        b+=f'<circle cx="{x}" cy="{y}" r="3.2" fill="#f2bb79"><animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;{t:.7f};{min(t+.001,.999):.7f};.999;1" dur="{dur}s" repeatCount="indefinite"/></circle>'
    pts=[targets[0]]+targets+[targets[-1]]
    vals=';'.join(f'{x} {y}' for x,y in pts)
    keys=';'.join(['0']+[f'{t:.7f}' for t in times]+['1'])
    b+=f'<g><path d="M-9 0 Q0 -9 9 0 Q0 9 -9 0 L-16 -7 L-16 7 Z" fill="#ffc883" stroke="#fff1c2" stroke-width="1"/><circle cx="4" cy="-2" r="1.6" fill="#0b1728"/><animateTransform attributeName="transform" type="translate" values="{vals}" keyTimes="{keys}" dur="{dur}s" repeatCount="indefinite"/></g>'
b+=rect(34,234,12,12,'#1db3a6',3)+text(54,245,'Active',13,'#a1b7cf')+rect(128,234,12,12,'#193149',3)+text(148,245,'Empty',13,'#a1b7cf')+text(966,245,f'{len(targets)} empty days',14,'#f5c38e',600,'end')
save('fish',267,b,'Fish clears zero-day markers only')
# Standalone offline preview with the same generated assets and README content.
def image(name,alt):
    s=base64.b64encode((A/(name+'.svg')).read_bytes()).decode()
    return f'<img src="data:image/svg+xml;base64,{s}" alt="{esc(alt)}">'
links=''.join(f'<a class="pill" href="{esc(u)}">{esc(n)} ↗</a>' for n,u in P['links'].items())
projects=''.join(f'<a class="project" href="https://github.com/{P["username"]}/{esc(n)}"><strong>{esc(n.replace("-"," "))} ↗</strong><p>{esc(desc)}</p></a>' for n,desc in P['projects'])
preview=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Rameez Raja | GitHub profile preview</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#090f1b;color:#e9f0fa;font:16px/1.55 system-ui,sans-serif}}main{{max-width:1048px;margin:auto;padding:24px}}header{{display:flex;justify-content:space-between;gap:12px;align-items:center;margin-bottom:18px;font-size:13px;color:#a0b6cf}}header a{{color:#8bead9}}img{{display:block;width:100%;height:auto;margin:12px 0}}h2{{font-size:24px;margin:30px 0 12px}}p{{color:#b6c9df}}a{{color:#83eedf;text-decoration:none}}a:hover{{text-decoration:underline}}.links{{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0}}.pill{{border:1px solid #31435b;padding:7px 15px;border-radius:9px;background:#132138}}.projects{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}}.project{{padding:18px;background:#101d31;border:1px solid #263b55;border-radius:12px;word-break:break-word}}.project p{{font-size:14px;margin:8px 0 0}}footer{{border-top:1px solid #293a51;margin:30px 0 0;padding-top:16px;font-size:13px;color:#899eb8}}@media(max-width:650px){{main{{padding:12px}}.projects{{grid-template-columns:1fr}}header{{flex-direction:column;align-items:start}}}}</style></head><body><main><header><span>LOCAL PREVIEW · NOT PUBLISHED</span><a href="https://github.com/{P['username']}">@{P['username']}</a></header>{image('banner',P['name']+' — '+P['role'])}<nav class="links">{links}</nav><h2>About me</h2><p>{esc(P['about'])}</p><p>{esc(P['education'])}</p>{image('stack','Technology stack')}<h2>Featured projects</h2><div class="projects">{projects}</div><h2>GitHub activity</h2>{image('stats','Public GitHub statistics')}{image('city','3D isometric contribution city')}{image('fish','Animated contribution fish')}<h2>Highlight</h2><p>{esc(P['highlight'])}</p><footer>{esc(D['source'])}. Existing GitHub avatar and repositories are unchanged. Inspired by <a href="https://github.com/Yadavbalbir/sudoengineer-resources/tree/main/github-profile">GitHub Profile, Alive</a>.</footer></main></body></html>'''
(ROOT/'Rameez-Profile-Preview.html').write_text(preview)
print(f'Rendered {len(days)} days, {sum(counts)} contributions, {active} active days, {len(targets)} empty days.')

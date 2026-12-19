#!/usr/bin/env python3
"""Fetch public GitHub data and atomically refresh local profile graphics. No external Python dependencies."""
from pathlib import Path
import os,json,urllib.request,urllib.parse,re,datetime,html,collections
ROOT=Path(__file__).resolve().parents[1]
A=ROOT/'assets'
USER='maniiverma'
PRIORITY=['X-ARP-Detector','EnergonX-SOC','Secure-Wipe-','erp-examination-module','Micronest','Anaconda1']
COLORS={'TypeScript':'#3178c6','JavaScript':'#f7df1e','Python':'#56a9dd','CSS':'#ad78ef','HTML':'#e34c26','Shell':'#89e051','C++':'#f34b7d'}
DESCRIPTIONS={
 'X-ARP-Detector':('Layer-2 ARP threat detection and response','Flask, React, Scapy, SQLite','Active development (README)'),
 'EnergonX-SOC':('SOC and threat intelligence platform','React, TypeScript, Tailwind, Node.js, Express, Python','Not specified'),
 'Secure-Wipe-':('Secure-wipe prototype; simulated erasure by default','Python, JavaScript, CSS, HTML','Prototype (README)'),
 'erp-examination-module':('Modular course project with shared application stack','Next.js, TypeScript, Tailwind, Hono, Turso, Drizzle','Not specified'),
 'Micronest':('No project description published','CSS, HTML, JavaScript','Not specified'),
 'Anaconda1':('No project description published','HTML','Not specified')}
def request(path,body=None):
 headers={'User-Agent':'xyphron-profile','Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'}
 token=os.getenv('GITHUB_TOKEN')
 if token:headers['Authorization']='Bearer '+token
 r=urllib.request.Request('https://api.github.com'+path,headers=headers,data=json.dumps(body).encode() if body else None)
 with urllib.request.urlopen(r,timeout=30) as f:return json.load(f)
def public_calendar():
 url=f'https://github.com/users/{USER}/contributions'
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=25) as f: return parse_calendar(f.read().decode())
def parse_calendar(raw):
 days={}
 for m in re.finditer(r'<td\b[^>]*data-date="(\d{4}-\d{2}-\d{2})"[^>]*>',raw):
  tag=m.group();id_=re.search(r'\bid="([^"]+)"',tag); level=re.search(r'data-level="(\d)"',tag)
  if not id_ or not level:continue
  tip=re.search(r'<tool-tip\b[^>]*\bfor="'+re.escape(id_[1])+r'"[^>]*>(.*?)</tool-tip>',raw,re.S)
  if not tip:continue
  t=html.unescape(tip[1]);count=re.search(r'([\d,]+) contributions?',t)
  n=int(count[1].replace(',','')) if count else (0 if 'No contributions' in t else None)
  if n is not None:days[m[1]]={'count':n,'level':int(level[1])}
 if not days:raise ValueError('Public contribution calendar format changed')
 return days
def fetch():
 profile=request('/users/'+USER);repos=[]
 for page in range(1,100):
  b=request(f'/users/{USER}/repos?per_page=100&page={page}&type=owner');repos+=b
  if len(b)<100:break
 langs=collections.Counter()
 for r in repos:
  if not r['fork']: langs.update(request('/repos/'+USER+'/'+r['name']+'/languages'))
 try: days=public_calendar()
 except Exception as e: print('Calendar unavailable:',e);days=None
 counts=None
 if os.getenv('GITHUB_TOKEN'):
  try:
   q='query($login:String!){user(login:$login){contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions contributionCalendar{weeks{contributionDays{date contributionCount contributionLevel}}}}}}'
   c=request('/graphql',{'query':q,'variables':{'login':USER}})['data']['user']['contributionsCollection']
   counts={k:c[k] for k in ('totalCommitContributions','totalPullRequestContributions','totalIssueContributions')}
   if not days:
    levels={'NONE':0,'FIRST_QUARTILE':1,'SECOND_QUARTILE':2,'THIRD_QUARTILE':3,'FOURTH_QUARTILE':4}
    days={d['date']:{'count':d['contributionCount'],'level':levels[d['contributionLevel']]} for w in c['contributionCalendar']['weeks'] for d in w['contributionDays']}
  except Exception as e:print('Contribution breakdown unavailable:',e)
 return snapshot(profile,repos,langs,days,counts)
def snapshot(profile,repos,langs,days,counts=None):
 projects=[]
 for name in PRIORITY:
  r=next((r for r in repos if r['name']==name),None)
  if r:
   desc,stack,status=DESCRIPTIONS[name]
   projects.append({'name':name,'url':r['html_url'],'description':desc,'stack':stack,'status':'Archived' if r['archived'] else status})
 return {'user':USER,'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),'public_repos':profile['public_repos'],'followers':profile['followers'],'following':profile['following'],'stars':sum(r['stargazers_count'] for r in repos),'languages':dict(langs),'projects':projects,'calendar':days,'contribution_breakdown':counts,'source':'Official GitHub REST API; public GitHub contribution calendar; repository README descriptions'}
def t(x,y,s,sz=16,c='#e6edf3',a='start'):
 return f'<text x="{x}" y="{y}" font-size="{sz}" fill="{c}" text-anchor="{a}">{html.escape(str(s))}</text>'
def rect(x,y,w,h,fill,stroke='none',r=8):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}"/>'
def wrap(w,h,title,sub,body):
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{html.escape(title)}</title><style>text{{font-family:monospace}} .fade{{animation:fade .7s both}}@keyframes fade{{from{{opacity:0;transform:translateY(4px)}}to{{opacity:1;transform:translateY(0)}}}} .bar{{transform-box:fill-box;transform-origin:left;animation:grow 1.5s ease-out both}}@keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}} @media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{rect(1,1,w-2,h-2,"#101820","#275248",16)}{t(25,35,title,22,"#00ff41")}{t(25,59,sub,12,"#a8bfca")}{body}</svg>'
def put(name,content):
 tmp=A/(name+'.tmp');tmp.write_text(content,encoding='utf-8');tmp.replace(A/name)
def render(d):
 stamp='Public GitHub snapshot · '+d['retrieved_utc'][:10];v=''
 for i,(key,label) in enumerate([('public_repos','Public repositories'),('stars','Stars across owned public repos'),('followers','Followers'),('following','Following')]):
  y=92+i*48;v+=f'<g class="fade" style="animation-delay:{i*.12}s">'+rect(25,y-20,500,39,'#0a1017')+t(39,y+5,label,16)+t(507,y+5,d[key],23,'#00e5ff','end')+'</g>'
 v+='<circle cx="652" cy="163" r="66" fill="none" stroke="#23413e" stroke-width="9"/><circle cx="652" cy="163" r="66" fill="none" stroke="#00ff41" stroke-width="5" stroke-dasharray="18 9" class="fade"/>'+t(652,157,d['public_repos'],38,'#00ff41','middle')+t(652,181,'PUBLIC REPOS',12,'#a8bfca','middle')+t(652,252,'Not a GitHub rank',12,'#a8bfca','middle')
 c=d.get('contribution_breakdown');v+=t(25,296,('Past year: '+str(c['totalCommitContributions'])+' commits · '+str(c['totalPullRequestContributions'])+' PRs · '+str(c['totalIssueContributions'])+' issues') if c else 'Commit / PR / issue breakdown not independently verified.',12,'#a8bfca')
 put('stats.svg',wrap(780,318,'GITHUB TELEMETRY',stamp,v))
 langs=sorted(d['languages'].items(),key=lambda x:-x[1]);total=sum(d['languages'].values());v=''
 for i,(name,n) in enumerate(langs):
  y=89+i*36;pct=100*n/total;col=COLORS.get(name,'#00e5ff')
  v+=t(25,y,name,14)+t(753,y,f'{pct:.1f}%',14,'#e6edf3','end')+rect(190,y-12,470,12,'#26323a','none',6)+f'<g class="bar" style="animation-delay:{i*.08}s">'+rect(190,y-12,470*pct/100,12,col,'none',6)+'</g>'
 put('langs.svg',wrap(780,max(150,105+36*len(langs)),'LANGUAGE DISTRIBUTION','Code bytes · owned public non-fork repos · '+d['retrieved_utc'][:10],v or t(25,100,'No language bytes reported')))
 milestones=[('PUBLIC BUILDER',str(d['public_repos'])+' public repos'),('COMMUNITY',str(d['followers'])+' follower'+('s' if d['followers']!=1 else '')),('CODE POLYGLOT',str(len(langs))+' languages'),('OPEN SOURCE',str(d['stars'])+' received star'+('s' if d['stars']!=1 else ''))]
 v=''
 for i,(label,value) in enumerate(milestones):
  x=25+i*185;v+=f'<g class="fade" style="animation-delay:{i*.15}s">'+rect(x,82,174,100,'#0a1017','#275248')+t(x+87,113,'◆',22,'#00e5ff','middle')+t(x+87,139,label,12,'#00ff41','middle')+t(x+87,161,value,13,'#e6edf3','middle')+'</g>'
 put('trophies.svg',wrap(780,202,'CUSTOM MILESTONES','Repository-derived indicators · not official GitHub achievements',v))
 v=''
 days=d.get('calendar')
 if days:
  first=datetime.date.fromisoformat(min(days));start=first-datetime.timedelta(days=(first.weekday()+1)%7)
  palette=['#26323a','#0b5134','#147946','#22b65a','#00ff41']
  for day,val in sorted(days.items()):
   delta=(datetime.date.fromisoformat(day)-start).days;x=26+(delta//7)*13.65;y=88+(delta%7)*15
   v+=f'<g><title>{day}: {val["count"]} contributions</title>'+rect(x,y,11,11,palette[min(4,val['level'])],'none',2)+'</g>'
  v+=t(25,214,str(sum(a['count'] for a in days.values()))+' contributions shown · '+min(days)+' to '+max(days),13,'#a8bfca')
 else:v=t(25,114,'Public contribution calendar unavailable; refresh to retry.',15)
 put('activity.svg',wrap(780,240,'CONTRIBUTION ACTIVITY','GitHub public calendar · weekly columns / 7 days',v))
 v=''
 for i,p in enumerate(d['projects']):
  y=83+i*67;v+=rect(25,y,730,59,'#0a1017','#24483e')+t(40,y+21,p['name'],17,'#00e5ff')+t(40,y+43,p['description'],13,'#e6edf3')
 put('projects.svg',wrap(780,105+67*len(d['projects']),'FEATURED PROJECTS','Verified public repositories · links in README',v))
 put('profile-data.json',json.dumps(d,indent=2,ensure_ascii=False)+'\n')
 # Update marked table only; escaping prevents Markdown breakage
 f=ROOT/'README.md'
 if f.exists():
  def esc(x):return x.replace('|','\\|').replace('\n',' ')
  table='| Repository | Description | Stack | Status |\n|---|---|---|---|\n'+'\n'.join(f"| [{p['name']}]({p['url']}) | {esc(p['description'])} | {esc(p['stack'])} | {esc(p['status'])} |" for p in d['projects'])
  text=f.read_text();f.write_text(re.sub(r'(?s)(<!-- PROJECTS:START -->).*?(<!-- PROJECTS:END -->)',lambda m:m[1]+'\n'+table+'\n'+m[2],text))
if __name__=='__main__':render(fetch())

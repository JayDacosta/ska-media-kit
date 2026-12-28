"""Public reporting only. Feed and credentials are never serialized or logged."""
import json,os,urllib.request,urllib.parse
from pathlib import Path
from datetime import date,datetime,timedelta,timezone
from zoneinfo import ZoneInfo
import math
today=date.today() if os.name=="nt" else datetime.now(ZoneInfo("America/New_York")).date()
platforms=('Twitch','YouTube','Kick','TikTok')
def check(ok):
    if not ok:raise ValueError('Invalid or incomplete report')
def number(x):
    check(type(x) in (int,float) and math.isfinite(x) and 0<=x<10**10)
    return x
def count(x):
    check(type(x) is int)
    return number(x)
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args):return None
def request(url,params=None,token=None,form=None):
    check(url.startswith('https://'))
    if params:url+='?'+urllib.parse.urlencode(params)
    req=urllib.request.Request(url,headers={'User-Agent':'SkaMediaKit/1.0'})
    if token:req.add_header('Authorization','Bearer '+token)
    if form:req.data=urllib.parse.urlencode(form).encode()
    with urllib.request.build_opener(NoRedirect).open(req,timeout=20) as res:
        return json.loads(res.read(5000000))
def combined(feed):
    # Four complete timelines, including explicit offline intervals. All times in UTC seconds.
    check(feed['creator']=='skavstheworld')
    end=date.fromisoformat(feed['end'])
    start=date.fromisoformat(feed['start'])
    check((end-start).days==29 and 0<(today-end).days<=10)
    lo=int(datetime.fromisoformat(str(start)).replace(tzinfo=timezone.utc).timestamp())
    hi=lo+30*86400
    cursor=lo
    totals=dict.fromkeys(platforms,0)
    duration=0
    for row in feed['intervals']:
        a,b=count(row['from']),count(row['to'])
        check(a==cursor and a<b<=hi)
        cursor=b
        vals=[row[p] for p in platforms]
        for v in vals:
            if v!='offline':number(v)
        if 'offline' in vals:continue
        duration+=b-a
        for p in platforms:totals[p]+=row[p]*(b-a)
    check(cursor==hi and duration>0)
    return dict(start=str(start),end=str(end),seconds=duration,average=round(sum(totals.values())/duration,1),byPlatform={p:round(v/duration,1) for p,v in totals.items()})
def external():
    url=os.environ['REPORT_URL']
    return request(url,token=os.getenv('REPORT_TOKEN'))
def tracker():
    data=request('https://twitchtracker.com/api/channels/summary/skavstheworld')
    avg=number(data['avg_viewers'])
    peak=count(data['max_viewers'])
    hours=number(data['hours_watched'])
    mins=count(data['minutes_streamed'])
    check(0<avg<=peak and 0<mins<=43200 and abs(hours*60/mins-avg)<max(3,avg*.1))
    return dict(average=avg,peak=peak,hours=hours,minutes=mins,asof=str(today))
def youtube():
    channel='UCEpdvqvIq9Kuk0EJkkT01Tg'
    token=request('https://oauth2.googleapis.com/token',form=dict(client_id=os.environ['YT_CLIENT_ID'],client_secret=os.environ['YT_CLIENT_SECRET'],refresh_token=os.environ['YT_REFRESH_TOKEN'],grant_type='refresh_token'))['access_token']
    item=request('https://www.googleapis.com/youtube/v3/channels',dict(mine='true',part='statistics'),token)['items'][0]
    check(item['id']==channel)
    end=today-timedelta(days=4)
    start=end-timedelta(days=29)
    def report(dim,met):
        q=dict(ids='channel==MINE',startDate=str(start),endDate=str(end),dimensions=dim,metrics=met)
        return request('https://youtubeanalytics.googleapis.com/v2/reports',q,token)['rows']
    daily=report('day','views,estimatedMinutesWatched,subscribersGained,subscribersLost')
    check([r[0] for r in daily]==[str(start+timedelta(days=i)) for i in range(30)])
    v,m,p,n=[sum(map(count,col)) for col in list(zip(*daily))[1:]]
    check(v>0)
    fmt={k:count(x) for k,x in report('creatorContentType','views')}
    check(abs(sum(fmt.values())-v)<max(2,v*.01))
    geo={k:count(x) for k,x in report('country','views')}
    ages=report('ageGroup,gender','viewerPercentage')
    check(98<sum(number(r[2]) for r in ages)<102)
    def group(i,key):return round(sum(r[2] for r in ages if r[i]==key),1)
    data=dict(start=str(start),end=str(end),views=v,hours=round(m/60),net=p-n,streams=fmt['liveStream'],shorts=fmt['shorts'],countries={k:round(geo[k]*100/v,1) for k in ('US','GB','CA','DE','IN')},ages=[group(0,'age'+k) for k in ('13-17','18-24','25-34','35-44','45-54','55-64','65-')],gender=[group(1,k) for k in ('female','male','genderUserSpecified')])
    return data,int(item['statistics']['subscriberCount'])
def run():
    path=Path('summary.json')
    s=json.loads(path.read_text())
    def update(name,fn):
        try:
            result=fn()
            print(name,'verified')
            return result
        except Exception:
            print('::warning::'+name+' failed validation or was unavailable. Keeping dated figures.')
    def profile(name,value,d=today):
        check(name in s['profiles'] and count(value)>0)
        if date.fromisoformat(s['profiles'][name][1])<=d<=today:
            s['profiles'][name]=[f'{value:,}',str(d)]
    if today>=date.fromisoformat(s['twitch']['end']):
        a=update('TwitchTracker',tracker)
        if a:s['tracker']=a
        update('Twitch followers',lambda:profile('Twitch',request('https://decapi.me/twitch/followcount/skavstheworld')))
    if os.getenv('YT_REFRESH_TOKEN'):
        entry=update('YouTube Analytics',youtube)
        if entry:s['youtube']=entry[0];profile('YouTube',entry[1])
    else:print('YouTube OAuth not configured. Preserving dated Analytics report.')
    if os.getenv('REPORT_URL'):
        feed=update('Private report',external)
        if feed and feed.get('creator')=='skavstheworld':
            if 'intervals' in feed:
                result=update('Four-way CCV',lambda:combined(feed))
                if result and (not s['combined'] or result['end']>=s['combined']['end']):s['combined']=result
            for name in s['profiles']:
                if name in feed.get('followers',{}):
                    update(name,lambda:profile(name,feed['followers'][name],date.fromisoformat(feed['asof'])))
    else:print('No timeline feed. Combined CCV requires complete four-platform coverage.')
    path.write_text(json.dumps(s,indent=2)+'\n')
if __name__=='__main__':run()


"""Render only the public summary. No credentials or raw reports in the output."""
from pathlib import Path
from datetime import date
import json

urls={'Twitch':'www.twitch.tv/skavstheworld','YouTube':'www.youtube.com/@SKAvsTheWorld','Kick':'kick.com/skavstheworld','TikTok':'www.tiktok.com/@skavstheworld','Instagram':'www.instagram.com/skavstheworld','X':'x.com/skavstheworld','Discord':'discord.gg/skavstheworld'}
def day(s):
    return date.fromisoformat(s).strftime('%b %d, %Y').replace(' 0',' ')
def period(r):
    return day(r['start'])+' – '+day(r['end'])
def fmt(v):
    return f'{v:,}' if type(v) is int else v
def panel(name,caption,stats):
    cells=''.join(f'<div><strong>{fmt(v)}</strong>{k}</div>' for k,v in stats)
    return f'<div id="panel-{name}" class="panel" hidden><div class="numbers">{cells}</div><small>{caption}</small> · <a href="https://{urls[name]}">Open {name} ↗</a></div>'
def bar(label,p):
    return f'<div class="row">{label}<b>{p:.1f}%</b></div><div class="track"><div style="width:{p}%"></div></div>'
def render(s):
    profiles=s['profiles']
    tw,y,t=s['twitch'],s['youtube'],s['tiktok']
    all_live=s['combined']
    tt=s['ttlive']
    if all_live:
        lead=f"""<strong class="count">{all_live['average']:,}</strong><h3>Combined average concurrent viewers</h3>"""
        source=period(all_live)+' · Twitch, YouTube, Kick and TikTok LIVE'
    else:
        lead=f"""<div class="duo"><div><strong class="count">{tw['average']}</strong>Twitch</div>
<div><strong class="count">{tt['average']}</strong>TikTok LIVE</div></div><h3>Average concurrent viewers</h3>"""
        source=period(tw)+' · Platform averages during each channel’s live hours'
    tabs=''.join(f'<button type="button" aria-expanded="false" aria-controls="panel-{k}">{k}<span aria-hidden="true">＋</span></button>' for k in ('Twitch','YouTube','Kick','TikTok'))
    if 'tracker' in s:
        a=s['tracker']
        detail=panel('Twitch','TwitchTracker · 30 days as reported '+day(a['asof']),[('Average viewers',a['average']),('Peak viewers',a['peak']),('Hours watched',a['hours']),('Hours live',round(a['minutes']/60))])
        detail=detail.replace('</small>',f'</small><br><small>Twitch Analytics · {period(tw)} · {tw["average"]} average viewers · {tw["unique"]:,} unique viewers · {tw["chatters"]:,} unique chatters</small>')
    else:
        detail=panel('Twitch',period(tw),[('Average viewers',tw['average']),('Unique viewers',tw['unique']),('Hours watched',round(tw['minutes']/60)),('Unique chatters',tw['chatters'])])
    detail+=panel('YouTube',period(y),[('Channel views',y['views']),('Livestream views',y['streams']),('Hours watched',y['hours']),('Net subscribers',f"{y['net']:+,}")])
    detail+=panel('Kick',day(profiles['Kick'][1]),[('Followers',profiles['Kick'][0])])
    detail+=panel('TikTok','TikTok LIVE Center · '+period(tt)+' · Average estimated from daily CCV weighted by live duration',[('Average viewers',tt['average']),('Peak viewers',tt['peak']),('LIVE views',tt['views']),('LIVE likes',tt['likes'])])
    if all_live:
        source+='<br>Simultaneous broadcasts only. Viewers using two platforms may count twice.'
        for k,v in all_live['byPlatform'].items():
            detail=detail.replace(f'id="panel-{k}" class="panel" hidden>',f'id="panel-{k}" class="panel" hidden><b>{v:g} average viewers during shared airtime · {period(all_live)}</b>')
    prof=''.join(f'<a href="https://{urls[n]}"><strong>{profiles[n][0]}</strong>{n} {"subscribers" if n=="YouTube" else "followers"}</a>' for n in ('Twitch','TikTok','YouTube','Instagram','Kick','X'))
    dates=sorted(set(a[1] for a in profiles.values()))
    asof=day(dates[0]) if len(dates)==1 else ' · '.join(day(d)+ ' — '+', '.join(k for k,v in profiles.items() if v[1]==d) for d in dates)
    countries={'US':'United States','CA':'Canada','GB':'United Kingdom','DE':'Germany','IN':'India','AU':'Australia','Other':'Other'}
    def demo(y,title,geo_label):
        geo=''.join(bar(countries[k],p) for k,p in sorted(y['countries'].items(),key=lambda r:-r[1]))
        gender=''.join(bar(k,p) for k,p in zip(['Women','Men','User-specified'],y['gender']))
        ages=''.join(f'<div><b>{p:g}%</b><div class="stick"><i style="height:{p*100/max(50,max(y["ages"]))}%"></i></div>{label}</div>' for label,p in zip(['13–17','18–24','25–34','35–44','45–54']+(['55+'] if len(y['ages'])==6 else ['55–64','65+']),y['ages']))
        return f"""<small>{title} · {period(y)}</small>
<div class="cards"><div><h3>{geo_label}</h3>{geo}</div>
<div><h3>Gender</h3>{gender}</div>
<div class="age"><h3>Age distribution</h3><strong>{sum(y['ages'][1:3]):.1f}%</strong> of viewers with reported ages are 18–34
<div class="agebars">{ages}</div></div></div>"""
    body=f"""
<section><div class="tag">Live audience</div><h2>Multiplatform viewership</h2>
<div class="focus">{lead}
<small>{source}</small>
<div class="platforms">{tabs}</div>{detail}</div></section>
<section><div class="tag">Creator reach</div><h2>Social following</h2>
<div class="following">{prof}</div><small>Profile counts · {asof}</small></section>
<section><div class="tag">Audience insights</div><h2>Viewer demographics</h2>
<div class="toggle"><button aria-pressed="true" aria-controls="yt-demo">YouTube</button><button aria-pressed="false" aria-controls="tt-demo">TikTok LIVE</button></div>
<div id="yt-demo">{demo(y,'YouTube Analytics','Views by country')}</div>
<div id="tt-demo" hidden>{demo(tt,'TikTok LIVE Center','Viewers by country')}</div>
</section>"""
    links=''.join(f'<a href="https://{url}">{n} ↗</a>' for n,url in urls.items())
    html=Path('page.html').read_text(encoding='utf8')
    for key,value in dict(body=body,links=links,css=Path('style.css').read_text(encoding='utf8'),js='<script>'+Path('kit.js').read_text(encoding='utf8')+'</script>').items():
        html=html.replace('{{'+key+'}}',value)
    assert '{{' not in html
    return html
if __name__=='__main__':
    Path('index.html').write_text(render(json.loads(Path('summary.json').read_text())),encoding='utf8')

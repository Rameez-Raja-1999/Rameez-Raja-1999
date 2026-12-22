"""Fetch only public GitHub data. Refuse incomplete or ambiguous calendars."""
import datetime as dt, json, re, urllib.request
from html.parser import HTMLParser
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
USERNAME=json.loads((ROOT/'profile.json').read_text())['username']
assert re.fullmatch(r'[A-Za-z0-9-]+',USERNAME)
class Calendar(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.dates={}; self.tips={}; self.tip=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='td' and 'ContributionCalendar-day' in a.get('class','').split() and a.get('data-date'):
            self.dates[a['data-date']]=(a.get('aria-labelledby'),a.get('id'))
        if tag=='tool-tip' and (a.get('for') or a.get('id')):
            self.tip=a.get('for') or a.get('id'); self.tips[self.tip]=''
    def handle_endtag(self,tag):
        if tag=='tool-tip': self.tip=None
    def handle_data(self,data):
        if self.tip: self.tips[self.tip]+=data
    def counts(self):
        result={}
        for date,(tip,cell_id) in sorted(self.dates.items()):
            label=' '.join((self.tips.get(cell_id) or self.tips.get(tip) or '').split())
            m=re.match(r'^([\d,]+) contributions?\b',label)
            if label.startswith('No contributions'): count=0
            elif m: count=int(m.group(1).replace(',',''))
            else: raise ValueError(f'Unknown tooltip for {date}: {label!r}')
            result[date]=count
        dates=[dt.date.fromisoformat(d) for d in result]
        if not 350<=len(dates)<=373 or any((b-a).days!=1 for a,b in zip(dates,dates[1:])):
            raise ValueError('Incomplete public calendar, preserving previous assets')
        return result
def get(url,accept):
    request=urllib.request.Request(url,headers={'User-Agent':'Rameez-Profile-Alive/1.0','Accept':accept,'Accept-Language':'en-US,en;q=0.9'})
    with urllib.request.urlopen(request,timeout=45) as response:
        return response.read().decode()
def main():
    # The profile page may lazy-load its contribution calendar. Fetch the
    # public calendar fragment directly, then try the overview as a fallback.
    errors=[]
    for url in (f'https://github.com/users/{USERNAME}/contributions',
                f'https://github.com/{USERNAME}'):
        parser=Calendar()
        try:
            parser.feed(get(url,'text/html'))
            counts=parser.counts()
            break
        except (ValueError, OSError) as exc:
            errors.append(f'{url}: {len(parser.dates)} calendar cells; {exc}')
    else:
        raise ValueError('Could not retrieve a complete public calendar: '+ '; '.join(errors))
    user=json.loads(get(f'https://api.github.com/users/{USERNAME}','application/vnd.github+json'))
    if user.get('login','').lower()!=USERNAME.lower(): raise ValueError('Unexpected user')
    snapshot={'source':'Public GitHub contribution calendar, refreshed '+dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d UTC'),'repos':user['public_repos'],'followers':user['followers'],'following':user['following'],'days':counts}
    dest=ROOT/'assets/snapshot.json'; tmp=dest.with_suffix('.tmp')
    tmp.write_text(json.dumps(snapshot,indent=2)+'\n'); tmp.replace(dest)
    print('Fetched',len(counts),'days;',sum(counts.values()),'contributions.')
if __name__=='__main__': main()

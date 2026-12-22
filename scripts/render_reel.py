"""Render the approved original Profile Alive city/fish design using public data.

Original visual renderers: Yadavbalbir/sudoengineer-resources (GitHub Profile, Alive).
Public calendar and account counts are collected by refresh.py; no private data or
invented language-size, PR, star or commit totals are used.
"""
import datetime as dt
import json
from pathlib import Path
import city
import fish

ROOT = Path(__file__).resolve().parents[1]

def render():
    data = json.loads((ROOT/'assets/snapshot.json').read_text())
    profile = json.loads((ROOT/'reel-profile.json').read_text())
    dates = sorted(data['days'].items())
    assert 350 <= len(dates) <= 373
    days = [dt.date.fromisoformat(date) for date, _ in dates]
    assert all((b-a).days == 1 for a,b in zip(days, days[1:]))
    assert all(type(count) is int and count >= 0 for _,count in dates)
    weeks = []
    best = run = 0
    for (date,count), day in zip(dates,days):
        weekday = (day.weekday()+1)%7
        if not weeks or weekday == 0:
            weeks.append({'contributionDays':[]})
        weeks[-1]['contributionDays'].append({'date':date,'weekday':weekday,'contributionCount':count})
        run = run + 1 if count else 0
        best = max(best,run)
    total = sum(v for _,v in dates)
    active = sum(v>0 for _,v in dates)
    peak = max((d for w in weeks for d in w['contributionDays']),key=lambda d:d['contributionCount'])
    city.ACCENT = fish.ACCENT = profile['accent']
    fish.CELLS = fish.palette(profile['accent'])
    stats = {
        'name':profile['name'],'weeks':weeks,'total':total,
        'commits':active,'prs':peak['contributionCount'],
        'stars':data['followers'],'forks':data['following'],
        'repos':data['repos'],'streak':best,'active':active,'peak':peak,
        'langs':[('Active days',(active,'#d7ff3c')),('Empty days',(len(dates)-active,'#465682'))]
    }
    # Use the original renderer's geometry, palette and motion; relabel the
    # tiles and donut for the exact public figures used in the approved preview.
    replacements = {
        '>commits<':'>active days<','>pull requests<':'>best day<',
        '>stars earned<':'>followers<','>forks<':'>following<',
        '>all repos<':'>public profile<','>Top languages<':'>Activity mix<',
        '>by code size<':'>public calendar<','>languages<':'>day types<'
    }
    city_svg = city.render(stats)
    for old,new in replacements.items():
        city_svg = city_svg.replace(old,new)
    out = ROOT/'profile'; out.mkdir(exist_ok=True)
    (out/'city-3d.svg').write_text(city_svg)
    (out/'fish.svg').write_text(fish.render(weeks,total))
    print(f'Rendered {total} contributions, {active} active days, {len(dates)-active} empty days.')

if __name__=='__main__':
    render()

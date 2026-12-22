import datetime as dt, json, xml.etree.ElementTree as ET
from pathlib import Path
from refresh import Calendar
ROOT=Path(__file__).resolve().parents[1]
a=ROOT/'assets'
d=json.loads((a/'snapshot.json').read_text())['days']
ns={'s':'http://www.w3.org/2000/svg'}
for p in a.glob('*.svg'):
    root=ET.parse(p).getroot()
    assert root.attrib['viewBox'].startswith('0 0 1000 ')
    assert not root.findall('.//s:script',ns)
fish=ET.parse(a/'fish.svg').getroot()
assert len(fish.findall('.//s:animate[@attributeName="opacity"]',ns))==sum(v==0 for v in d.values())
assert len(fish.findall('.//s:animateTransform',ns))==int(any(v==0 for v in d.values()))
assert len(ET.parse(a/'city.svg').getroot().findall('.//s:polygon',ns))==1+len(d)+3*sum(v>0 for v in d.values())
# Test public HTML parser against an offline fixture including a positive day.
parser=Calendar()
for i in range(365):
    day=dt.date(2025,1,1)+dt.timedelta(days=i)
    parser.feed(f'<td class="ContributionCalendar-day" data-date="{day}" aria-labelledby="tip{i}"></td><tool-tip id="tip{i}">{"2 contributions" if i==4 else "No contributions"} on January.</tool-tip>')
assert sum(parser.counts().values())==2
for name in ('banner','stack','stats','city','fish'):
    assert f'assets/{name}.svg' in (ROOT/'README.md').read_text()
assert (ROOT/'Rameez-Profile-Preview.html').read_text().count('data:image/svg+xml;base64,')==5
print('PASS: SVG XML, empty-day-only marker count, city geometry, parser fixture, README references, standalone preview.')

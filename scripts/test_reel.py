"""Check generated SVGs, README assets and empty-day-only animation."""
import json,re,xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ns={'s':'http://www.w3.org/2000/svg'}
snapshot=json.loads((ROOT/'assets/snapshot.json').read_text())
days=snapshot['days']
md=(ROOT/'README.md').read_text()
refs=re.findall(r'src="((?:assets|profile)/[^"]+\.svg)"',md)
assert len(refs)==14
for path in refs:
    doc=ET.parse(ROOT/path).getroot()
    assert doc.tag=='{http://www.w3.org/2000/svg}svg'
    assert not doc.findall('.//s:script',ns)
fish=ET.parse(ROOT/'profile/fish.svg').getroot()
food=fish.findall('.//s:circle[@fill="#9fe8ff"]',ns)
assert len(food)==sum(v==0 for v in days.values())
assert all(c.find('s:animate[@attributeName="opacity"]',ns) is not None for c in food)
assert len(fish.findall('.//s:animateMotion',ns))==4
city=ET.parse(ROOT/'profile/city-3d.svg').getroot()
assert len(city.findall('.//s:polygon',ns))==3*len(days)
assert any('Activity mix' in (t.text or '') for t in city.findall('.//s:text',ns))
assert 'width="49%"' in md and md.count('<a href="https://github.com/Rameez-Raja-1999/')==4
print('PASS: original 14 SVG panels, clickable cards, city buildings, empty-day-only food animation.')

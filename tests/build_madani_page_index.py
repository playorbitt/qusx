"""Build the Madani V2 page index from the canonical upstream QUSX files."""
import concurrent.futures
import json
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = 'https://raw.githubusercontent.com/dfordev1/usxv2/main/output/madani-v2/'
ROOT = Path(__file__).resolve().parents[1]

def entries(chapter):
    with urllib.request.urlopen(BASE + f'{chapter:03d}.qusx.xml', timeout=20) as response:
        xml = ET.fromstring(response.read())
    assert int(xml.get('surah')) == chapter
    juz = page = ayah = None
    result = []
    for part in xml:
        tag = part.tag.split('}')[-1]
        if part.get('sid') and part.get('number'):
            value = int(part.get('number'))
            if tag == 'juz':
                juz = value
            elif tag == 'page':
                page = value
            elif tag == 'ayah':
                ayah = value
        if tag == 'word' and ayah is not None:
            assert page and juz
            result.append((page, juz, chapter, ayah))
    return result

if __name__ == '__main__':
    pages = {}
    groups = {}
    parts = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        for rows in pool.map(entries, range(1, 115)):
            for page, juz, chapter, ayah in rows:
                pages.setdefault(page, [juz, chapter, ayah])
                groups.setdefault(page, set()).add(juz)
                bounds=parts.setdefault(juz, {}).setdefault(chapter, [ayah, ayah])
                bounds[1]=ayah
    assert sorted(pages) == list(range(1, 605))
    for n,x in groups.items():
        if len(x)>1:
            first=pages[n][0]
            assert x == {first,first+1}, (n,x)
            pages[n].append(first+1)
            print('Cross-juz page',n,pages[n])
    (ROOT / 'madani_page_index.json').write_text(json.dumps([pages[n] for n in range(1, 605)],separators=(',',':'))+'\n',encoding='utf-8')
    assert sorted(parts)==list(range(1,31))
    (ROOT / 'madani_juz_index.json').write_text(json.dumps([[[s,*bounds] for s,bounds in parts[j].items()] for j in range(1,31)],separators=(',',':'))+'\n',encoding='utf-8')
    print('Indexed 604 verified Madani V2 pages and all 30 juz track lists')



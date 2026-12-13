"""Import a trusted course built with the chapter-based HTML reader."""
import argparse
import html
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent


def plain(value):
    return html.unescape(re.sub(r'<[^>]+>', '', value)).strip()


def topics(body):
    body = re.sub(r'^\s*<h1>.*?</h1>', '', body, count=1)
    body = re.sub(r'<hr/>\s*$', '', body).strip()
    body = body.replace('<div class="section-card section-interview">',
                        '<h2>Interview Corner</h2><div class="section-card section-interview">')
    parts = re.split(r'<h2>(.*?)</h2>', body, flags=re.S)
    if parts[0].strip():
        parts = ['', 'Introduction', *parts]
    result = []
    for heading, content in zip(parts[1::2], parts[2::2]):
        title = plain(heading)
        key = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')
        number = re.match(r'^(\d+)\.(\d+)\b', title)
        if number:
            key = '-'.join(number.groups())
        if not key or any(t['id'] == key for t in result):
            raise ValueError(f'Invalid or duplicate topic: {title}')
        tags = [label for label, marker in [('Interview','section-interview'),
                ('Diagram','class="mermaid"'), ('Code','<pre><code'), ('Table','<table')]
                if marker in content]
        if 'case study' in title.lower():
            tags.append('Case study')
        result.append(dict(id=key, title=title, tags=tags, body=content.strip()))
    return result


def convert(source):
    meta = json.loads(re.search(r'const META = (\[.*?\]);', source, re.S)[1])
    sections = dict(re.findall(r'<section class="chapter" id="c(\d+)" hidden>(.*?)</section>', source, re.S))
    lessons = []
    for i, item in enumerate(meta[1:], 1):
        body = sections[str(i)]
        if re.search(r'<(?:script|iframe|object|embed)\b|\son\w+\s*=|javascript:', body, re.I):
            raise ValueError(f'Unexpected active content in lesson {i}')
        items = topics(body)
        if not items:
            raise ValueError(f'Empty lesson {i}')
        lessons.append(dict(id=i, title=item['title'], module=item['module'], topics=items))
    return lessons


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('course', choices=[c['id'] for c in json.loads((ROOT/'courses.json').read_text()) if c.get('reader') != 'enterprise'])
    parser.add_argument('source', type=Path)
    args = parser.parse_args()
    data = convert(args.source.read_text(encoding='utf-8'))
    if args.course == 'rag':
        from rag_depth import enrich
        data = enrich(data)
    (ROOT/'content').mkdir(exist_ok=True)
    (ROOT/'content'/f'{args.course}.json').write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(len(data), 'lessons,', sum(len(l['topics']) for l in data), 'topics')

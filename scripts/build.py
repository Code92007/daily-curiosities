#!/usr/bin/env python3
"""Build a standalone noteboard from the canonical README, using only stdlib."""
import html
import json
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '_site'


def inline(text):
    """Escape text; render only normal http(s) Markdown links."""
    parts = []
    cursor = 0
    for match in re.finditer(r'\[([^\]]+)\]\((https?://[^\s)]+)\)', text):
        parts.append(html.escape(text[cursor:match.start()]))
        parts.append('<a href="{}" target="_blank" rel="noopener noreferrer">{}</a>'.format(
            html.escape(match.group(2), quote=True), html.escape(match.group(1))))
        cursor = match.end()
    parts.append(html.escape(text[cursor:]))
    return ''.join(parts)


def parse_notes(readme):
    wall = readme.split('## 便签墙\n', 1)[1].split('\n## ', 1)[0]
    notes = []
    for block in re.split(r'(?=^### )', wall, flags=re.M):
        if not block.startswith('### '):
            continue
        heading = re.match(r'### (\S+) (\d+)｜(.+)\n', block)
        if not heading:
            raise ValueError('便签标题格式不正确：' + block.splitlines()[0])
        metadata = re.search(r'^((?:`[^`]+`\s*)+)· (\d{4}-\d{2}-\d{2})$', block, re.M)
        body = re.findall(r'^> (.+)$', block, re.M)
        details = re.search(r'<details>\s*<summary>[^<]+</summary>(.*?)</details>', block, re.S)
        if not metadata or not body or not details:
            raise ValueError('便签缺少标签、日期、正文或来源：' + heading.group(2))
        sources = [line[2:] for line in details.group(1).strip().splitlines() if line.startswith('- ')]
        if not sources:
            raise ValueError('便签缺少来源：' + heading.group(2))
        notes.append(dict(emoji=heading.group(1), id=heading.group(2), title=heading.group(3),
                          tags=re.findall(r'`([^`]+)`', metadata.group(1)), date=metadata.group(2),
                          body=''.join(body), sources=sources))
    if not notes or len({int(n['id']) for n in notes}) != len(notes):
        raise ValueError('便签为空或编号重复')
    return notes


def render_note(note):
    color = {'🟦': 'blue', '🟩': 'green', '🟪': 'pink', '🟥': 'pink'}.get(note['emoji'], 'yellow')
    tags = ''.join('<span class="note-tag"># {}</span>'.format(html.escape(tag)) for tag in note['tags'])
    sources = ''.join('<li>{}</li>'.format(inline(source)) for source in note['sources'])
    search_text = ' '.join([note['id'], note['title'], note['body'], *note['tags']]).lower()
    return '''
          <article class="note note-{color}" id="note-{id}" data-tags="{data_tags}" data-search="{search}">
            <div class="note-meta"><span class="note-number">NO. {id}</span><time datetime="{date}">{date}</time></div>
            <h3>{title}</h3>
            <p class="note-body">{body}</p>
            <div class="note-tags" aria-label="标签">{tags}</div>
            <details class="sources"><summary>翻到背面 · 来源与证据</summary><div class="sources-content"><ul>{sources}</ul></div></details>
          </article>'''.format(color=color, id=html.escape(note['id']), date=note['date'],
                              data_tags=html.escape(json.dumps(note['tags'], ensure_ascii=False), quote=True),
                              search=html.escape(search_text, quote=True), title=html.escape(note['title']),
                              body=html.escape(note['body']), tags=tags, sources=sources)


def build():
    notes = parse_notes((ROOT / 'README.md').read_text(encoding='utf-8'))
    tags = list(dict.fromkeys(tag for note in notes for tag in note['tags']))
    buttons = ''.join('<button type="button" class="filter" data-filter="{0}" aria-pressed="false">{0}</button>'.format(
        html.escape(tag, quote=True)) for tag in tags)
    template = (ROOT / 'site/index.html').read_text(encoding='utf-8')
    replacements = {'{{COUNT}}': str(len(notes)).zfill(2), '{{UPDATED}}': max(n['date'] for n in notes),
                    '{{TAG_FILTERS}}': buttons, '{{NOTE_CARDS}}': ''.join(map(render_note, notes))}
    for marker, value in replacements.items():
        if template.count(marker) != 1:
            raise ValueError('网页模板占位符不正确：' + marker)
        template = template.replace(marker, value)
    OUT.mkdir(exist_ok=True)
    (OUT / 'index.html').write_text(template, encoding='utf-8')
    for asset in ['styles.css', 'app.js', 'favicon.svg']:
        shutil.copyfile(ROOT / 'site' / asset, OUT / asset)
    (OUT / '.nojekyll').touch()
    print('已生成 {} 张便签 → {}'.format(len(notes), OUT))


if __name__ == '__main__':
    build()

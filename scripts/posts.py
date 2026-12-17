"""Refresh only the marked list in README.md from the portfolio feed."""
import html
import re
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree


def update(readme, feed):
    posts = {}
    for item in ElementTree.fromstring(feed).findall('channel/item'):
        url = item.findtext('link', '').strip()
        title = ' '.join(item.findtext('title', '').split())
        if title and re.fullmatch(r'https://eldin\.space/blog/[a-z0-9-]+/', url):
            posts[url] = re.sub(r'([\\*_`\[\]])', r'\\\1', html.escape(title))
        if len(posts) == 3:
            break
    if not posts:
        raise ValueError('No valid posts in feed')
    before, rest = readme.split('<!-- posts:start -->')
    _, after = rest.split('<!-- posts:end -->')
    links = '\n'.join(f'- [{title}]({url})' for url, title in posts.items())
    return f'{before}<!-- posts:start -->\n\n{links}\n\n<!-- posts:end -->{after}'


if __name__ == '__main__':
    path = Path('README.md')
    with urlopen('https://eldin.space/blog/rss.xml', timeout=20) as response:
        path.write_text(update(path.read_text(), response.read()))

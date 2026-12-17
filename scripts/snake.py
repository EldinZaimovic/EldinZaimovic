"""Draw the public contribution calendar and a snake that eats the active days."""
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        cell = dict(attrs)
        if 'data-date' in cell and 'data-level' in cell:
            self.days[date.fromisoformat(cell['data-date'])] = int(cell['data-level'])


def draw(source):
    calendar = Calendar()
    calendar.feed(source)
    days = calendar.days
    if len(days) < 350:
        raise ValueError('Incomplete GitHub calendar')
    first = min(days)
    offset = (first.weekday() + 1) % 7
    grid = {divmod((day - first).days + offset, 7): level for day, level in days.items()}
    width = max(grid)[0] + 1
    # Sweep active weeks in alternating directions, skipping empty stretches.
    path = [(-1, 0)]
    for x in range(width):
        y = path[-1][1]
        path.append((x, y))
        if any(grid.get((x, row)) for row in range(7)):
            path.extend((x, row) for row in (range(1, 7) if y == 0 else range(5, -1, -1)))
    path.extend([(width, path[-1][1]), (width+1, path[-1][1])])
    hits = {point: i for i, point in enumerate(path)}
    colors = ['#25483d', '#51865a', '#86bd68', '#b9e78c', '#eeffd5']
    total = len(path) + 25
    size = width * 16
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {size} 120">',
           '<title>GitHub contributions by week</title>',
           '<rect width="100%" height="100%" rx="7" fill="#102e28"/>',
           '<style>@media(prefers-reduced-motion:reduce){.snake{display:none}.food{animation:none!important}}</style>']
    for (x,y), level in sorted(grid.items()):
        attrs = f'x="{x*16+2}" y="{y*16+6}" width="12" height="12" rx="2"'
        svg.append(f'<rect {attrs} fill="{colors[0]}"/>')
        if level:
            pct = hits[x,y] * 100 / total
            svg.append(f'<style>@keyframes d{x}_{y}{{0%,{pct:.2f}%{{opacity:1}}'
                       f'{pct+0.1:.2f}%,94%{{opacity:0}}100%{{opacity:1}}}}</style>'
                       f'<rect {attrs} fill="{colors[level]}" class="food" style="animation:d{x}_{y} 18s infinite"/>')
    route = 'M' + ' '.join(f'{x*16+8},{y*16+12}' for x,y in path)
    svg.append(f'<defs><path id="route" d="{route}"/></defs><g class="snake">')
    for i in range(7, -1, -1):
        color = '#f6ffdc' if not i else '#baff72'
        eyes = '<path fill="#102e28" d="M1 -4h3v3H1zM1 1h3v3H1z"/>' if not i else ''
        start, end = i / total, (len(path)-1+i) / total
        times = f'0;{start};{end};1' if i else f'0;{end};1'
        positions = '0;0;1;1' if i else '0;1;1'
        svg.append(f'<g><rect x="-7" y="-7" width="14" height="14" rx="3" fill="{color}"/>{eyes}'
                   f'<animateMotion dur="18s" rotate="auto" repeatCount="indefinite" calcMode="linear" '
                   f'keyTimes="{times}" keyPoints="{positions}"><mpath xlink:href="#route"/></animateMotion></g>')
    return '\n'.join(svg + ['</g></svg>',''])


if __name__ == '__main__':
    with urlopen('https://github.com/users/EldinZaimovic/contributions', timeout=20) as response:
        Path('assets/snake.svg').write_text(draw(response.read().decode()))

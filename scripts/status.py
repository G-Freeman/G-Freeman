"""Public GitHub counters. No personal token or private metrics required."""
from pathlib import Path
import json
import os
from urllib.request import Request, urlopen

OWNER = 'G-Freeman'
PROJECT = 'ITStudio-public'
TARGET = Path(__file__).resolve().parents[1] / 'assets' / 'status.svg'


def github(path):
    request = Request('https://api.github.com/' + path, headers={
        'Accept': 'application/vnd.github+json',
        'Authorization': 'Bearer ' + os.environ['GH_TOKEN'],
        'User-Agent': 'G-Freeman-profile',
    })
    with urlopen(request, timeout=20) as response:
        return json.load(response)


def counters():
    profile = github(f'users/{OWNER}')
    project = github(f'repos/{OWNER}/{PROJECT}')
    pulls = github(f'search/issues?q=author%3A{OWNER}+is%3Apr+is%3Amerged+is%3Apublic&per_page=1')
    if project['private'] or pulls['incomplete_results']:
        raise RuntimeError('No complete public snapshot available')
    return profile['public_repos'], pulls['total_count'], project['stargazers_count']


def render(repos, pulls, stars):
    if any(type(n) is not int or n < 0 for n in (repos, pulls, stars)):
        raise ValueError('Invalid count')
    goal = next((limit for limit in (16, 128, 512, 4096) if stars < limit), 4096)
    count = min(32, round(32 * stars / goal))
    ticks = ''.join(f'<rect x="{508 + 12*i}" y="82" width="9" height="13" fill="{color}"/>'
                    for i in range(32) for color in ['#ffa138' if i < count else '#353536'])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="920" height="120" viewBox="0 0 920 120" role="img">
<title>{repos} публичных репозиториев, {pulls} принятых публичных PR, ITStudio — {stars} из {goal} звёзд</title>
<rect width="920" height="120" fill="#121315" rx="8"/>
<path d="M239 23v74M483 23v74" stroke="#3b3a38"/>
<g font-family="monospace" font-size="16" letter-spacing="1.1" fill="#d2cbc1">
<text x="24" y="38">PUBLIC REPOS</text><text x="264" y="38">PUBLIC PRs MERGED</text>
<text x="508" y="38" fill="#ffa138">ITSTUDIO / STARSTRUCK</text></g>
<g font-family="sans-serif" font-weight="bold" font-size="46" fill="#fff5e5">
<text x="23" y="94">{repos}</text><text x="263" y="94">{pulls}</text>
<text text-anchor="end" x="889" y="66" font-size="25">{stars} / {goal}</text></g>
{ticks}
</svg>
'''


if __name__ == '__main__':
    TARGET.write_text(render(*counters()), encoding='utf-8')

"""Public SEO paths, separate from stable project IDs used by the content."""
from functools import lru_cache
from pathlib import Path
import json
import re
import unicodedata
from project_visibility import is_visible

BASE = Path(__file__).resolve().parent


def slugify(value):
    value = unicodedata.normalize('NFKD', value).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', value.lower()).strip('-')


@lru_cache(maxsize=1)
def project_routes():
    projects = json.loads((BASE / 'navigation.json').read_text())['projects']
    routes = {}
    for project in projects:
        parts = [slugify(project[field]) for field in ('name', 'city', 'project_type')]
        if not all(parts):
            raise ValueError('Cada URL requiere nombre, ciudad y tipo confirmados')
        routes[project['route']] = 'proyectos/' + '-'.join(parts)
    if len(set(routes.values())) != len(projects):
        raise ValueError('Las URLs SEO de proyectos deben ser únicas')
    return routes


def public_route(route):
    route = route.strip('/')
    return project_routes().get(route, route)


def project_links(document):
    """Resolve literal home links and the parent iframe's strict allowlist."""
    for old, new in project_routes().items():
        document = document.replace(old + '/index.html', new + '/')
        if not is_visible(old):
            document = document.replace("'" + new + "/',", '')
    return document


def legacy_project_routes():
    aliases = {**project_routes(), 'proyectos/patio': public_route('proyectos/pinares')}
    projects = json.loads((BASE / 'navigation.json').read_text())['projects']
    for project in projects:
        for old in project.get('legacy_routes', []):
            aliases[old] = public_route(project['route'])
    return aliases


def write_redirects(target):
    redirects = {}
    aliases = legacy_project_routes()
    published = {new for old,new in project_routes().items() if is_visible(old)}
    for old, new in aliases.items():
        if new not in published:
            continue
        for suffix in ('', '/', '/index.html'):
            redirects['/' + old + suffix] = '/' + new + '/'
    (target / 'redirects.json').write_text(
        json.dumps(redirects, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

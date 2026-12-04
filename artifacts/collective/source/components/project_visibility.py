"""Reversible publication policy. Original project records remain untouched."""
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
HIDDEN_PROJECTS = frozenset(json.loads((BASE / 'project-visibility.json').read_text())['hidden_projects'])
HOME_ORDER = ['pinares', 'tuliv-historico', 'bosque', 'maua', 'savvy']


def is_visible(route):
    return route not in HIDDEN_PROJECTS


def visible_projects():
    return [p for p in json.loads((BASE / 'navigation.json').read_text())['projects'] if is_visible(p['route'])]


def home_order():
    return [slug for slug in HOME_ORDER if is_visible('proyectos/' + slug)]


def filter_home(fragment):
    """Remove unpublished cards/images/controls before resolving their resources."""
    for index, slug in enumerate(HOME_ORDER):
        if is_visible('proyectos/' + slug):
            continue
        fragment = re.sub(r'<img\b[^>]*data-project-image="' + str(index) + r'"[^>]*>', '', fragment)
        fragment = re.sub(
            r'<(?P<tag>button|a)\b(?=[^>]*(?:data-select-project|data-open-project)="' + str(index) +
            r'")[^>]*>.*?</(?P=tag)>', '', fragment, flags=re.S)
    mapping = {str(HOME_ORDER.index(slug)): str(i) for i, slug in enumerate(home_order())}
    fragment = re.sub(r'(data-(?:project-image|project-thumb|select-project|open-project)=")(\d+)(")',
                      lambda m: m[1] + mapping[m[2]] + m[3], fragment)
    fragment = re.sub(r'(id="cf-slide-count">)01 / \d+', lambda m: m[1] + '01 / ' + str(len(home_order())).zfill(2), fragment)
    if not is_visible('proyectos/bosque'):
        fragment = fragment.replace('Dos proyectos.<br>Una visión compartida.', 'Un proyecto.<br>Una visión compartida.')
        fragment += '\n<style>#collective-home-combined .cf-new-project-grid{grid-template-columns:minmax(0,1fr);max-width:800px;margin-inline:auto}</style>\n'
    # The original export used four fixed slots. Generated controls follow the
    # published array, including wrapping and the final wheel/touch boundary.
    fragment = fragment.replace('selected=(index+4)%4', 'selected=(index+slides.length)%slides.length')
    fragment = fragment.replace("+' / 04'", "+' / '+String(slides.length).padStart(2,'0')")
    fragment = fragment.replace('selected<3', 'selected<slides.length-1')
    fragment = fragment.replace("': Origen Equanime'", "': Origen '+slide.origin")
    return re.sub(r'(?m)^[ \t]+$', '', fragment)

import { readFileSync } from 'node:fs';

const read = name => JSON.parse(readFileSync(new URL('./source/components/' + name, import.meta.url), 'utf8'));
const hidden = new Set(read('project-visibility.json').hidden_projects);
const projects = read('navigation.json').projects.filter(project => hidden.has(project.route));
const slugify = value => value.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const paths = new Set(projects.flatMap(project => [
  project.route, ...(project.legacy_routes || []),
  'proyectos/' + [project.name, project.city, project.project_type].map(slugify).join('-'),
]));
export const isHiddenProjectPath = path => paths.has(path.replace(/^\//, '').replace(/\/index\.html$/, '').replace(/\/$/, ''));
export const isHiddenProjectName = value => projects.some(project => project.name.toLocaleLowerCase('es') === value.trim().toLocaleLowerCase('es'));
export const isHiddenProjectMedia = path => /^\/(?:media|assets)\//.test(path) &&
  projects.some(project => {
    const name = path.split('/').at(-1);
    const key = project.route.split('/').at(-1);
    return name.startsWith(key + '.') || name.startsWith(key + '-');
  });

"""Home images are separate files, not base64 payloads inside the iframe."""
from pathlib import Path
import hashlib
import json

RESOURCES = Path(__file__).resolve().parent.parent / 'home-actual/recursos'
PROJECT_IMAGES = json.loads((Path(__file__).parent / 'project-images.json').read_text())


def cloud_image_url(key):
    image = PROJECT_IMAGES.get((key or '').removesuffix('-menu'))
    if image:
        return 'media/' + image['name'] + '.' + image.get('extension', 'png') + '?v=' + image['version'][:12]
    return None


def home_image_url(filename):
    cloud_url = cloud_image_url(Path(filename).stem)
    if cloud_url:
        return '{COLLECTIVE_ASSET_BASE}../' + cloud_url
    version = hashlib.sha256((RESOURCES / filename).read_bytes()).hexdigest()[:12]
    # The parent resolves its own asset base before loading the sandboxed frame,
    # so the same files work in preview and on the published domain.
    return '{COLLECTIVE_ASSET_BASE}' + filename + '?v=' + version

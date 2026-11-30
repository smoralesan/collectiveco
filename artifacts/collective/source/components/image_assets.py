"""Home images are separate files, not base64 payloads inside the iframe."""
from pathlib import Path
import hashlib

RESOURCES = Path(__file__).resolve().parent.parent / 'home-actual/recursos'


def home_image_url(filename):
    version = hashlib.sha256((RESOURCES / filename).read_bytes()).hexdigest()[:12]
    # The parent resolves its own asset base before loading the sandboxed frame,
    # so the same files work in preview and on the published domain.
    return '{COLLECTIVE_ASSET_BASE}' + filename + '?v=' + version

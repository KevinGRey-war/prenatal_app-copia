"""Reuse the approved painted game artwork without changing its pixels."""
import base64
import html
from functools import lru_cache
from itertools import count
from pathlib import Path

ROOT = Path(__file__).parent
_ids = count()


@lru_cache(maxsize=4)
def image_uri(relative):
    return 'data:image/png;base64,' + base64.b64encode((ROOT / relative).read_bytes()).decode('ascii')


def illustration(kind, stage=0):
    if kind == 'help':
        asset, view, width, height = 'prenatal_tutor/assets/nia-natural-v3.png', '90 0 840 1050', 1024, 1536
        label = 'Nia, tu guía educativa'
    elif kind == 'learn':
        asset, view, width, height = 'gestation_game/assets/choices-stage-1-v1.png', '512 341.333 512 341.333', 1536, 1024
        label = 'Tus cuidados, explicados paso a paso'
    else:
        asset, width, height = 'gestation_game/assets/maternal-stages-v3.png', 1536, 1024
        view = f'{(stage % 3) * 512} {(stage // 3) * 512} 512 512'
        label = 'Mamá y bebé' if stage == 4 else 'Mamá en esta etapa del embarazo'
    x, y, clip_width, clip_height = view.split()
    clip = f'portal-art-{next(_ids)}'
    return (f'<svg class="portal-painted {kind}" viewBox="{view}" role="img" aria-label="{html.escape(label)}" '
            f'xmlns="http://www.w3.org/2000/svg"><defs><clipPath id="{clip}" clipPathUnits="userSpaceOnUse">'
            f'<rect x="{x}" y="{y}" width="{clip_width}" height="{clip_height}"/></clipPath></defs>'
            f'<image href="{image_uri(asset)}" width="{width}" height="{height}" clip-path="url(#{clip})"/></svg>')

"""Keep the native controls and each activity on the shared colour scale."""
from pathlib import Path
import re
import unittest

from prenatal_theme import PALETTE

ROOT = Path(__file__).resolve().parents[1]
COLORS = dict(re.findall(r'--vn-([\w-]+):\s*(#[\da-f]{6});', PALETTE))


def luminance(color):
    values = [int(color[pos:pos+2], 16) / 255 for pos in (1, 3, 5)]
    linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in values]
    return sum(channel * weight for channel, weight in zip(linear, (.2126, .7152, .0722)))


class PaletteTests(unittest.TestCase):
    def test_standard_text_and_buttons_have_readable_contrast(self):
        pairs = [(text, surface) for text in ('ink', 'body', 'muted', 'accent', 'deep')
                 for surface in ('paper', 'wash', 'soft', 'tint')]
        pairs.extend([('bright', 'paper'), ('good', 'good-bg'), ('alert', 'alert-bg'),
                      ('caution', 'caution-bg')])
        for dark, light in pairs:
            ratio = (luminance(COLORS[light]) + .05) / (luminance(COLORS[dark]) + .05)
            self.assertGreaterEqual(ratio, 4.5, (dark, light))

    def test_native_controls_match_component_palette(self):
        config = (ROOT / '.streamlit/config.toml').read_text(encoding='utf-8')
        for field, role in [('primaryColor', 'accent'), ('backgroundColor', 'wash'),
                            ('textColor', 'ink'), ('secondaryBackgroundColor', 'soft')]:
            self.assertIn(f'{field} = "{COLORS[role]}"', config)

    def test_palette_references_are_defined(self):
        definitions = set(re.findall(r'--vn-[\w-]+(?=:)', PALETTE))
        files = [ROOT / name for name in ('portal.css', 'prenatal_theme.py', 'admin_reportes.py',
                                          'app.py', 'learning_metrics.py', 'patient_portal.py')]
        for folder in ('gestation_game', 'prenatal_tutor', 'test_music'):
            files.extend((ROOT / folder).glob('*.css'))
            index = ROOT / folder / 'index.html'
            self.assertIn('id="vida-palette"', index.read_text(encoding='utf-8'))
            files.append(index)
        for path in files:
            used = set(re.findall(r'var\((--vn-[\w-]+)', path.read_text(encoding='utf-8')))
            self.assertFalse(used - definitions, (path, used - definitions))

import json
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from gestation_game import STAGES, stage_clips
from nia_voice import voice_settings
from scripts.build_nia_voice import lines, REVISION
from voice_feedback import ASSETS, clip_path


class State(dict):
    __setattr__ = dict.__setitem__


class NiaVoiceTests(unittest.TestCase):
    def test_components_share_one_preference_without_changing_results(self):
        state = State()
        with patch('nia_voice.st', SimpleNamespace(session_state=state)):
            guide = voice_settings('guide')
            self.assertFalse(guide['muted'])
            state['guide'] = dict(action='nia_voice', muted=True)
            guide['on_change']()
            for event in [dict(history=[]), dict(action='ask'), dict(action='nia_voice', muted='false')]:
                activity = voice_settings('next')
                self.assertTrue(activity['muted'])
                state['next'] = event
                activity['on_change']()
                self.assertEqual(state['next'], event)
            self.assertTrue(voice_settings('next')['muted'])
            state['next'] = dict(action='nia_voice', muted=False)
            activity['on_change']()
            self.assertFalse(voice_settings('guide')['muted'])

    def test_voice_is_consistent_across_current_content(self):
        manifest = json.loads((ASSETS / 'manifest.json').read_text(encoding='utf-8'))
        for text in set(lines()):
            path = clip_path(text)
            self.assertTrue(path.is_file(), text)
            self.assertEqual(manifest[path.stem]['voice'], REVISION, text)
            self.assertEqual(manifest[path.stem]['bytes'], path.stat().st_size)
        for stage in STAGES:
            clips = stage_clips(stage)
            self.assertEqual(len(clips), len(stage['foods']))
            self.assertTrue(all(clips))

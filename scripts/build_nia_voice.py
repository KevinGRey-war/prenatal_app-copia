"""Build Nia's Spanish clips locally. Only public teaching material is read."""
import ast
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from additional_questions import ADDITIONAL
from feedback_examples import example_for
from final_review import review_cards, survey_cards, test_error_cards
from gestation_game import STAGES as GAME_STAGES, game_line
from learning_guides import all_narrations as guide_lines
from nia_knowledge import all_narrations as advice_lines
from obstetric_questions import EVENTS
from patient_education import answer_feedback, teaching_reason
from portal_content import STAGES, recognition_cards

VOICE = 'es_ES-sharvard-medium'
REVISION = VOICE + '-F1'
MODEL_HASH = '234dc4cf0fdb53ccb76b9b2c4d7ef1330364762674c1b78c1b62d8608c528a54'


def lines():
    yield from advice_lines()
    yield from guide_lines()
    for stage in GAME_STAGES:
        for choice in stage['foods']:
            yield game_line(choice)
        good = [dict(stage=stage['name'], **a) for a in stage['foods'] if a['good']]
        wrong = [dict(stage=stage['name'], **a) for a in stage['foods'] if not a['good']]
        for count in range(len(wrong) + 1):
            for card in review_cards([], good + wrong[:count], standalone=True):
                yield card['text']
            for score in (0, 7, 10):
                answers = [dict(correct=i < score, question='', selected='', answer='', feedback='') for i in range(10)]
                yield review_cards(answers, good + wrong[:count])[-1]['text']

    yield 'Soy Nia, tu asistente de inteligencia artificial. Vamos a reforzar las decisiones que te hicieron dudar. Este resultado describe aprendizaje, no tu estado de salud.'
    yield 'Reconociste todas las escenas. Sigue consultando tus dudas y buscando ayuda ante señales de alarma.'
    for stage in STAGES:
        for card in recognition_cards(stage):
            yield card['reason']
            for title in ('¡Bien identificado!', 'Vamos a aclararlo juntas'):
                yield title + '. ' + card['reason']

    tree = ast.parse((ROOT / 'app.py').read_text(encoding='utf-8'))
    bank = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'BANCO' for t in n.targets))
    bank.update(ADDITIONAL)
    yield survey_cards([dict(correct=True)] * 10)[0]['text']
    for stage in bank:
        for q in bank[stage] + EVENTS[stage]:
            for answer in q['opts']:
                yield answer_feedback(q, answer)
                if answer != q['corr']:
                    row = dict(correct=False, question=q['q'], selected=answer, answer=q['corr'],
                               feedback=teaching_reason(q), example=example_for(q))
                    yield survey_cards([row] * 10)[0]['text']
                    yield test_error_cards([row])[0]['text']


def spoken(text):
    text = re.sub(r'\bNia\b', 'Nía', text).replace('OMS', 'Organización Mundial de la Salud')
    text = re.sub(r'(?<=\d)\s*°\s*C\b', ' grados Celsius', text)
    text = re.sub(r'(?<=\d)\s*[–-]\s*(?=\d)', ' a ', text)
    text = re.sub(r'(?<=\d)\s*%', ' por ciento', text)
    return ' '.join(text.replace('«', '').replace('»', '').split())


def synthesize(voice, config, text):
    import lameenc
    import numpy as np

    rate = voice.config.sample_rate
    audio = []
    for chunk in voice.synthesize(spoken(text), syn_config=config):
        if audio:
            audio.append(np.zeros(round(rate * .22), dtype=np.int16))
        audio.append(chunk.audio_int16_array)
    audio.append(np.zeros(round(rate * .15), dtype=np.int16))
    data = np.concatenate(audio)
    # Slightly lower register, with a gentle roll-off of sharp consonants.
    data = np.convolve(data, [.13, .74, .13], mode='same').astype(np.int16)
    positions = np.arange(0, len(data), .957)
    samples = np.interp(positions, np.arange(len(data)), data).astype('<i2')
    encoder = lameenc.Encoder()
    encoder.set_bit_rate(48)
    encoder.set_in_sample_rate(rate)
    encoder.set_channels(1)
    encoder.set_quality(3)
    mp3 = bytes(encoder.encode(samples.tobytes())) + bytes(encoder.flush())
    seconds = round(len(samples) / rate, 2)
    if not 0.3 < seconds < 100 or len(mp3) < 1000 or not np.any(data):
        raise ValueError(f'Unexpected output for {text[:45]}')
    return mp3, seconds


def main(model):
    from piper_tts import PiperVoice, SynthesisConfig
    if hashlib.sha256(model.read_bytes()).hexdigest() != MODEL_HASH:
        raise ValueError('Expected the documented Sharvard medium model')
    voice = PiperVoice.load(model)
    config = SynthesisConfig(speaker_id=1, length_scale=1.07, noise_scale=.52, noise_w_scale=.48, volume=.84)
    target = ROOT / 'voice_assets'
    manifest = target / 'manifest.json'
    index = json.loads(manifest.read_text(encoding='utf-8'))
    items = list(dict.fromkeys(lines()))
    print(f'{len(items)} recordings', flush=True)
    for i, text in enumerate(items, 1):
        key = hashlib.sha256(text.encode()).hexdigest()
        path = target / (key + '.mp3')
        if index.get(key, {}).get('voice') == REVISION and path.is_file():
            continue
        mp3, seconds = synthesize(voice, config, text)
        path.write_bytes(mp3)
        index[key] = dict(seconds=seconds, bytes=len(mp3), voice=REVISION)
        if i % 25 == 0:
            manifest.write_text(json.dumps(index, indent=2), encoding='utf-8')
            print(f'{i}/{len(items)}', flush=True)
    manifest.write_text(json.dumps(index, indent=2), encoding='utf-8')
    print('Complete', flush=True)


if __name__ == '__main__':
    main(Path(sys.argv[1]))

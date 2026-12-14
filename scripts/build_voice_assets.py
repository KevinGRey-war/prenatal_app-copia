"""Build Spanish educational audio on Windows using installed SAPI and lameenc.

Development only: pip install lameenc==1.9.0. No TTS dependency at deployment.
Run from repository root: python scripts/build_voice_assets.py
"""
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import wave

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from additional_questions import ADDITIONAL
from obstetric_questions import EVENTS
from feedback_examples import example_for, final_parts, test_risk
from patient_education import answer_feedback
from learning_guides import all_narrations


def texts():
    tree = ast.parse((ROOT / "app.py").read_text(encoding="utf-8"))
    bank = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "BANCO" for t in n.targets))
    bank.update(ADDITIONAL)
    bank = {name: questions + EVENTS[name] for name, questions in bank.items()}
    result = {f"Pregunta {number}." for number in range(1, 11)}
    result.update(all_narrations())
    from nia_knowledge import all_narrations as advice_narrations
    result.update(advice_narrations())
    result.add("Incorrecto.")
    for stage in bank.values():
        for q in stage:
            example = example_for(q)
            result.add(q["bien"])
            for answer in q["opts"]:
                result.add(answer_feedback(q, answer))
                correct = answer == q["corr"]
                if not correct:
                    result.add(f"Elegiste «{answer}». La respuesta correcta es «{q['corr']}». {q['mal']} {example}")
                row = dict(question=q["q"], selected=answer, answer=q["corr"], correct=correct,
                           feedback=q["bien"] if correct else q["mal"], example=example)
                result.update(final_parts([row], 0, test_risk(0)))
    for score in range(11):
        result.update(final_parts([], score, test_risk(score)))
    # The new recognition game uses the same automatic audio/Nia component.
    from portal_content import STAGES, recognition_cards
    result.add('Soy Nia, tu asistente de inteligencia artificial. Vamos a reforzar las decisiones que te hicieron dudar. Este resultado describe aprendizaje, no tu estado de salud.')
    result.add('Reconociste todas las escenas. Sigue consultando tus dudas y buscando ayuda ante señales de alarma.')
    for stage in STAGES:
        for card in recognition_cards(stage):
            result.add(card['reason'])
            for title in ('¡Bien identificado!', 'Vamos a aclararlo juntas'):
                result.add(title+'. '+card['reason'])
    from final_review import review_cards
    from gestation_game import STAGES as game_stages
    for stage in game_stages:
        good = [dict(stage=stage['name'], **a) for a in stage['foods'] if a['good']]
        wrong = [dict(stage=stage['name'], **a) for a in stage['foods'] if not a['good']]
        for count in (0, 1, 3, 4):
            actions = good + wrong[:count]
            result.update(c['text'] for c in review_cards([], actions, standalone=True))
            for score in (0, 7, 10):
                answers = [dict(correct=i < score, question='', selected='', answer='', feedback='') for i in range(10)]
                cards = review_cards(answers, actions)
                result.add(cards[0]['text'])
                result.add(cards[-1]['text'])
    return sorted(result)


def main():
    import lameenc
    work = ROOT / ".test-data" / "voice-build"
    work.mkdir(parents=True, exist_ok=True)
    target = ROOT / "voice_assets"
    target.mkdir(exist_ok=True)
    items = [{"id": hashlib.sha256(text.encode()).hexdigest(), "text": text} for text in texts()]
    metadata_path = target / 'manifest.json'
    metadata = json.loads(metadata_path.read_text(encoding='utf-8')) if metadata_path.exists() else {}
    # Reuse existing recordings; regenerate only new patient-facing wording.
    items = [item for item in items if item['id'] not in metadata or not (target / (item['id'] + '.mp3')).is_file()]
    if not items:
        print('All requested Spanish audio clips are already available')
        return
    manifest = work / "texts.json"
    manifest.write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8-sig")
    subprocess.run(["powershell.exe", "-NoProfile", "-File", str(ROOT / "scripts" / "synthesize_voice.ps1"),
                    "-Manifest", str(manifest), "-OutputDirectory", str(work)], check=True)
    for item in items:
        with wave.open(str(work / (item["id"] + ".wav")), "rb") as wav:
            assert wav.getnchannels() == 1 and wav.getsampwidth() == 2
            encoder = lameenc.Encoder()
            encoder.set_bit_rate(48)
            encoder.set_in_sample_rate(wav.getframerate())
            encoder.set_channels(1)
            encoder.set_quality(2)
            data = bytes(encoder.encode(wav.readframes(wav.getnframes()))) + bytes(encoder.flush())
            assert not data.startswith(b"ID3")
            (target / (item["id"] + ".mp3")).write_bytes(data)
            metadata[item["id"]] = {"seconds": round(wav.getnframes() / wav.getframerate(), 2), "bytes": len(data)}
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"Generated {len(items)} Spanish audio clips; {sum(m['bytes'] for m in metadata.values()) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()

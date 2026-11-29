"""Patient-facing teaching, shared by the quiz and the final spoken review.

The original question bank and scoring are not modified. Every answer teaches
the same established explanation; examples make the knowledge usable at home.
"""
import re
from feedback_examples import example_for
from obstetric_learning import CASES


def teaching_reason(question):
    return re.sub(r'^(?:Correcto|Excelente|Muy bien)[.!]\s*', '', question['bien']).strip()


def answer_feedback(question, selected):
    correct = selected == question['corr']
    welcome = ('¡Correcto! Vas aprendiendo a cuidarte.' if correct else
               'Esta vez no es la respuesta correcta. Vamos a repasarla juntas.')
    answer = '' if correct else f" Elegiste «{selected}». La respuesta correcta es «{question['corr']}»."
    return f"{welcome}{answer} {teaching_reason(question)} {example_for(question)}"


def learning_guide():
    """Teach all five game situations before practice, whichever quiz is chosen."""
    return [dict(title=title, situation=situation, answer=correct, reason=explanation)
            for title, situation, correct, _, _, explanation in CASES]

"""Game learning accuracy, independent of the quiz's ten-answer scale."""
import math

GAME_METRIC_FORMULA = 'Aciertos ÷ elecciones realizadas × 100'
GAME_METRIC_RANGES = (
    'Menos del 70 %: riesgo educativo alto; '
    'desde el 70 % y menos del 90 %: riesgo educativo leve; desde el 90 % hasta el 100 %: '
    'sin riesgo educativo.'
)
GAME_METRIC_EXPLANATION = (
    'Para calcular tu porcentaje, dividimos los aciertos entre todas las elecciones que realizaste '
    'y multiplicamos por cien. ' + GAME_METRIC_RANGES
)
GAME_METRIC_GUIDE = (
    GAME_METRIC_FORMULA + '. ' + GAME_METRIC_RANGES + ' Durante la partida el resultado es provisional. '
    'Las tarjetas que no elegiste no cuentan como errores. '
    'Estas categorías miden aprendizaje, no la salud de mamá ni del bebé.'
)


def show_game_metric(correct=None, total=None):
    """Keep the scoring rules visible after the spoken recap and in the ranking."""
    import streamlit as st
    with st.container(border=True):
        st.markdown('**Métrica de aciertos del juego**')
        st.markdown(f'**{GAME_METRIC_FORMULA}**')
        if correct is not None and total is not None:
            percentage = game_accuracy(correct, total)
            st.write(f'Tu resultado: {correct} ÷ {total} × 100 = {format_percentage(percentage)} de aciertos '
                     f'· {game_risk(percentage).lower()}.')
        st.write(GAME_METRIC_RANGES)
        st.caption('Elecciones realizadas = aciertos + errores. Las tarjetas no elegidas no cuentan. '
                   'Esta clasificación mide aprendizaje, no riesgo clínico.')


def game_accuracy(correct, total):
    if type(correct) is not int or type(total) is not int or not 0 <= correct <= total:
        raise ValueError('Recuento de elecciones inválido')
    # Same two-decimal rounding as the browser (including half-cent cases).
    return math.floor(10000 * correct / total + .5) / 100 if total else None


def game_risk(percentage):
    if percentage is None:
        return 'Por evaluar'
    if not math.isfinite(percentage) or not 0 <= percentage <= 100:
        raise ValueError('Porcentaje inválido')
    return ('Riesgo educativo alto' if percentage < 70 else
            'Riesgo educativo leve' if percentage < 90 else 'Sin riesgo educativo')


def format_percentage(percentage):
    return '—' if percentage is None else f'{percentage:g}'.replace('.', ',') + ' %'

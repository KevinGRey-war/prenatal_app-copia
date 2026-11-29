"""Local, idempotent attempt history for the authenticated administrator."""
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from feedback_examples import test_risk
from learning_metrics import game_accuracy, game_risk
from learning_score import identity


def _connect(path):
    con = sqlite3.connect(path, timeout=10)
    con.execute('''CREATE TABLE IF NOT EXISTS learning_attempts (
        attempt_id TEXT PRIMARY KEY, person TEXT NOT NULL, name TEXT NOT NULL,
        stage TEXT NOT NULL, test_answers TEXT NOT NULL, test_finished_at TEXT NOT NULL,
        game_actions TEXT, game_finished_at TEXT,
        metric_version TEXT NOT NULL DEFAULT 'percentage-70-90-v1')''')
    return con


def save_test_attempt(path, attempt_id, name, stage, answers):
    if not attempt_id or not identity(name) or not stage or len(answers) != 10:
        raise ValueError('Recorrido o test incompleto')
    if any(type(a.get('correct')) is not bool for a in answers):
        raise ValueError('Respuesta del test inválida')
    fields = ('question', 'selected', 'answer', 'correct', 'feedback', 'example')
    rows = [{key: row.get(key, '') for key in fields} for row in answers]
    con = _connect(path)
    try:
        with con:
            existing = con.execute('SELECT person, stage FROM learning_attempts WHERE attempt_id=?', (attempt_id,)).fetchone()
            if existing and existing != (identity(name), stage):
                raise ValueError('El recorrido pertenece a otra participante o etapa')
            con.execute('''INSERT INTO learning_attempts
                (attempt_id,person,name,stage,test_answers,test_finished_at) VALUES(?,?,?,?,?,?)
                ON CONFLICT(attempt_id) DO NOTHING''',
                (attempt_id, identity(name), name.strip(), stage, json.dumps(rows, ensure_ascii=False),
                 datetime.now(timezone.utc).isoformat()))
    finally:
        con.close()


def save_game_attempt(path, attempt_id, name, stage, actions):
    if not 5 <= len(actions) <= 9 or any(type(a.get('good')) is not bool for a in actions):
        raise ValueError('Juego incompleto')
    if sum(a['good'] for a in actions) != 5 or any(a.get('stage') != stage for a in actions):
        raise ValueError('El juego debe corresponder a la etapa del test')
    if len({a['name'] for a in actions}) != len(actions):
        raise ValueError('No se admiten elecciones repetidas')
    fields = ('stage', 'situation', 'name', 'good', 'recommended_action', 'why', 'explanation',
              'practice', 'recap', 'source', 'source_url')
    rows = [{key: row.get(key, '') for key in fields} for row in actions]
    con = _connect(path)
    try:
        with con:
            existing = con.execute('SELECT person, stage FROM learning_attempts WHERE attempt_id=?', (attempt_id,)).fetchone()
            if existing != (identity(name), stage):
                raise ValueError('No existe el test correspondiente a este juego')
            con.execute('''UPDATE learning_attempts SET game_actions=?,game_finished_at=?
                WHERE attempt_id=? AND game_actions IS NULL''',
                (json.dumps(rows, ensure_ascii=False), datetime.now(timezone.utc).isoformat(), attempt_id))
    finally:
        con.close()


def read_attempts(path):
    """Do not invent answer details for legacy score-only records."""
    if not Path(path).is_file():
        return []
    con = sqlite3.connect(path, timeout=10)
    con.row_factory = sqlite3.Row
    try:
        if not con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='learning_attempts'").fetchone():
            return []
        rows = con.execute('SELECT * FROM learning_attempts ORDER BY test_finished_at DESC, attempt_id').fetchall()
    finally:
        con.close()
    result = []
    for row in rows:
        item = dict(row)
        answers = json.loads(item.pop('test_answers'))
        actions = json.loads(item.pop('game_actions') or '[]')
        correct_test = sum(a['correct'] for a in answers)
        correct_game = sum(a['good'] for a in actions)
        game_score = game_accuracy(correct_game, len(actions))
        item.update(answers=answers, actions=actions, test_correct=correct_test,
                    test_errors=len(answers)-correct_test, test_score=correct_test*10,
                    test_risk=test_risk(correct_test), game_correct=correct_game,
                    game_errors=len(actions)-correct_game, game_total=len(actions),
                    game_score=game_score, game_risk=game_risk(game_score),
                    combined=round((correct_test*10+game_score)/2, 1) if game_score is not None else None)
        result.append(item)
    return result

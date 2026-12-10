"""Participation ledger. Local outbox plus optional durable Supabase storage.

The browser never receives database credentials. A participant is identified by
an opaque session ID, not by their name; two patients may share a name.
"""
import json
import os
import re
import sqlite3
from datetime import datetime, timezone
from urllib.parse import urlparse
from pathlib import Path

ACTIVITIES = {'test': 'Test educativo', 'game': 'Cuidar una vida',
              'signals': 'Reconoce la señal', 'learn': 'Puntos clave'}
TABLE = 'prenatal_participations'


def connect(path):
    con = sqlite3.connect(path, timeout=10)
    con.execute('''CREATE TABLE IF NOT EXISTS portal_events (
        id TEXT PRIMARY KEY, payload TEXT NOT NULL, synced INTEGER NOT NULL DEFAULT 0)''')
    con.execute('CREATE TABLE IF NOT EXISTS portal_settings (key TEXT PRIMARY KEY, value TEXT NOT NULL)')
    con.commit()
    return con


def cloud_client():
    url = os.getenv('SUPABASE_URL', '').strip()
    key = os.getenv('SUPABASE_SERVICE_ROLE_KEY', '').strip()
    if not url or not key:
        return None
    from supabase import create_client
    return create_client(url, key)


def flush_pending(path):
    """Idempotent retries; failure preserves the local record for export/retry."""
    con = connect(path)
    try:
        pending = con.execute('SELECT id,payload FROM portal_events WHERE synced=0').fetchall()
        if not pending:
            return True
        client = cloud_client()
        if client is None:
            return False
        for start in range(0, len(pending), 100):
            batch = pending[start:start+100]
            client.table(TABLE).upsert([{'id': key, 'payload': json.loads(payload)}
                                       for key, payload in batch], on_conflict='id').execute()
            with con:
                # A completion can arrive while a started record is uploading.
                # Acknowledge only the uploaded payload. If another uploader already
                # sent the completion, this older request may have overwritten it;
                # mark the current version pending again so a retry repairs it.
                con.executemany('UPDATE portal_events SET synced=CASE WHEN payload=? THEN 1 ELSE 0 END WHERE id=?',
                                [(payload, key) for key, payload in batch])
        return con.execute('SELECT 1 FROM portal_events WHERE synced=0 LIMIT 1').fetchone() is None
    except Exception:
        return False
    finally:
        con.close()


def record_event(path, event):
    required = ('id', 'participant', 'name', 'stage', 'activity', 'status')
    if any(not event.get(k) for k in required) or event['activity'] not in ACTIVITIES:
        raise ValueError('Participación incompleta')
    if event['status'] not in ('started', 'completed'):
        raise ValueError('Estado inválido')
    item = dict(event)
    item.setdefault('started_at', datetime.now(timezone.utc).isoformat())
    con = connect(path)
    try:
        with con:
            previous = con.execute('SELECT payload FROM portal_events WHERE id=?', (item['id'],)).fetchone()
            if previous:
                old = json.loads(previous[0])
                if any(old[k] != item[k] for k in ('participant', 'activity', 'stage')):
                    raise ValueError('El intento pertenece a otra actividad o participante')
                if old['status'] == 'completed':
                    item = old
                item['started_at'] = old['started_at']
            if item['status'] == 'completed':
                item.setdefault('finished_at', datetime.now(timezone.utc).isoformat())
            if not previous or old['status'] != 'completed':
                con.execute('INSERT INTO portal_events VALUES(?,?,0) ON CONFLICT(id) DO UPDATE SET payload=excluded.payload,synced=0',
                            (item['id'], json.dumps(item, ensure_ascii=False)))
    finally:
        con.close()
    flush_pending(path)
    return item


def read_events(path, *, remote=False):
    con = connect(path)
    try:
        rows = {key: json.loads(payload) for key, payload in con.execute('SELECT id,payload FROM portal_events')}
    finally:
        con.close()
    # Remote errors are surfaced by the administrator, never presented as an empty history.
    if remote:
        client = cloud_client()
        if client:
            offset = 0
            while True:
                result = client.table(TABLE).select('id,payload').order('id').range(offset, offset+499).execute()
                for row in result.data:
                    if row['id'] not in rows or rows[row['id']]['status'] != 'completed':
                        rows[row['id']] = row['payload']
                if len(result.data) < 500:
                    break
                offset += 500
    return sorted(rows.values(), key=lambda r: r['started_at'], reverse=True)


def get_contact(path):
    con = connect(path)
    try:
        row = con.execute("SELECT value FROM portal_settings WHERE key='contact'").fetchone()
    finally:
        con.close()
    return json.loads(row[0]) if row else {
        'name': os.getenv('PROFESSIONAL_CONTACT_NAME', ''),
        'url': os.getenv('PROFESSIONAL_CONTACT_URL', '')}


def valid_contact(url):
    if re.fullmatch(r'mailto:[A-Za-z0-9._+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}', url):
        return True
    if re.fullmatch(r'tel:\+?[0-9]{7,15}', url):
        return True
    parsed = urlparse(url)
    return (parsed.scheme == 'https' and bool(parsed.hostname) and not parsed.username
            and not parsed.password and not any(c.isspace() for c in url))


def save_contact(path, name, url):
    if not name.strip() or not valid_contact(url):
        raise ValueError('Indica el nombre y un enlace HTTPS, mailto: o tel: válido.')
    con = connect(path)
    try:
        with con:
            con.execute("INSERT INTO portal_settings VALUES('contact',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                        (json.dumps({'name': name.strip()[:100], 'url': url}),))
    finally:
        con.close()


def get_contacts(path):
    con = connect(path)
    try:
        row = con.execute("SELECT value FROM portal_settings WHERE key='contacts'").fetchone()
    finally:
        con.close()
    if row:
        return json.loads(row[0])
    configured = os.getenv('PROFESSIONAL_CONTACTS_JSON', '')
    if configured:
        return json.loads(configured)
    legacy = get_contact(path)
    if legacy['name'] and legacy['url']:
        return [legacy]
    return json.loads(Path(__file__).with_name('professional_contacts.json').read_text(encoding='utf-8'))


def save_contacts(path, contacts):
    if not contacts or len(contacts) > 10:
        raise ValueError('Añade entre uno y diez contactos.')
    if any(not c.get('name', '').strip() or not valid_contact(c.get('url', '')) for c in contacts):
        raise ValueError('Cada contacto necesita un nombre y un enlace HTTPS, mailto: o tel: válido.')
    clean = [{'name': c['name'].strip()[:100], 'url': c['url']} for c in contacts]
    con = connect(path)
    try:
        with con:
            con.execute("INSERT INTO portal_settings VALUES('contacts',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                        (json.dumps(clean, ensure_ascii=False),))
    finally:
        con.close()

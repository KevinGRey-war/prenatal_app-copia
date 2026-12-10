"""Stage progress and actionable professional summaries from recorded attempts."""
from portal_store import ACTIVITIES


def latest_completed(events):
    """One finished result per session, stage and activity; retries stay in history."""
    latest = {}
    for event in sorted(events, key=lambda e: (e.get('finished_at') or e.get('started_at', ''), e['id'])):
        if event['status'] == 'completed':
            latest[(event['participant'], event['stage'], event['activity'])] = event
    return list(latest.values())


def stage_progress(events, stage, participant):
    scoped = [e for e in events if e['stage'] == stage and e['participant'] == participant]
    completed = {e['activity']: e for e in latest_completed(scoped)}
    return {key: dict(result=completed.get(key),
                     started=any(e['activity'] == key and e['status'] == 'started' for e in scoped))
            for key in ACTIVITIES}


def reinforcement_rows(events):
    """Keep exact missed questions, corrections and examples, not inferred diagnoses."""
    rows = []
    for event in latest_completed(events):
        if event['activity'] == 'learn':
            continue
        for answer in event.get('answers', []):
            if not answer['correct']:
                rows.append(dict(participant=event['participant'], name=event['name'],
                                 stage=event['stage'], activity=event['activity'],
                                 question=answer['question'], selected=answer['selected'],
                                 answer=answer['answer'], feedback=answer['feedback'],
                                 example=answer.get('example', ''), source=answer.get('source', ''),
                                 attempt=event['id']))
    return rows

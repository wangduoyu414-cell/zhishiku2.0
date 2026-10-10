"""Analyse a single run. Unreviewed cards never count as useful responses.

Assessment JSON must bind to this timeline hash and exact card text hash. CLI
completion and observed desktop visibility are reported separately.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

TOPICS = [(5, '财务怎么用AI', r'财务'), (13, '有点乱、想裁人', r'裁|乱'),
          (18, '财务资料不方便给看', r'不方便|能给你看|多重要'),
          (22, '我给你什么东西合适', r'什么东西合适|给你什么'),
          (25, '小李拉群', r'小李|拉个群|拉群'), (28, '行政能帮什么', r'行政'),
          (32, '哪些部门能用AI', r'哪些部门|别的环节|50|五十'), (35, '先这样吧', r'先这样|先回去')]

def jsonl(path):
    return [json.loads(s) for s in path.read_text(encoding='utf-8').splitlines() if s.strip()]

def extract_cards(events):
    cards = []
    for e in events:
        item = e.get('event', {}).get('item') or {}
        if e.get('event', {}).get('type') != 'item.completed' or item.get('type') != 'agent_message':
            continue
        text = item.get('text', '')
        match = re.search(r'卡片\s*[｜|]\s*已读到\s*revision\s*(\d+)', text)
        cards.append({'index': len(cards)+1, 't': e['t'], 'text': text,
                      'revision': int(match.group(1)) if match else None,
                      'sha256': hashlib.sha256(text.encode()).hexdigest()})
    return cards

def assess_response(topic, cards, review):
    result = dict(topic, status='unreviewed', generated_latency_s=None, displayed_latency_s=None)
    if not review:
        return result
    result.update(reviewer=review.get('reviewer'), reason=review.get('reason'))
    if review.get('useful') is False:
        result['status'] = 'not_useful'
        return result
    card = next((c for c in cards if c['sha256'] == review.get('card_sha256')), None)
    valid = (review.get('useful') is True and review.get('input_verified') is True
             and review.get('reviewer') and review.get('reason') and card
             and topic.get('revision') is not None and topic.get('readable_at') is not None
             and review.get('topic_revision') == topic['revision']
             and card.get('revision') is not None and card['revision'] >= topic['revision']
             and card['t'] >= topic['readable_at'])
    if not valid:
        result['status'] = 'invalid_assessment'
        return result
    result.update(status='reviewed_useful', card_index=card['index'], card_sha256=card['sha256'],
                  generated_latency_s=round(card['t']-topic['readable_at'], 3))
    shown = review.get('displayed_at')
    if isinstance(shown, (int,float)) and shown >= card['t'] and review.get('display_evidence'):
        result.update(displayed_latency_s=round(shown-topic['readable_at'],3),
                      display_evidence=review['display_evidence'], observation_error_s=review.get('observation_error_s'))
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run', type=Path, required=True)
    p.add_argument('--timing', type=Path, required=True)
    p.add_argument('--assessments', type=Path)
    args = p.parse_args()
    timeline_path = args.run/'timeline.jsonl'
    timeline = jsonl(timeline_path)
    starts = [e for e in timeline if e['type']=='audio_start']
    if len(starts)!=1:
        raise ValueError('Select one run containing exactly one audio start')
    started = starts[0]['t']
    timing = {u['number']:u for u in json.loads(args.timing.read_text())['utterances']}
    segments = [dict(s, observed_at=e['t']) for e in timeline if e['type']=='delta' for s in e['segments']]
    topics = []
    for number,label,pattern in TOPICS:
        spoken = started+timing[number]['playback_end_seconds']
        seg = next((s for s in segments if re.search(pattern,s.get('text','')) and s['observed_at']>=spoken-5),None)
        topics.append({'topic':label,'spoken_at':spoken,'readable_at':seg['observed_at'] if seg else None,
                       'revision':seg.get('revision_seq') if seg else None,
                       'input_mapping':'candidate_needs_review' if seg else 'not_found'})
    reviews = json.loads(args.assessments.read_text()) if args.assessments else {}
    fingerprint = hashlib.sha256(timeline_path.read_bytes()).hexdigest()
    if reviews and reviews.get('timeline_sha256')!=fingerprint:
        raise ValueError('Assessment belongs to another recording/run')
    summary = {'audio_start':started,'timeline_sha256':fingerprint,
               'run_failed':any(e['type'] in ('source_error','run_failed') for e in timeline),'agents':{}}
    for path in sorted(args.run.glob('events_*.jsonl')):
        effort = path.stem.removeprefix('events_')
        cards = extract_cards(jsonl(path))
        rows = [assess_response(t,cards,reviews.get('agents',{}).get(effort,{}).get(t['topic'])) for t in topics]
        summary['agents'][effort] = {'cards':cards,'topics':rows}
    dest = args.run/'live_summary.json'
    dest.write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'path':str(dest),'run_failed':summary['run_failed'],
                      'statuses':{k:[r['status'] for r in v['topics']] for k,v in summary['agents'].items()}},ensure_ascii=False))

if __name__=='__main__':
    main()

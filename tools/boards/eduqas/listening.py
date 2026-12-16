"""Role checks for Eduqas language resources with misleading file names.

Reviewed against the Component 2 cover, reading folder, separate transcript
and recording announcements. Some -1a files combine both booklets. The
2020 recordings and the French 2021 file are indexed as Summer. Their first
listening tasks match the respective Autumn transcripts.
"""
import json
from pathlib import Path

BASE = 'https://pastpapers.download.wjec.co.uk/'
REVIEWED = json.loads(Path(__file__).with_name('reviewed-listening.json').read_text(encoding='utf-8'))
DUPLICATE = 'EDUQAS_A800QS_2021_SUMMER_2'


def review_listening(paper):
    pid = paper['paper_id']
    if pid == DUPLICATE:
        if paper.get('full_paper_pdf_url') not in (None, BASE + REVIEWED['EDUQAS_A800QS_2021_AUTUMN_2']['audio']):
            raise ValueError(f'Check the new source for {pid} before changing the 2021 alias')
        paper.update(historical_only=True, replaced_by='EDUQAS_A800QS_2021_AUTUMN_2',
                     assessment_note='This recording belongs to the Autumn 2021 paper. Any previous scores stay here.')
        paper.pop('full_paper_pdf_url', None)
        paper.pop('assessment_resources', None)
        return
    row = REVIEWED.get(pid)
    if not row:
        return
    if (pid != f"EDUQAS_{paper['spec_code']}_{paper['year']}_{paper['series'].upper()}_2"
            or paper['paper_code'] != '2' or not paper['resources_only']):
        raise ValueError(f'Review the assessment structure for {pid}')
    paper['full_paper_pdf_url'] = question = BASE + row['question']
    paper['full_mark_scheme_pdf_url'] = BASE + row['scheme']
    folder = row['reading']
    combined = isinstance(folder, int)
    materials = [{
        'kind': 'reading_insert',
        'label': f'Reading folder (page {folder} of the question paper)' if combined else 'Reading folder (PDF)',
        'url': f'{question}#page={folder}' if combined else BASE + folder,
    }]
    if 'audio' in row:
        materials.append({'kind': 'listening_audio', 'label': 'Listening recording (MP3)', 'url': BASE + row['audio']})
        note = 'Use the recording for Section A and the reading folder for Section B.'
    else:
        note = ('The listening recording is unavailable here. You can still practise reading and translation '
                'with the question paper and reading folder.')
    if 'transcript' in row:
        materials.append({'kind': 'listening_transcript', 'label': 'Listening transcript (PDF)',
                          'url': BASE + row['transcript']})
    paper.update(assessment_resources=materials, assessment_note=note)

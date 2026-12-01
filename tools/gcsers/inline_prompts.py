#!/usr/bin/env python3
"""Insert source-faithful prompt text in RS packs, retaining official PDF links.

Fetch the official QP PDFs to INPUT/SERIES-COMPONENT.pdf using the URLs in
source-discovery.json. Every file is checked against source-audit SHA-256 before
text is extracted. Run after the relevant source-linked pack builders.
"""
import hashlib, html, json, re, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
INPUT=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/tmp/rs-inline')
audit=json.loads((ROOT/'data/imports/gcsers/source-audit.json').read_text())

def inline_prompt(raw, options):
    raw=re.sub(r'\s{2,}box\s*$', '', raw, flags=re.M).replace('\uf0b7','•')
    lines=[line.strip() for line in raw.splitlines() if line.strip()]
    paragraphs=[]; current=[]; bullets=[]
    def flush():
        if current: paragraphs.append('<p>'+html.escape(' '.join(current))+'</p>'); current.clear()
    def flush_bullets():
        if bullets: paragraphs.append('<ul>'+''.join('<li>'+html.escape(' '.join(x))+'</li>' for x in bullets)+'</ul>'); bullets.clear()
    for line in lines:
        if line.startswith('•'):
            flush(); bullets.append([line[1:].strip()]); continue
        if bullets:
            bullets[-1].append(line); continue
        if line.startswith(('Evaluate this statement.', 'In your answer', 'Refer to sacred writings', 'Put a tick')):
            flush()
        current.append(line)
    flush();flush_bullets()
    if options: paragraphs.append('<ul>'+''.join('<li>'+letter+'. '+html.escape(' '.join(option.split()))+'</li>' for letter,option in zip('ABCD',options))+'</ul>')
    return ''.join(paragraphs)

count=0
for path in sorted((ROOT/'data/packs/gcsers').glob('*.json')):
    pack=json.loads(path.read_text()); paper=pack['papers'][0]; comp=paper['paper_code']; year=paper['year']
    series=(('NOV' if paper['series']=='November' else 'JUN')+str(year)[-2:]) if year else paper['paper_id'].split('_')[2]
    source=INPUT/f'{series}-{comp}.pdf'; digest=hashlib.sha256(source.read_bytes()).hexdigest()
    assert digest==next(a['documents']['QP']['sha256'] for a in audit['pairs'] if a['series']==series and a['component']==comp),(series,comp)
    pages=subprocess.check_output(['pdftotext','-layout',str(source),'-']).decode().split('\f')
    for question in pack['questions']:
        group,part=map(int,question['part_label'].split('.')); page=pages[question['provenance']['source_page']-1]
        match=re.search(rf'(?m)^\s*0\s*{group}\s*\.\s*{part}\s+(.+)',page); assert match,(series,comp,group,part)
        section=match.group(1)+'\n'+page[match.end():]
        next_label=re.search(r'(?m)^\s*0\s*[1-6]\s*\.\s*[1-5]\s+',section)
        if next_label: section=section[:next_label.start()]
        mark=re.search(r'\[(\d+) marks?\]',section); assert mark,(series,comp,group,part)
        expected=question['marks']-question['provenance'].get('spag_marks_included',0)
        assert int(mark.group(1))==expected,(series,comp,group,part,mark.group(1),expected)
        raw=section[:mark.start()].strip(); options=[]
        if part==1:
            after_mark = section[mark.end():]
            choices=re.search(r'(?ms)^\s*A\s+(.*?)\n\s*B\s+(.*?)\n\s*C\s+(.*?)\n\s*D\s+([^\n]+)',after_mark); assert choices,(series,comp,group,part)
            instruction = ' '.join(after_mark[:choices.start()].split()).replace('\uf0fc', '✓')
            if instruction:
                assert instruction == 'Put a tick (✓) in the box next to the correct answer.', (series, comp, group, instruction)
                raw += '\n' + instruction
            # On the answer booklet the printed mark box is far to the right of D.
            # Keep numbers inside an option and remove only the separate margin column.
            options = list(choices.groups())
            options[-1] = re.sub(r' {4,}1\s*$', '', options[-1])
            assert all(x.strip() for x in options)
        rendered=inline_prompt(raw,options)
        assert rendered and 'box</p>' not in rendered and '\uf0b7' not in rendered
        if part==5: assert 'Evaluate this statement.' in rendered and rendered.count('<li>')>=4,(series,comp,group)
        question['content']['question_html']=rendered
        question['provenance']['prompt_extraction']='pdftotext-layout; SHA-256 verified; source page and printed mark checked'
        count+=1
    path.write_text(json.dumps(pack,ensure_ascii=False,indent=2)+'\n')
print(f'Updated {count} question prompts')

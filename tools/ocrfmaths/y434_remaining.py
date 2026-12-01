"""Source-reviewed crop coordinates and report text for 2019 Y434 Q2 and Q4–6."""
from pathlib import Path
from PIL import Image

def add_questions(questions, crop, root, paper_id, subject_id, entry):
    # Each region is in PDF points. Separate intros retain information between
    # parts; dependencies preserve follow-through working from an earlier part.
    contexts={
      '2':crop('question_paper',4,(45,56,553,386),'Q02_context.png'),
      '4':crop('question_paper',6,(45,56,553,407),'Q04_context.png'),
      '5':crop('question_paper',7,(45,55,553,447),'Q05_context.png'),
      '6':crop('question_paper',8,(45,55,553,286),'Q06_context.png')}
    spreadsheet2=crop('question_paper',4,(45,432,553,740),'Q02_spreadsheet.png')
    formula5=crop('question_paper',7,(45,667,553,709),'Q05_formula.png')
    # The full second question spans two pages; no page footer is included.
    fulls={
      '4':crop('question_paper',6,(45,56,553,757),'Q04_full.png'),
      '5':crop('question_paper',7,(45,55,553,789),'Q05_full.png'),
      '6':crop('question_paper',8,(45,55,553,365),'Q06_full.png')}
    a=crop('question_paper',4,(45,56,553,782),'Q02_full_a.png')
    b=crop('question_paper',5,(45,55,553,253),'Q02_full_b.png')
    fulls['2']=combine(root,[a,b],paper_id,'Q02_full.png')
    # part, marks, question page/band, scheme page/band, topic, intro names,
    # earlier assessed parts needed for follow-through
    rows={
      '2':[
        ('a',1,4,(390,428),6,(337,373),'Ne1',[],[]),
        ('b',1,4,(745,783),6,(373,415),'Ne2',['spreadsheet2'],[]),
        ('c',1,5,(55,79),6,(415,458),'NQ1',['spreadsheet2'],[]),
        ('d',2,5,(84,140),7,(79,184),'NQ1',['spreadsheet2'],[]),
        ('e',1,5,(145,211),7,(184,250),'Ne3',[],[]),
        ('f',2,5,(215,253),7,(250,355),'Ne3',[],[])],
      '4':[
        ('a',2,6,(411,435),9,(165,247),'Ne2',[],[]),
        ('b',3,6,(439,518),9,(247,449),'Ne2',[],[]),
        ('c',2,6,(523,561),10,(78,285),'Ne2',['4b'],['b']),
        ('d',1,6,(565,592),10,(285,328),'Ne2',['4b'],['b']),
        ('e',1,6,(593,631),10,(328,391),'Ne1',['4b','4d'],['b','d']),
        ('f',2,6,(635,714),10,(391,532),'Ne2',[],[]),
        ('g',2,6,(719,757),11,(79,291),'Ne2',['4f'],['f'])],
      '5':[
        ('a',2,7,(450,517),11,(291,355),'NQ1',[],[]),
        ('b',2,7,(518,556),11,(355,450),'NU7',[],[]),
        ('c',1,7,(559,583),11,(450,493),'NQ1',[],[]),
        ('d',2,7,(586,623),12,(79,184),'NU7',[],[]),
        ('e',2,7,(626,664),12,(184,298),'Nc1',[],[]),
        ('f',1,7,(713,737),12,(298,378),'Nc1',['formula5'],[]),
        ('g',2,7,(740,789),12,(378,483),'NU5',['formula5'],[])],
      '6':[
        ('a',2,8,(291,314),13,(79,142),'Nc4',[],[]),
        ('b',8,8,(319,365),13,(142,433),'Nc4',[],[])]}
    intro_paths={'spreadsheet2':spreadsheet2,'formula5':formula5}
    # The answer table is provided in the question image for 6(b).
    table6=crop('answer_booklet',9,(60,155,550,400),'Q06_answer_table.png')
    created={}
    for number, units in rows.items():
      for i,(part,marks,pg,(lo,hi),spg,(slo,shi),topic,intros,deps) in enumerate(units,1):
        qid=f'{paper_id}_Q{int(number):02}_U{i:02}'
        prompt=crop('question_paper',pg,(45,lo,553,hi),f'Q{int(number):02}_U{i:02}.png')
        if number=='6' and part=='b': prompt=combine(root,[prompt,table6],paper_id,'Q06_U02_with_table.png')
        created[number+part]=prompt
        context={'stem_image_url':contexts[number],'full_question_image_url':fulls[number]}
        if intros:
          context['intros']=[{'label':f'Required earlier material ({key})', 'image_url':intro_paths.get(key) or created[key]} for key in intros]
        q={'question_id':qid,'parent_question_id':f'{paper_id}_Q{int(number):02}', 'part_label':f'({part})',
          'source_type':'real_past_paper','is_sample':False,'paper_id':paper_id,'subject_id':subject_id,
          'board':'OCR','level':'A-Level','subject':'Further Mathematics','spec_code':'H645','qualification_code':'H645',
          'module_id':'Y434','component':'Y434','is_as':False,'subject_category':'STEM','year':2019,'series':'June',
          'question_number':number,'marks':marks,'estimated_minutes':max(1,round(marks*1.25)),'difficulty':'medium',
          'primary_spec_points':[f'OCR_FMATH_H645_Y434_{topic}'],'crossover_spec_points':[], 'include_in_custom_pool':True,
          'content':{'question_html':'','question_image_url':prompt,'mark_scheme_html':'',
            'mark_scheme_image_url':crop('mark_scheme',spg,(57,slo,784,shi),f'Q{int(number):02}_U{i:02}_scheme.png')},
          'context':context,'scheme_scope':'part','scheme_question_number':f'{number}({part})',
          'provenance':{'review_status':'model_reviewed','reviewer_type':'model',
            'question_source_sha256':entry['documents']['question_paper']['sha256'],
            'scheme_source_sha256':entry['documents']['mark_scheme']['sha256'],
            'question_source_url':entry['documents']['question_paper']['url'],
            'scheme_source_url':entry['documents']['mark_scheme']['url'],
            'source_regions':[{'page':pg,'bbox_points':[45,lo,553,hi]}],
            'part_scheme_regions':[{'page':spg,'bbox_points':[57,slo,784,shi]}], 'original_parts':[f'({part})']}}
        if number=='6' and part=='b': q['primary_spec_points'].extend(['OCR_FMATH_H645_Y434_Nc3','OCR_FMATH_H645_Y434_NU8'])
        if number=='5' and part=='g': q['primary_spec_points'].append('OCR_FMATH_H645_Y434_NU4')
        if number=='6' and part=='b':
          q['provenance']['answer_booklet_source_sha256']=entry['documents']['answer_booklet']['sha256']
          q['provenance']['answer_booklet_regions']=[{'page':9,'bbox_points':[60,155,550,400]}]
        if deps:
          q['depends_on_question_ids']=[f'{paper_id}_Q{int(number):02}_U{ord(x)-ord("a")+1:02}' for x in deps]
        questions.append(q)
    questions.sort(key=lambda q:(int(q['question_number']),q['part_label']))

def combine(root, paths, paper_id, filename):
    images=[Image.open(root/path).convert('RGB') for path in paths]
    out=Image.new('RGB',(max(im.width for im in images),sum(im.height for im in images)),'white')
    y=0
    for im in images:
      out.paste(im,(0,y));y+=im.height
    target=root/'assets/ocrfmaths'/paper_id/filename
    out.save(target)
    return str(target.relative_to(root))

def add_report_sections(report, report_pdf):
    """Copy OCR's exact prose under each printed heading, without inventing Q5(e)."""
    import re
    import fitz
    with fitz.open(report_pdf) as pdf:
      overview = [' '.join(b[4].split()) for b in sorted(pdf[3].get_text('blocks'), key=lambda b:b[1]) if 90 < b[1] < 380 and b[4].strip()]
      report['general'] = {'pages':[4], 'paras':[{'k':'p','t':t,'page':4} for t in overview]}
      existing={s['heading'] for s in report['sections']}
      current=None
      # Q4 heading occurs on page 10, commentary starts at the top of page 11.
      for pn in range(5,16):
        for block in sorted(pdf[pn-1].get_text('blocks'), key=lambda b:b[1]):
          if block[1] < 55 or block[1] > 810:
            continue
          text=' '.join(block[4].split())
          match=re.fullmatch(r'Question\s+(\d+)\s*(\([a-z]\))?',text)
          if match:
            number,part=match.groups(); part=part or ''
            heading=f'Question {number}{part}'
            if heading in existing:
              current=next(s for s in report['sections'] if s['heading']==heading)
            else:
              current={'id':'','heading':heading,'targets':[{'q':number,'part':part}], 'pages':[pn], 'paras':[], 'figures':[]}
              report['sections'].append(current); existing.add(heading)
            continue
          if text.startswith('Candidates who ') and current and current['heading'] not in ('Question 1','Question 3'):
            if pn not in current['pages']: current['pages'].append(pn)
            # PDF text loses the superscript on 2³ in the Q5(f) commentary.
            if current['heading']=='Question 5(f)': text=text.replace('included 23 and the denominator','included 2³ and the denominator')
            if current['heading']=='Question 6(b)': text=text.replace('values of S2n', 'values of S₂ₙ')
            current['paras'].append({'k':'p','t':text,'page':pn})
      # OCR comments on candidate exemplars on p15, with both assessed parts
      # targeted and the original report page available for the written responses.
      exemplar=[]
      for b in sorted(pdf[14].get_text('blocks'),key=lambda b:b[1]):
        text=' '.join(b[4].split())
        if text.startswith(('In part (a) of the above exemplar', 'In part (b) the calculations', 'In Exemplar 2', 'In part (b) one Simson')):
          exemplar.append({'k':'ex','t':text,'page':15})
      report['sections'].append({'id':'','heading':'Question 6 exemplars',
          'targets':[{'q':'6','part':'(a)'},{'q':'6','part':'(b)'}], 'pages':[14,15],
          'paras':exemplar,'figures':[{'kind':'candidate_response','page':14},{'kind':'candidate_response','page':15}]})
    report['sections'].sort(key=lambda s:(int(re.search(r'\d+',s['heading']).group()),
      re.search(r'\(([a-z])\)',s['heading']).group(1) if re.search(r'\(([a-z])\)',s['heading']) else '',s['heading']))
    for i,section in enumerate(report['sections'],1):section['id']=f's{i}'
    report['coverage_status']='integrated'

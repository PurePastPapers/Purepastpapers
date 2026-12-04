"""Exercise the paper aligner using invented fixtures with no exam content."""
import io
from pathlib import Path
from tempfile import TemporaryDirectory

import fitz
from PIL import Image

import aqa
from ocr import marking_tables, marks_for
from reports import report_data
from tools.boards.aqa.science_render import render


def text(page, at, value, *, bold=False):
    page.insert_text(at,value,fontname='hebo' if bold else 'helv',fontsize=11)


def write_pair(scratch):
    question = scratch / 'synthetic-question.pdf'
    scheme = scratch / 'synthetic-scheme.pdf'
    with fitz.open() as pdf:
        text(pdf.new_page(),(54,110),'Synthetic test fixture')
        page = pdf.new_page()
        text(page,(53,90),'02',bold=True)
        text(page,(115,90),'Item A: The sample kiosk',bold=True)
        text(page,(115,116),'Table 1: Invented delivery figures')
        page.draw_rect(fitz.Rect(115,135,355,196))
        page.draw_line((115,165),(355,165))
        page.draw_line((235,135),(235,196))
        text(page,(132,157),'Morning')
        text(page,(250,157),'Afternoon')
        text(page,(132,187),'8')
        text(page,(250,187),'10')
        text(page,(53,260),'02.1',bold=True)
        text(page,(115,260),'Calculate the total deliveries in Table 1.')
        text(page,(480,285),'[2 marks]',bold=True)
        text(page,(53,370),'02.2',bold=True)
        text(page,(115,370),'Use your answer to Question 2.1 to find the mean.')
        text(page,(480,395),'[1 mark]',bold=True)
        text(page,(200,570),'END OF QUESTIONS',bold=True)
        pdf.save(question)
    with fitz.open() as pdf:
        text(pdf.new_page(),(54,110),'Synthetic marking fixture')
        page = pdf.new_page()
        text(page,(60,95),'2.1',bold=True)
        text(page,(100,95),'Calculate the total deliveries in Table 1.')
        text(page,(480,125),'[2 marks]',bold=True)
        text(page,(45,158),'One mark for adding the correct two numbers.')
        text(page,(45,185),'One mark for a total of 18.')
        text(page,(60,240),'2.2',bold=True)
        text(page,(100,240),'Use your answer to Question 2.1 to find the mean.')
        text(page,(480,270),'[1 mark]',bold=True)
        text(page,(45,302),'One mark for 9, or equivalent from their total.')
        pdf.save(scheme)
    return question,scheme


def ocr_fixtures(scratch):
    scheme = scratch/'synthetic-ocr-scheme.pdf'
    report = scratch/'synthetic-ocr-report.pdf'
    with fitz.open() as pdf:
        text(pdf.new_page(),(54,94),'Synthetic OCR layout fixture')
        page = pdf.new_page(width=842,height=595)
        columns = [42,70,103,437,535,801]
        rows = [68,94,149,204]
        for x in columns+[590,650,715]:
            page.draw_line((x,rows[0]),(x,rows[-1]))
        for y in rows:
            page.draw_line((columns[0],y),(columns[-1],y))
        for x,label in [(48,'Question'),(184,'Answer'),(472,'Mark'),(558,'Guidance')]:
            text(page,(x,85),label,bold=True)
        for y,label,cap in [(115,'(a)','4 [2+2]'),(171,'(b)','2 [1+1]')]:
            text(page,(50,y),'4')
            text(page,(75,y),label)
            text(page,(120,y),'Synthetic marking evidence')
            text(page,(474,y),cap)
        pdf.save(scheme)
    units = [{'label':'4(a)','parent':'4','marks':4},{'label':'4(b)','parent':'4','marks':2}]
    matches, issues, discrepancies = marking_tables(scheme,{'cover_page':1},units)
    assert not issues and not discrepancies and sorted(matches)==['4(a)','4(b)'],issues
    assert all(row['basis']=='printed_ruled_mark_column' for row in matches.values())
    assert matches['4(a)']['marks']==4 and matches['4(b)']['marks']==2
    assert all(row['cap_page']==2 for row in matches.values())
    assert marks_for('4 [1+2]') is None
    assert marks_for('[2+2] 4')==4
    assert marks_for('1 x AO2 1 x AO3')==2
    assert marks_for('2 1xAO1 1xAO2')==2
    assert marks_for('4 1xAO1 2xAO2') is None

    with fitz.open() as pdf:
        text(pdf.new_page(),(54,94),'Synthetic report fixture')
        page = pdf.new_page()
        text(page,(56,82),'Contents')
        text(page,(56,110),'Question 4 (a) and (b) ..... 3')
        text(pdf.new_page(),(56,86),'Question 4 (a) and (b)*',bold=True)
        pdf.save(report)
    header = {'paper_id':'OCR_J203_SYNTHETIC','subject_id':'SYNTHETIC_SUBJECT'}
    source = {'cover_page':1,'sha256':'synthetic','url':'https://example.invalid/fixture.pdf'}
    sections = report_data(report,header,source,units)['sections']
    assert len(sections)==1 and sections[0]['pages']==[3]
    assert sections[0]['targets']==[{'q':'4','part':'4(a)'},{'q':'4','part':'4(b)'}]
    assert sections[0]['paras']==[]


def main():
    with TemporaryDirectory(prefix='ppp-gcse-applied-fixture-') as raw:
        qpaper,scheme = write_pair(Path(raw))
        paper_info = {'cover_page':1,'last_page':2}
        units, issues = aqa.extract_questions(qpaper,paper_info,'8132')
        assert not issues, issues
        assert [u['label'] for u in units]==['02.1','02.2']
        assert [u['marks'] for u in units]==[2,1]
        assert units[0]['case_regions'].keys()=={'A'}
        assert units[0]['context_regions']==units[1]['context_regions']
        assert not units[0]['dependencies']
        assert units[1]['dependencies']==['02.1']
        schemes = aqa.extract_schemes(scheme,paper_info,'8132',units)
        assert [schemes[u['label']]['marks'] for u in units]==[2,1]
        assert schemes['02.1']['regions'][-1]['bbox'][3] < schemes['02.2']['regions'][0]['bbox'][1]
        with fitz.open(qpaper) as qpdf, fitz.open(scheme) as spdf:
            for unit in units:
                for doc, regions in [(qpdf,unit['regions']),(qpdf,unit['context_regions']),
                                     (spdf,schemes[unit['label']]['regions'])]:
                    image = Image.open(io.BytesIO(render(doc,regions)))
                    assert image.format=='WEBP' and image.width>200 and image.convert('L').getextrema()[0]<100
        ocr_fixtures(Path(raw))
    print('Synthetic case and dependency crops, OCR ruled caps, and OCR shared report page links pass.')


if __name__ == '__main__':
    main()

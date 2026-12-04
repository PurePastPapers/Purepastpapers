"""Exercise the paper aligner using invented fixtures with no exam content."""
import io
from pathlib import Path
from tempfile import TemporaryDirectory

import fitz
from PIL import Image

import aqa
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
    print('Synthetic item, inline table, scored parts, earlier-answer dependency and exact marking crops pass.')


if __name__ == '__main__':
    main()

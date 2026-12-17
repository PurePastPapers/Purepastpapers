"""Render normalized official source regions without changing their content."""
import io

import fitz
from PIL import Image


def render(doc, regions, *, scale=1.65):
    pieces=[]
    for region in regions:
        page=doc[region['page']-1]
        w,h=page.rect.width,page.rect.height
        x0,y0,x1,y1=region['bbox']
        crop=fitz.Rect(x0*w,y0*h,x1*w,y1*h)
        pixels=page.get_pixmap(matrix=fitz.Matrix(scale,scale),clip=crop,alpha=False,colorspace=fitz.csRGB)
        image=Image.frombytes('RGB',(pixels.width,pixels.height),pixels.samples)
        if region.get('rotate_clockwise'):
            image=image.transpose(Image.Transpose.ROTATE_270)
        histogram=image.convert('L').histogram()
        if sum(histogram[:224]) < max(16,image.width*image.height//1800):
            raise ValueError(f"Blank region on p. {region['page']}")
        pieces.append(image)
    if not pieces:
        raise ValueError('Source crop has no regions')
    image=Image.new('RGB',(max(i.width for i in pieces),sum(i.height for i in pieces)+10*(len(pieces)-1)),'white')
    y=0
    for piece in pieces:
        image.paste(piece,(0,y))
        y+=piece.height+10
    output=io.BytesIO()
    image.save(output,format='WEBP',lossless=True,method=4)
    return output.getvalue()

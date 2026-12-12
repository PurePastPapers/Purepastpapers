"""Render and validate source-reviewed OCR question crops."""
import io


def render(pdf_path, regions, scale=1.6):
    import pypdfium2 as pdfium
    from PIL import Image
    doc = pdfium.PdfDocument(str(pdf_path))
    pieces = []
    for r in regions:
        im = doc[r['page'] - 1].render(scale=scale).to_pil().convert('L')
        l, t, rr, b = r['bbox']
        piece = im.crop((round(l * im.width), round(t * im.height), round(rr * im.width), round(b * im.height)))
        pieces.append((piece, r.get('align_right', False)))
    width = max(piece.width for piece, _ in pieces)
    height = sum(piece.height for piece, _ in pieces) + 12 * (len(pieces) - 1)
    canvas = Image.new('L', (width, height), 255)
    y = 0
    for piece, align_right in pieces:
        canvas.paste(piece, (width - piece.width if align_right else 0, y))
        y += piece.height + 12
    buf = io.BytesIO()
    canvas.save(buf, 'WEBP', lossless=True)
    return buf.getvalue()



def reviewed_prompt_regions(review, source_sha, marks, regions):
    if not review:
        return regions
    if (review['source_sha256'], review['marks'], review['original_regions']) != (source_sha, marks, regions):
        raise ValueError('answer space review does not match source document, tariff or original crop')
    return review['regions']


"""Apply checksum-bound crop recipes to published prompt images."""
import base64
import hashlib
import io
from pathlib import Path

from PIL import Image

SOURCE_REGION_GAP = 12


def asset_record(data):
    return {'sha256': hashlib.sha256(data).hexdigest(), 'base64': base64.b64encode(data).decode()}


def apply_answer_space_crop(asset, review):
    """Keep only the reviewed rows of the exact published prompt."""
    data = base64.b64decode(asset['base64'], validate=True)
    digest = hashlib.sha256(data).hexdigest()
    if digest != asset['sha256']:
        raise ValueError('Question asset digest does not match its bytes')
    if digest == review['result_sha256']:
        return asset
    if digest != review['original_sha256']:
        raise ValueError('Published question image changed since the answer-space review')
    with Image.open(io.BytesIO(data)) as source:
        image = source.convert('RGB')
    rows = review['rows']
    end = 0
    for top, bottom in rows:
        if not 0 <= end <= top < bottom <= image.height:
            raise ValueError('Invalid reviewed answer-space row bounds')
        end = bottom
    height = sum(bottom - top for top, bottom in rows) + SOURCE_REGION_GAP * (len(rows) - 1)
    if not 0 < height < image.height:
        raise ValueError('Reviewed answer-space rows must shorten the prompt')
    cropped = Image.new('RGB', (image.width, height), 'white')
    y = 0
    for top, bottom in rows:
        cropped.paste(image.crop((0, top, image.width, bottom)), (0, y))
        y += bottom - top + SOURCE_REGION_GAP
    output = io.BytesIO()
    cropped.save(output, format='WEBP', lossless=True)
    result = asset_record(output.getvalue())
    if result['sha256'] != review['result_sha256']:
        raise ValueError('Rendered question image differs from the reviewed replacement')
    return result


def apply_answer_space(assets, units, review):
    digest = review['question_source_sha256']
    for name, crop in review['questions'].items():
        unit = units[name]
        if unit['provenance']['question_source_sha256'] != digest or unit['marks'] != crop['marks']:
            raise ValueError(f"{unit['question_id']}: question source or tariff changed since review")
        provenance = unit['provenance']
        regions = crop['source_regions']
        page_pixels = crop['source_region_page_pixels']
        if provenance['source_regions'] not in (crop['original_source_regions'], regions):
            raise ValueError(f"{unit['question_id']}: source regions changed since answer-space review")
        earlier_rows = provenance.get('own_rows_from_full')
        if earlier_rows is not None and earlier_rows != crop.get('original_own_rows_from_full'):
            raise ValueError(f"{unit['question_id']}: reviewed full-question rows changed")
        if len(regions) != len(page_pixels) or len(regions) != len(crop['rows']):
            raise ValueError(f"{unit['question_id']}: crop fragments lack source geometry")
        asset = Path(unit['content']['question_image_url']).name
        result = apply_answer_space_crop(assets[asset], crop)
        widths = [round(r['bbox'][2] * w) - round(r['bbox'][0] * w) for r, (w, _) in zip(regions, page_pixels)]
        heights = [round(r['bbox'][3] * h) - round(r['bbox'][1] * h) for r, (_, h) in zip(regions, page_pixels)]
        expected = max(widths), sum(heights) + SOURCE_REGION_GAP * (len(regions) - 1)
        with Image.open(io.BytesIO(base64.b64decode(result['base64']))) as image:
            if image.size != expected:
                raise ValueError(f"{unit['question_id']}: image dimensions do not match reviewed source regions")
        assets[asset] = result
        provenance['source_regions'] = regions
        provenance['source_region_page_pixels'] = page_pixels
        provenance.pop('own_rows_from_full', None)

"""Apply checksum-bound crop recipes to published prompt images."""
import base64
import hashlib
import io
from pathlib import Path

from PIL import Image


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
    height = sum(bottom - top for top, bottom in rows)
    if not 0 < height < image.height:
        raise ValueError('Reviewed answer-space rows must shorten the prompt')
    cropped = Image.new('RGB', (image.width, height))
    y = 0
    for top, bottom in rows:
        cropped.paste(image.crop((0, top, image.width, bottom)), (0, y))
        y += bottom - top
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
        asset = Path(unit['content']['question_image_url']).name
        assets[asset] = apply_answer_space_crop(assets[asset], crop)

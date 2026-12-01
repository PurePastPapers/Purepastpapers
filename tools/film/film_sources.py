"""Locate the set-film instructions in the question-paper portion of an Eduqas PDF."""

import re

import fitz


def set_film_pages(filename, *, first_page=1, last_page=None, section_count):
    headings = re.compile(r"^Section\s+([A-D])\s*:", re.IGNORECASE | re.MULTILINE)
    pages = {}
    with fitz.open(filename) as document:
        for page_index in range(first_page - 1, last_page or len(document)):
            for section in headings.findall(document[page_index].get_text()):
                section_index = ord(section.upper()) - ord("A") + 1
                pages.setdefault(section_index, page_index + 1)
    if set(pages) != set(range(1, section_count + 1)):
        raise ValueError(f"{filename}: expected {section_count} question-paper sections, found {pages}")
    return pages


def set_film_resource(url, section, page):
    letter = chr(ord("A") + section - 1)
    return {
        "kind": "set_film_pdf",
        "url": f"{url}#page={page}",
        "label": f"Section {letter} set-film list and choice instructions (PDF page {page})",
    }

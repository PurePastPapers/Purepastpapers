"""Reviewed 1-based assessment grid and indicative-content PDF page boundaries."""

# Each row pairs the grid starts and indicative-content starts in printed question order.
# The 2020 Component 2 and 2017 Component 2 schemes mislabel the documentary 2(b)
# content as 3(a). The prompt, section, and content identify it as 2(b).
PAGES = {
    '2019_JUNE_C1': ([4, 6, 8, 10, 12, 14], [5, 7, 9, 11, 13, 15], 15),
    '2019_JUNE_C2': ([4, 6, 8, 10, 12, 14, 16, 18], [5, 7, 9, 11, 13, 15, 17, 19], 19),
    '2020_AUTUMN_C1': ([4, 6, 8, 10, 12, 14], [5, 7, 9, 11, 13, 15], 15),
    '2020_AUTUMN_C2': ([4, 6, 8, 10, 12, 14, 16, 18], [5, 7, 9, 11, 13, 15, 17, 19], 19),
    '2021_AUTUMN_C1': ([4, 6, 8, 10, 12, 14], [5, 7, 9, 11, 13, 15], 15),
    '2021_AUTUMN_C2': ([4, 6, 8, 10, 13, 15, 17, 19], [5, 7, 9, 12, 14, 16, 18, 20], 20),
    '2022_JUNE_C1': ([6, 10, 14, 18, 22, 26], [9, 13, 17, 21, 25, 29], 29),
    '2022_JUNE_C2': ([4, 8, 12, 16, 19, 22, 26, 30], [7, 11, 15, 18, 21, 25, 29, 32], 32),
    '2023_JUNE_C1': ([6, 10, 14, 18, 22, 26], [9, 13, 17, 21, 25, 29], 29),
    '2023_JUNE_C2': ([6, 10, 14, 18, 22, 26, 30, 34], [9, 13, 17, 21, 25, 29, 33, 37], 37),
    '2024_JUNE_C1': ([5, 9, 14, 18, 23, 27], [8, 12, 16, 21, 26, 30], 31),
    '2024_JUNE_C2': ([6, 10, 14, 18, 22, 26, 30, 34], [9, 13, 17, 21, 25, 29, 33, 37], 37),
    '2025_JUNE_C1': ([5, 10, 15, 19, 23, 27], [8, 13, 18, 22, 26, 30], 31),
    '2025_JUNE_C2': ([6, 10, 13, 16, 19, 22, 25, 28], [8, 12, 15, 18, 21, 24, 27, 30], 30),
    'SAM2017_C1': ([11, 13, 15, 17, 19, 21], [12, 14, 16, 18, 20, 22], 22),
    'SAM2017_C2': ([27, 29, 31, 33, 35, 37, 39, 41], [28, 30, 32, 34, 36, 38, 40, 42], 42),
    # The 1.2 heading falls at the bottom of PDF page 9; the text starts on 10.
    'SAM2023_C1': ([7, 9, 11, 13, 15, 17], [8, 10, 12, 14, 16, 18], 18),
    'SAM2023_C2': ([6, 8, 10, 12, 14, 16, 18, 20], [7, 9, 11, 13, 15, 17, 19, 21], 21),
}


def scheme_pdf_pages(paper_id, question_index):
    grids, indicative, last_page = PAGES[paper_id.removeprefix('EDUQAS_A670QS_')]
    return {
        'grid': grids[question_index],
        'indicative': indicative[question_index],
        'end': grids[question_index + 1] - 1 if question_index + 1 < len(grids) else last_page,
    }

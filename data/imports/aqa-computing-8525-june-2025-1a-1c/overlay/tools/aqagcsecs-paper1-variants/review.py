"""Exact reviewed June 2025 paper-region and topic plan for 8525/1A and 8525/1C."""

# Regions contain the physical PDF page and point bounds. Stem regions may narrow the x bounds.
COMMON_STEMS = {'04': ((8, 62, 100),),
 '04_TEST_PLAN': ((10, 253, 524, 110, 540),),
 '05': ((14, 62, 266),),
 '06': ((16, 62, 168),),
 '07': ((20, 62, 294),),
 '08': ((22, 62, 410),),
 '10': ((26, 62, 340),),
 '10_EXAMPLES': ((26, 62, 340), (26, 342, 438, 110, 540))}

# Label, marks, baseline prompt, common scheme, stem, topic codes, difficulty, preview.
UNITS = (
    ('01.1', 1, ((2, 339, 506),), ((5, 83, 181),), '01', ('3.2.3',), 'easy', 'Identify an arithmetic operation in a {language} listing'),
    ('01.2', 1, ((2, 540, 725),), ((5, 189, 288),), '01', ('3.2.2',), 'easy', 'Recognise programming constructs in the listing'),
    ('01.3', 1, ((3, 63, 124),), ((5, 296, 446),), '01', ('3.2.4',), 'easy', 'Identify a relational operator in the listing'),
    ('01.4', 4, ((3, 141, 545),), ((6, 83, 540),), '01', ('3.1.1', '3.2.2'), 'medium', 'Trace variable values and output through a loop'),
    ('02.1', 3, ((4, 509, 637),), None, '02', ('3.2.2', '3.2.3'), 'medium', 'Complete the conditions and output in a {language} program'),
    ('02.2', 4, ((5, 62, 735),), None, None, ('3.2.7', '3.2.3'), 'medium', 'Read values, calculate a total and display it in {language}'),
    ('03', 8, ((6, 62, 738), (7, 61, 689)), None, None, ('3.2.2', '3.2.3', '3.2.7'), 'hard', 'Calculate a session price using selection'),
    ('04.1', 1, ((8, 102, 272),), ((13, 83, 181),), '04', ('3.2.11',), 'easy', 'Identify the purpose of validation'),
    ('04.2', 6, ((8, 280, 756), (9, 61, 689)), None, '04', ('3.2.11', '3.2.2', '3.2.8'), 'hard', 'Write a program that validates an input name'),
    ('04.3', 1, ((10, 62, 238),), ((16, 372, 471),), None, ('3.2.11',), 'easy', 'Recognise boundary test data'),
    ('04.4', 1, ((10, 253, 607),), ((16, 479, 584),), None, ('3.2.11',), 'easy', 'Choose a test value from a validation scenario'),
    ('04.5', 1, ((10, 617, 733),), ((16, 592, 782),), '04_TEST_PLAN', ('3.2.11',), 'easy', 'Identify the missing category of test data'),
    ('04.6', 3, ((12, 62, 474), (13, 75, 469)), ((17, 86, 758),), None, ('3.1.1', '3.2.8'), 'medium', 'Place pseudocode labels on a flowchart'),
    ('05.1', 1, ((14, 281, 441),), ((18, 83, 242),), '05', ('3.2.1',), 'easy', 'Explain the meaning of a data type'),
    ('05.2', 1, ((14, 461, 636),), ((18, 250, 436),), '05', ('3.2.1', '3.2.3'), 'easy', 'Explain why a calculation needs a numeric type'),
    ('05.3', 1, ((14, 658, 759),), None, '05', ('3.2.1',), 'easy', 'Choose a {language} type for fractional values'),
    ('05.4', 5, ((15, 62, 756),), None, '05', ('3.2.2', '3.2.7'), 'medium', 'Replace repeated input with a loop'),
    ('06.1', 3, ((16, 172, 433),), ((21, 290, 758),), '06', ('3.1.4',), 'medium', 'Trace the steps of a bubble sort'),
    ('06.2', 3, ((17, 61, 589),), ((22, 83, 751),), '06', ('3.1.4',), 'medium', 'Complete the merge steps in a sorting diagram'),
    ('06.3', 2, ((18, 62, 269),), ((23, 83, 408),), None, ('3.1.4', '3.1.2'), 'medium', 'Compare bubble sort and merge sort'),
    ('06.4', 2, ((18, 280, 459),), ((23, 416, 643),), None, ('3.1.3', '3.1.2'), 'medium', 'Explain binary search efficiency for a sorted array'),
    ('07.1', 1, ((20, 298, 408),), ((24, 83, 294),), '07', ('3.2.10', '3.2.3'), 'easy', 'Describe what a subroutine determines'),
    ('07.2', 2, ((20, 430, 610),), ((24, 302, 442),), '07', ('3.1.1', '3.2.10'), 'medium', "Trace a subroutine's two output values"),
    ('07.3', 1, ((20, 615, 706),), ((24, 450, 561),), '07', ('3.2.10', '3.1.1'), 'easy', 'Identify the value returned by a subroutine'),
    ('07.4', 1, ((21, 62, 126),), ((24, 568, 669),), '07', ('3.2.10',), 'easy', 'Identify a subroutine parameter'),
    ('07.5', 2, ((21, 141, 283),), ((25, 83, 279),), None, ('3.2.10',), 'medium', 'Recall two features of structured programming'),
    ('08.1', 5, ((22, 411, 742),), ((25, 286, 748),), '08', ('3.1.1', '3.2.5', '3.2.8'), 'hard', 'Trace a pseudocode algorithm that processes two strings'),
    ('08.2', 1, ((23, 62, 179),), ((26, 83, 286),), '08', ('3.2.8', '3.2.2'), 'easy', 'Explain an index bound in a string-processing loop'),
    ('09', 2, ((24, 62, 666), (25, 60, 277)), ((26, 294, 519),), None, ('3.1.1', '3.2.6'), 'medium', 'Determine which algorithms correctly total an array'),
    ('10.1', 1, ((26, 342, 602),), ((26, 527, 650),), '10', ('3.2.6',), 'easy', 'Create a record with supplied field values'),
    ('10.2', 1, ((26, 612, 681),), ((26, 658, 774),), '10_EXAMPLES', ('3.2.6',), 'easy', 'Access a named field of a record'),
    ('10.3', 6, ((27, 62, 732), (28, 61, 689)), None, None, ('3.2.6', '3.2.2', '3.2.4'), 'hard', 'Write a {language} program to find a minimum in an array'),
    ('11.1', 1, ((30, 496, 711),), ((29, 463, 563),), '11', ('3.1.1', '3.2.10'), 'easy', 'Trace the parameter value on the first call'),
    ('11.2', 1, ((31, 62, 277),), ((29, 571, 671),), '11', ('3.1.1', '3.2.8'), 'easy', 'Trace the string value at a specified line'),
    ('11.3', 1, ((31, 293, 505),), ((29, 679, 777),), '11', ('3.2.2', '3.1.1'), 'easy', 'Determine the number of loop iterations'),
    ('11.4', 1, ((31, 524, 738),), ((30, 83, 183),), '11', ('3.2.10', '3.1.1'), 'easy', 'Trace the return value of a string-processing subroutine'),
    ('11.5', 10, ((32, 62, 749), (33, 61, 740)), None, '11', ('3.2.10', '3.2.2', '3.2.8'), 'hard', 'Extend the starter code for a word-guessing game'),
)

STEM_OVERRIDES = {
    "1A": {"01": ((2, 97, 349),), "02": ((4, 62, 592),), "11": ((30, 62, 571),),
           "10_EXAMPLES": ((26, 62, 340), (26, 342, 451, 110, 540))},
    "1C": {"01": ((2, 97, 342),), "02": ((4, 62, 539),), "11": ((30, 62, 548),)},
}

PROMPT_OVERRIDES = {
    "1A": {
        "01.1": ((2, 356, 526),), "02.1": ((4, 592, 733),),
        "04.2": ((8, 286, 755), (9, 62, 637)),
        "05.1": ((14, 265, 433),), "05.2": ((14, 444, 633),), "05.3": ((14, 641, 746),),
        "10.1": ((26, 341, 615),), "10.2": ((26, 622, 695),),
        "11.1": ((31, 62, 276),), "11.2": ((31, 305, 521),),
        "11.3": ((32, 311, 520),), "11.4": ((32, 539, 749),),
        "11.5": ((34, 62, 751), (35, 62, 740)),
    },
    "1C": {
        "01.1": ((2, 342, 512),), "02.1": ((4, 563, 706),),
        "04.2": ((8, 286, 756), (9, 62, 612)),
        "04.4": ((10, 253, 602),), "04.5": ((10, 604, 720),),
        "05.1": ((14, 273, 442),), "05.2": ((14, 453, 641),), "05.3": ((14, 654, 758),),
        "11.1": ((30, 554, 755),), "11.2": ((31, 62, 273),),
        "11.3": ((31, 290, 499),), "11.4": ((31, 520, 736),),
        "11.5": ((32, 61, 751), (33, 75, 702)),
    },
}

# The eight language-specific rows retain the shared approval criteria and the exact
# language examples, including the declaration guidance applicable to both forms.
LANGUAGE_SCHEMES = {
    "1A": {
        "02.1": ((7, 83, 267), (7, 532, 593)),
        "02.2": ((8, 83, 609),),
        "03": ((10, 83, 731), (11, 81, 297)),
        "04.2": ((13, 189, 763), (14, 82, 251)),
        "05.3": ((18, 443, 569), (18, 685, 718)),
        "05.4": ((19, 83, 710), (20, 81, 273)),
        "10.3": ((27, 83, 638), (28, 81, 405)),
        "11.5": ((30, 190, 742), (31, 81, 612), (32, 81, 412)),
    },
    "1C": {
        "02.1": ((7, 83, 131), (7, 391, 593)),
        "02.2": ((8, 83, 449), (9, 81, 235)),
        "03": ((10, 83, 731), (12, 81, 490)),
        "04.2": ((13, 189, 763), (15, 205, 559), (16, 81, 357)),
        "05.3": ((18, 443, 495), (18, 609, 718)),
        "05.4": ((19, 83, 538), (20, 515, 682), (21, 81, 273)),
        "10.3": ((27, 83, 638), (29, 81, 432)),
        "11.5": ((30, 190, 742), (31, 81, 293), (34, 81, 734), (35, 81, 328)),
    },
}

# The exam discusses these units individually or recognisably within a paragraph.
# Units outside this map inherit the question-number heading, not a per-part claim.
REPORT_QUESTION_PAGES = (3, 4, 4, 4, 5, 5, 5, 6, 6, 6, 6)
REPORT_PARTS = {
    '01.1': (3, 436, 441, 'c77b366b8aeb5c937bfb12e5977de3de997ae29fbc14ec3e34dd15737e368bfd'),
    '01.3': (3, 454, 458, 'fb9b52b6f8406c1e4f8d4488f9e58ba992909a4dc05d8da480ca474c5f901d97'),
    '01.4': (4, 20, 25, '9064302a9486f7680af89b608c4b69d70dc26623f86247903003c59eb4b0559e'),
    '02.1': (4, 94, 99, '1539d6a58ab9a851819f3bf90a128a083eb0c20473bfd49a81bd019a0fb6fa35'),
    '02.2': (4, 146, 148, '25bd5b4c787bf2e8211e37a651b735dc01c101ef6c7ce5ec064da078020865e6'),
    '04.1': (4, 379, 383, '8ee45ac9e9292fde8eae4bfb5c33bde309f4f424b78e1d3d5e320ed1a9033728'),
    '04.2': (4, 465, 467, '85f6e3a166fb04d2810ec0b9d2fdf5800fd16ea198d2ca0daa08c9f414c0982c'),
    '04.3': (4, 412, 419, '42fcb88014ebfe1dd6365907216273cc0fa795552cd7aa90ddee375b4f4df89b'),
    '04.4': (4, 420, 428, 'ad7a34d3a30da999405731162a5e34f6a054ee203d13bcb2b1bc5b3da87deae0'),
    '04.5': (4, 455, 463, 'c0ddd7c80a3b49a88689e118da91a256f59963cbd02b4d9a776e95b776e8217f'),
    '04.6': (5, 14, 16, 'cec1de5a1f7c277693b921f81bbd70ce62fca2821a29d9d386f79a324f0e65a5'),
    '05.1': (5, 68, 74, 'ef5fb9cab45b47bc1a95fba2eea2e5f5b7afa8c39258e7ad46168dd629d09402'),
    '05.2': (5, 104, 110, '8af52259248ed33b39d1376790b907959bfbdd2f88335000d4a974229caba05d'),
    '05.3': (5, 145, 154, 'fa612f67462852bc7acfc6931557068e5ce90896673a4c99464ae884f9a193ba'),
    '05.4': (5, 176, 179, '355d1b8189980e1e3544710582c212435afc81495017a1c34e36e1ba1cc3e2bb'),
    '06.1': (5, 307, 312, '3423a168088bb03c4348f34909ce4c7c12ba15956378db03cbe368dc9673bfce'),
    '06.2': (5, 332, 338, '3db56a1886c02d1e9fa74faae23e721ff9609fc00a4eec30809b03d749549d40'),
    '06.3': (5, 350, 355, 'cd5b1389374b2e78098bc3084d73574371bf06287d00d654c551baae450ecd20'),
    '06.4': (5, 378, 384, 'a0e8aee588cf92d98e0b7a94097ae72010b93a3c03089618e2cd89bff1ecc22d'),
    '07.1': (5, 441, 444, 'ac6b7889d442841a810716ea216ac17683bcc7ffb12920da82c77bfad4311d91'),
    '07.2': (5, 450, 459, '7b893e9f60fbc81e10d4d7839b599e63b29248cd87a1b7045aaeb1cc2432b3b0'),
    '07.3': (5, 470, 474, 'a5ff9e3ae17b7d24c58b99336874874e7ac63cf85af2e34de5504c5241bb73c7'),
    '07.5': (5, 514, 520, '3872f74def34f70ed92b3798dbe255edc334e0d7bcb68dfe480e797e30e90e25'),
    '08.1': (6, 78, 86, '6f2128b0d7d563b8791ac8da82b41ea0f657e24990e57230136ac92cf17e19d3'),
    '08.2': (6, 99, 105, 'e8554395ad2d9e566d8c7dc765cedb4abf627712a294e6b5e0fb9354797fbcb1'),
    '10.2': (6, 205, 209, 'df64dce6ed59f9fab7cc25038a398944149592f79173ded457c0ce2cc2e4b511'),
    '10.3': (6, 219, 222, '565b2b0e77107663e5c700dfce46ca7ef293aab79a80028a845520248a935cb4'),
    '11.2': (6, 308, 314, '012cf6997c4afb0351008dc4e33f3efff0e69c54f0b6d76f0e60576d56fc84af'),
    '11.5': (6, 321, 325, '73d8dd74c061b83bc3a9a6f639be3a4986036129b8d43a5d0121ed6c416dbf39'),
}

# Every prompt is independent of the answers to earlier scored parts. Stems retain
# the shared printed code, examples and diagrams from the matching language paper.

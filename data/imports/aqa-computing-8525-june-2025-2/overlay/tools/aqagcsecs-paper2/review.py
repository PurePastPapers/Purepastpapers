"""Reviewed source coordinates for the common June 2025 AQA 8525/2 form.

Physical PDF page, top and bottom in points. Shared figures exclude adjacent
scored prompts and answer space. Topic codes use the 2022–2026 specification.
"""

STEMS = {
    "07": (6, 278, 385),
    "08_TWO_COLOURS": (8, 165, 409),
    "08_THREE_COLOURS": (9, 61, 300),
    "20": (24, 61, 690),
}

# Printed label, marks, question region, scheme region, stem, topic codes,
# difficulty, picker summary and first examiner report page.
ITEMS = (
    ("01.1", 1, (2, 98, 190), (5, 83, 168), None, ("3.3.3",), "easy", "Recall the size of a byte", 3),
    ("01.2", 1, (2, 202, 292), (5, 176, 262), None, ("3.3.1",), "easy", "Count the values represented by three bits", 3),
    ("01.3", 1, (2, 306, 490), (5, 270, 382), None, ("3.3.1",), "easy", "Identify the base of binary", 3),
    ("02.1", 2, (3, 62, 230), (5, 390, 550), None, ("3.3.2",), "medium", "Convert a hexadecimal value to decimal", 3),
    ("02.2", 2, (3, 242, 473), (5, 558, 670), None, ("3.3.4",), "medium", "Add three binary numbers", 4),
    ("03", 2, (4, 62, 305), (6, 83, 179), None, ("3.3.3",), "medium", "Compare byte quantities recorded in different units", 4),
    ("04", 2, (4, 323, 465), (6, 187, 361), None, ("3.4.1",), "easy", "Define software and hardware", 4),
    ("05", 2, (4, 478, 645), (6, 369, 619), None, ("3.4.3",), "easy", "Recall two functions of an operating system", 4),
    ("06.1", 2, (5, 62, 367), (7, 83, 428), None, ("3.4.4",), "medium", "Match compiler and assembler functions", 4),
    ("06.2", 2, (5, 380, 522), (7, 436, 674), None, ("3.4.4",), "medium", "Compare assembly language and machine code", 4),
    ("07.1", 1, (6, 62, 248), (8, 83, 192), None, ("3.3.5",), "easy", "Recognise a definition of character set", 4),
    ("07.2", 1, (6, 387, 479), (8, 200, 298), "07", ("3.3.5",), "easy", "Read an ASCII character value from Figure 1", 5),
    ("07.3", 1, (6, 492, 584), (8, 307, 392), "07", ("3.3.5",), "easy", "Find the next ASCII character value", 5),
    ("07.4", 2, (7, 62, 277), (8, 400, 523), None, ("3.3.5",), "medium", "Compare the ASCII and Unicode character sets", 5),
    ("08.1", 1, (8, 62, 155), (9, 83, 243), None, ("3.3.6",), "easy", "Define a pixel", 5),
    ("08.2", 1, (8, 415, 506), (9, 251, 335), "08_TWO_COLOURS", ("3.3.6",), "easy", "Read the number of pixels in a bitmap", 5),
    ("08.3", 1, (8, 520, 624), (9, 330, 414), "08_TWO_COLOURS", ("3.3.6",), "easy", "Determine the minimum colour depth", 5),
    ("08.4", 1, (9, 305, 583), (9, 423, 532), "08_THREE_COLOURS", ("3.3.6",), "medium", "Match a binary encoding to a row of a bitmap", 5),
    ("08.5", 2, (10, 62, 308), (9, 540, 689), None, ("3.3.6",), "medium", "Calculate the minimum bitmap file size", 5),
    ("09.1", 1, (12, 62, 155), (10, 83, 192), None, ("3.3.7",), "easy", "Define sampling rate", 6),
    ("09.2", 1, (12, 167, 261), (10, 200, 285), None, ("3.3.7",), "easy", "Define sample resolution", 6),
    ("09.3", 3, (12, 273, 547), (10, 293, 453), None, ("3.3.7", "3.3.3"), "medium", "Calculate the file size of sampled sound", 6),
    ("10.1", 1, (13, 62, 281), (11, 83, 167), None, ("3.4.2",), "easy", "Identify a logic gate from its truth table", 6),
    ("10.2", 1, (14, 62, 703), (11, 175, 285), None, ("3.4.2",), "medium", "Identify a change that corrects a logic circuit", 6),
    ("10.3", 4, (15, 62, 663), (11, 293, 637), None, ("3.4.2",), "hard", "Trace a logic circuit to fill a truth table", 6),
    ("10.4", 2, (16, 62, 382), (12, 83, 340), None, ("3.4.2",), "medium", "Write the Boolean expression for a logic circuit", 6),
    ("11.1", 4, (17, 62, 307), (13, 83, 282), None, ("3.4.5",), "medium", "Explain the use of main memory in the fetch-execute cycle", 7),
    ("11.2", 2, (17, 319, 487), (13, 290, 540), None, ("3.4.5",), "medium", "Distinguish RAM from secondary storage", 7),
    ("11.3", 2, (17, 501, 740), (13, 548, 670), None, ("3.4.5",), "easy", "Recognise facts about RAM and ROM", 7),
    ("12", 4, (18, 62, 307), (14, 83, 315), None, ("3.4.5",), "medium", "Describe advantages of cloud storage", 7),
    ("13", 2, (18, 321, 463), (14, 323, 561), None, ("3.4.5",), "medium", "Distinguish embedded and non-embedded systems", 7),
    ("14", 9, (19, 64, 732), (15, 83, 773), None, ("3.8", "3.6.3"), "hard", "Discuss the impact of a data breach and protective measures", 8),
    ("15", 2, (20, 64, 230), (16, 375, 540), None, ("3.6.2",), "medium", "Describe an external penetration test at a high level", 8),
    ("16.1", 1, (20, 248, 338), (17, 83, 193), None, ("3.5",), "easy", "Recall the purpose of FTP", 8),
    ("16.2", 1, (20, 356, 497), (17, 201, 365), None, ("3.5",), "easy", "Recall the purpose of HTTP", 8),
    ("17", 2, (20, 514, 681), (17, 373, 610), None, ("3.6.2.1",), "medium", "Describe phishing as a form of social engineering", 8),
    ("18.1", 1, (21, 64, 156), (18, 83, 205), None, ("3.6.3",), "easy", "Identify a biometric security measure", 8),
    ("18.2", 1, (21, 172, 285), (18, 212, 533), None, ("3.6.3",), "easy", "Explain a limitation of the selected biometric measure", 9),
    ("19.1", 3, (21, 292, 497), (19, 83, 336), None, ("3.5",), "medium", "Describe disadvantages of wireless networking", 9),
    ("19.2", 2, (21, 515, 710), (19, 343, 519), None, ("3.5",), "medium", "Recall advantages of fibre-optic network cabling", 9),
    ("20.1", 2, (22, 64, 205), (20, 83, 205), None, ("3.7.1",), "easy", "Define a relational database", 9),
    ("20.2", 2, (22, 223, 365), (20, 212, 374), None, ("3.7.1",), "easy", "Define a foreign key", 9),
    ("20.3", 1, (25, 64, 154), (20, 381, 493), "20", ("3.7.1",), "easy", "Identify the primary key in a provided table", 9),
    ("20.4", 6, (25, 170, 621), (21, 83, 780), "20", ("3.7.2", "3.7.1"), "hard", "Write an SQL query that joins, filters and sorts results", 10),
    ("20.5", 2, (26, 64, 326), (22, 83, 299), "20", ("3.7.2",), "medium", "Complete an SQL update statement", 10),
)

SCHEME_CONTINUATIONS = {"14": (16, 83, 368)}
PREREQUISITES = {"18.2": "18.1"}

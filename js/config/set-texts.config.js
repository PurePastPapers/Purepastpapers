// Set texts students choose between, per subject (Drama and English Literature).
//
// Each slot is one exam choice (for example "Section A play"). A student picks one option per
// slot, "a different text" (we have no questions on it), or leaves the slot undecided (every
// text in the slot is shown). Options match questions by spec point (`points`) or, for banks
// that tag the play only by route, by `route_titles`. Questions that match no option (unseen
// poetry, live theatre review, compulsory anthologies) are never hidden.
//
// `group` labels split old and current text lists inside a slot. `elsewhere` names texts the
// board offers that the bank has no questions on yet, so the window can say so.

export const SET_TEXTS = Object.freeze({
  EDUQAS_GCSE_DRAMA_C690QS: {
    slots: [
      {
        id: 'play',
        label: 'Component 3, Section A: your set play',
        options: [
          { id: 'macbeth', title: 'Macbeth', group: 'Exams from 2024', route_titles: ['Macbeth'] },
          { id: 'inspector', title: 'An Inspector Calls', group: 'Exams from 2024', route_titles: ['An Inspector Calls'] },
          { id: 'find-me', title: 'Find Me', group: 'Exams from 2024', route_titles: ['Find Me'] },
          { id: 'noughts', title: 'Noughts and Crosses', group: 'Exams from 2024', route_titles: ['Noughts and Crosses'] },
          { id: 'refugee-boy', title: 'Refugee Boy', group: 'Exams from 2024', route_titles: ['Refugee Boy'] },
          { id: 'i-love-you-mum', title: 'I Love You, Mum – I Promise I Won’t Die', group: 'Exams from 2024', route_titles: ['I Love You, Mum – I Promise I Won’t Die'] },
          { id: 'the-it', title: 'The IT', group: 'Exams from 2024', route_titles: ['The IT'] },
          { id: 'tempest', title: 'The Tempest', group: 'Exams 2018 to 2023', route_titles: ['The Tempest'] },
          { id: 'chalk-circle', title: 'The Caucasian Chalk Circle', group: 'Exams 2018 to 2023', route_titles: ['The Caucasian Chalk Circle'] },
          { id: 'hard-to-swallow', title: 'Hard to Swallow', group: 'Exams 2018 to 2023', route_titles: ['Hard to Swallow'] },
          { id: 'war-horse', title: 'War Horse', group: 'Exams 2018 to 2023', route_titles: ['War Horse'] },
          { id: 'dna', title: 'DNA', group: 'Exams 2018 to 2023', route_titles: ['DNA'] },
        ],
      },
    ],
  },
  EDUQAS_ALEVEL_DRAMA_A690QS: {
    slots: [
      {
        id: 'a',
        label: 'Component 3, Section A: your pre-1956 text',
        options: [
          { id: 'trojan-women', title: 'The Trojan Women', group: 'Exams up to 2026', points: ['EDUQAS_DRAMA_PRE1956_A.1'] },
          { id: 'as-you-like-it', title: 'As You Like It', group: 'Exams up to 2026', points: ['EDUQAS_DRAMA_PRE1956_A.2'] },
          { id: 'hedda-gabler', title: 'Hedda Gabler', group: 'Exams up to 2026', points: ['EDUQAS_DRAMA_PRE1956_A.3'] },
          { id: 'machinal', title: 'Machinal', group: 'Exams up to 2026', points: ['EDUQAS_DRAMA_PRE1956_A.4'] },
          { id: 'cat-hot-tin-roof', title: 'Cat on a Hot Tin Roof', group: 'Exams up to 2026', points: ['EDUQAS_DRAMA_PRE1956_A.5'] },
          { id: 'winters-tale', title: 'The Winter’s Tale', group: 'Exams from 2027', points: ['EDUQAS_DRAMA_2027_A.1'] },
          { id: 'rutherford', title: 'Rutherford and Son', group: 'Exams from 2027', points: ['EDUQAS_DRAMA_2027_A.2'] },
          { id: 'raisin', title: 'A Raisin in the Sun', group: 'Exams from 2027', points: ['EDUQAS_DRAMA_2027_A.3'] },
          { id: 'father-comes-home', title: 'Father Comes Home from the Wars', group: 'Exams from 2027', points: ['EDUQAS_DRAMA_2027_A.4'] },
          { id: 'home-im-darling', title: 'Home, I’m Darling', group: 'Exams from 2027', points: ['EDUQAS_DRAMA_2027_A.5'] },
          { id: 'company', title: 'Company', group: 'Exams from 2027', points: ['EDUQAS_DRAMA_2027_A.6'] },
        ],
      },
      {
        id: 'b',
        label: 'Component 3, Section B: your post-1956 text',
        options: [
          { id: 'saved', title: 'Saved', group: 'Exams up to 2026', points: ['EDUQAS_DRAMA_POST1956_B.1'] },
          { id: 'accidental-death', title: 'Accidental Death of an Anarchist', group: 'Exams up to 2026', points: ['EDUQAS_DRAMA_POST1956_B.2'] },
          { id: 'racing-demon', title: 'Racing Demon', group: 'Exams up to 2026', points: ['EDUQAS_DRAMA_POST1956_B.3'] },
          { id: 'love-and-information', title: 'Love and Information', group: 'Exams up to 2026', points: ['EDUQAS_DRAMA_POST1956_B.4'] },
          { id: 'chimerica', title: 'Chimerica', group: 'Exams up to 2026', points: ['EDUQAS_DRAMA_POST1956_B.5'] },
          { id: 'bacchae', title: 'The Bacchae', group: 'Exams from 2027', points: ['EDUQAS_DRAMA_2027_B.1'] },
          { id: 'blood-wedding', title: 'Blood Wedding', group: 'Exams from 2027', points: ['EDUQAS_DRAMA_2027_B.2'] },
          { id: 'arsonists', title: 'The Arsonists', group: 'Exams from 2027', points: ['EDUQAS_DRAMA_2027_B.3'] },
          { id: 'kings-horseman', title: 'Death and the King’s Horseman', group: 'Exams from 2027', points: ['EDUQAS_DRAMA_2027_B.4'] },
          { id: 'brief-encounter', title: 'Brief Encounter', group: 'Exams from 2027', points: ['EDUQAS_DRAMA_2027_B.5'] },
          { id: 'small-island', title: 'Small Island', group: 'Exams from 2027', points: ['EDUQAS_DRAMA_2027_B.6'] },
        ],
      },
      {
        id: 'c',
        label: 'Component 3, Section C: your closed-book text',
        options: [
          { id: 'curious-incident', title: 'The Curious Incident of the Dog in the Night-Time', group: 'Exams up to 2026', points: ['EDUQAS_DRAMA_EXTRACT_C.1'] },
          { id: 'book-of-dust', title: 'The Book of Dust – La Belle Sauvage', group: 'Exams from 2027', points: ['EDUQAS_DRAMA_2027_C.1'] },
        ],
      },
    ],
  },
  EDX_IGCSE_ENGLIT_4ET1: {
    "slots": [
      {
        "id": "prose",
        "label": "Paper 1, Section C: modern prose",
        "options": [
          {
            "id": "to-kill-a-mockingbird",
            "title": "To Kill a Mockingbird",
            "points": [
              "EDX_IGCSE_ENGLIT_M_1"
            ]
          },
          {
            "id": "of-mice-and-men",
            "title": "Of Mice and Men",
            "points": [
              "EDX_IGCSE_ENGLIT_M_2"
            ]
          },
          {
            "id": "the-whale-rider",
            "title": "The Whale Rider",
            "points": [
              "EDX_IGCSE_ENGLIT_M_3"
            ]
          },
          {
            "id": "the-joy-luck-club",
            "title": "The Joy Luck Club",
            "points": [
              "EDX_IGCSE_ENGLIT_M_4"
            ]
          },
          {
            "id": "things-fall-apart",
            "title": "Things Fall Apart",
            "points": [
              "EDX_IGCSE_ENGLIT_M_5"
            ]
          },
          {
            "id": "klara-and-the-sun",
            "title": "Klara and the Sun",
            "points": [
              "EDX_IGCSE_ENGLIT_M_6"
            ]
          },
          {
            "id": "western-lane",
            "title": "Western Lane",
            "points": [
              "EDX_IGCSE_ENGLIT_M_7"
            ]
          }
        ]
      },
      {
        "id": "drama",
        "label": "Paper 2, Section A: modern drama",
        "options": [
          {
            "id": "a-view-from-the-bridge",
            "title": "A View from the Bridge",
            "points": [
              "EDX_IGCSE_ENGLIT_D_1"
            ]
          },
          {
            "id": "an-inspector-calls",
            "title": "An Inspector Calls",
            "points": [
              "EDX_IGCSE_ENGLIT_D_2"
            ]
          },
          {
            "id": "the-curious-incident-of-the-dog-",
            "title": "The Curious Incident of the Dog in the Night-time",
            "points": [
              "EDX_IGCSE_ENGLIT_D_3"
            ]
          },
          {
            "id": "kindertransport",
            "title": "Kindertransport",
            "points": [
              "EDX_IGCSE_ENGLIT_D_4"
            ]
          },
          {
            "id": "death-and-the-king-s-horseman",
            "title": "Death and the King’s Horseman",
            "points": [
              "EDX_IGCSE_ENGLIT_D_5"
            ]
          }
        ]
      },
      {
        "id": "heritage",
        "label": "Paper 2, Section B: literary heritage text",
        "options": [
          {
            "id": "romeo-and-juliet",
            "title": "Romeo and Juliet",
            "points": [
              "EDX_IGCSE_ENGLIT_H_1"
            ]
          },
          {
            "id": "macbeth",
            "title": "Macbeth",
            "points": [
              "EDX_IGCSE_ENGLIT_H_2"
            ]
          },
          {
            "id": "the-merchant-of-venice",
            "title": "The Merchant of Venice",
            "points": [
              "EDX_IGCSE_ENGLIT_H_3"
            ]
          },
          {
            "id": "pride-and-prejudice",
            "title": "Pride and Prejudice",
            "points": [
              "EDX_IGCSE_ENGLIT_H_4"
            ]
          },
          {
            "id": "great-expectations",
            "title": "Great Expectations",
            "points": [
              "EDX_IGCSE_ENGLIT_H_5"
            ]
          },
          {
            "id": "the-scarlet-letter",
            "title": "The Scarlet Letter",
            "points": [
              "EDX_IGCSE_ENGLIT_H_6"
            ]
          }
        ]
      }
    ]
  },
  EDX_IGCSE_ENGLIT_4XET1: {
    "slots": [
      {
        "id": "prose",
        "label": "Unit 1, Section C: modern prose",
        "options": [
          {
            "id": "to-kill-a-mockingbird",
            "title": "To Kill a Mockingbird",
            "points": [
              "EDX_IGCSE_ENGLITMOD_M_1"
            ]
          },
          {
            "id": "of-mice-and-men",
            "title": "Of Mice and Men",
            "points": [
              "EDX_IGCSE_ENGLITMOD_M_2"
            ]
          },
          {
            "id": "the-whale-rider",
            "title": "The Whale Rider",
            "points": [
              "EDX_IGCSE_ENGLITMOD_M_3"
            ]
          },
          {
            "id": "the-joy-luck-club",
            "title": "The Joy Luck Club",
            "points": [
              "EDX_IGCSE_ENGLITMOD_M_4"
            ]
          },
          {
            "id": "things-fall-apart",
            "title": "Things Fall Apart",
            "points": [
              "EDX_IGCSE_ENGLITMOD_M_5"
            ]
          },
          {
            "id": "klara-and-the-sun",
            "title": "Klara and the Sun",
            "points": [
              "EDX_IGCSE_ENGLITMOD_M_6"
            ]
          },
          {
            "id": "western-lane",
            "title": "Western Lane",
            "points": [
              "EDX_IGCSE_ENGLITMOD_M_7"
            ]
          }
        ]
      },
      {
        "id": "drama",
        "label": "Unit 2, Section A: modern drama",
        "options": [
          {
            "id": "a-view-from-the-bridge",
            "title": "A View from the Bridge",
            "points": [
              "EDX_IGCSE_ENGLITMOD_D_1"
            ]
          },
          {
            "id": "an-inspector-calls",
            "title": "An Inspector Calls",
            "points": [
              "EDX_IGCSE_ENGLITMOD_D_2"
            ]
          },
          {
            "id": "the-curious-incident-of-the-dog-",
            "title": "The Curious Incident of the Dog in the Night-time",
            "points": [
              "EDX_IGCSE_ENGLITMOD_D_3"
            ]
          },
          {
            "id": "kindertransport",
            "title": "Kindertransport",
            "points": [
              "EDX_IGCSE_ENGLITMOD_D_4"
            ]
          },
          {
            "id": "death-and-the-king-s-horseman",
            "title": "Death and the King’s Horseman",
            "points": [
              "EDX_IGCSE_ENGLITMOD_D_5"
            ]
          }
        ]
      },
      {
        "id": "heritage",
        "label": "Unit 2, Section B: literary heritage text",
        "options": [
          {
            "id": "romeo-and-juliet",
            "title": "Romeo and Juliet",
            "points": [
              "EDX_IGCSE_ENGLITMOD_H_1"
            ]
          },
          {
            "id": "macbeth",
            "title": "Macbeth",
            "points": [
              "EDX_IGCSE_ENGLITMOD_H_2"
            ]
          },
          {
            "id": "the-merchant-of-venice",
            "title": "The Merchant of Venice",
            "points": [
              "EDX_IGCSE_ENGLITMOD_H_3"
            ]
          },
          {
            "id": "pride-and-prejudice",
            "title": "Pride and Prejudice",
            "points": [
              "EDX_IGCSE_ENGLITMOD_H_4"
            ]
          },
          {
            "id": "great-expectations",
            "title": "Great Expectations",
            "points": [
              "EDX_IGCSE_ENGLITMOD_H_5"
            ]
          },
          {
            "id": "the-scarlet-letter",
            "title": "The Scarlet Letter",
            "points": [
              "EDX_IGCSE_ENGLITMOD_H_6"
            ]
          }
        ]
      }
    ]
  },
  EDUQAS_GCSE_ENGLIT_C720QS: {
    slots: [
      {
        id: 'shakespeare',
        label: 'Component 1, Section A: Shakespeare',
        options: [{ id: 'macbeth', title: 'Macbeth', points: ['EDUQAS_GCSE_ENGLIT_SHAKES_A.2'] }],
        elsewhere: 'Romeo and Juliet, Othello, Much Ado About Nothing, Twelfth Night, The Merchant of Venice',
      },
      {
        id: 'post1914',
        label: 'Component 2, Section A: post-1914 prose or drama',
        options: [{ id: 'inspector', title: 'An Inspector Calls', points: ['EDUQAS_GCSE_ENGLIT_POST1914_A.1'] }],
        elsewhere: 'Lord of the Flies, Anita and Me, Boys Don’t Cry, The Woman in Black, Oranges are not the Only Fruit, The Curious Incident of the Dog in the Night-Time, Leave Taking, The History Boys, Blood Brothers',
      },
      {
        id: 'c19',
        label: 'Component 2, Section B: 19th-century prose',
        options: [{ id: 'christmas-carol', title: 'A Christmas Carol', points: ['EDUQAS_GCSE_ENGLIT_C19_B.1'] }],
        elsewhere: 'Silas Marner, The War of the Worlds, Pride and Prejudice, Jane Eyre, The Strange Case of Dr Jekyll and Mr Hyde',
      },
    ],
  },
  EDX_ALEVEL_ENGLIT_9ET0: {
    slots: [
      {
        id: 'shakespeare',
        label: 'Paper 1, Section A: Shakespeare',
        options: [{ id: 'othello', title: 'Othello', points: ['EDX_ENGLIT_SHAKES_A.1', 'EDX_ENGLIT_SHAKES_A.2'] }],
        elsewhere: 'Antony and Cleopatra, Hamlet, King Lear, A Midsummer Night’s Dream, Measure for Measure, The Taming of the Shrew, Twelfth Night',
      },
      {
        id: 'drama',
        label: 'Paper 1, Section B: other drama',
        options: [{ id: 'streetcar', title: 'A Streetcar Named Desire', points: ['EDX_ENGLIT_DRAMA_B.1'] }],
        elsewhere: 'Doctor Faustus, The Duchess of Malfi, The Importance of Being Earnest, The Rover, Les Blancs, Sweat, Waiting for Godot',
      },
      {
        id: 'prose',
        label: 'Paper 2: prose theme',
        options: [{ id: 'science-society', title: 'Science and Society: Frankenstein and The Handmaid’s Tale', points: ['EDX_ENGLIT_PROSE_P.1', 'EDX_ENGLIT_PROSE_P.2'] }],
        elsewhere: 'Childhood, Colonisation and its Aftermath, Crime and Detection, The Supernatural, Women and Society',
      },
      {
        id: 'poetry',
        label: 'Paper 3, Section B: poetry',
        options: [{ id: 'romantics', title: 'The Romantics', points: Array.from({ length: 19 }, (_, i) => `EDX_ENGLIT_POET_R.${i + 1}`) }],
        elsewhere: 'Medieval Poetic Drama, Chaucer, The Metaphysical Poets, Donne, Keats, The Victorians, Rossetti, Modernism, T S Eliot, The Movement, Larkin',
      },
    ],
  },
  // Option-based subjects (William, 1 Dec 2026). `pick` > 1 lets a student tick several.
  AQA_ALEVEL_SPAN_7692: {"slots": [{"id": "works", "label": "Paper 2: your two works (one text and one film, or two texts)", "pick": 2, "pick_words": "the two works you study", "options": [{"id": "casa-bernarda-alba", "title": "La casa de Bernarda Alba", "group": "Literary texts", "points": ["AQA_SPAN_WORK_CASA_BERNARDA_ALBA"]}, {"id": "cronica-muerte-anunciada", "title": "Crónica de una muerte anunciada", "group": "Literary texts", "points": ["AQA_SPAN_WORK_CRONICA_MUERTE_ANUNCIADA"]}, {"id": "agua-para-chocolate", "title": "Como agua para chocolate", "group": "Literary texts", "points": ["AQA_SPAN_WORK_AGUA_PARA_CHOCOLATE"]}, {"id": "requiem-campesino", "title": "Réquiem por un campesino español", "group": "Literary texts", "points": ["AQA_SPAN_WORK_REQUIEM_CAMPESINO"]}, {"id": "sombra-del-viento", "title": "La sombra del viento", "group": "Literary texts", "points": ["AQA_SPAN_WORK_SOMBRA_DEL_VIENTO"]}, {"id": "casa-de-los-espiritus", "title": "La casa de los espíritus", "group": "Literary texts", "points": ["AQA_SPAN_WORK_CASA_DE_LOS_ESPIRITUS"]}, {"id": "rimas", "title": "Rimas", "group": "Literary texts", "points": ["AQA_SPAN_WORK_RIMAS"]}, {"id": "bicicletas-para-el-verano", "title": "Las bicicletas son para el verano", "group": "Literary texts", "points": ["AQA_SPAN_WORK_BICICLETAS_PARA_EL_VERANO"]}, {"id": "otro-arbol-de-guernica", "title": "El otro árbol de Guernica", "group": "Literary texts", "points": ["AQA_SPAN_WORK_OTRO_ARBOL_DE_GUERNICA"]}, {"id": "coronel-no-tiene-quien-le-escriba", "title": "El coronel no tiene quien le escriba", "group": "Literary texts", "points": ["AQA_SPAN_WORK_CORONEL_NO_TIENE_QUIEN_LE_ESCRIBA"]}, {"id": "laberinto-del-fauno", "title": "El laberinto del fauno", "group": "Films", "points": ["AQA_SPAN_WORK_LABERINTO_DEL_FAUNO"]}, {"id": "ocho-apellidos-vascos", "title": "Ocho apellidos vascos", "group": "Films", "points": ["AQA_SPAN_WORK_OCHO_APELLIDOS_VASCOS"]}, {"id": "maria-llena-eres-de-gracia", "title": "María, llena eres de gracia", "group": "Films", "points": ["AQA_SPAN_WORK_MARIA_LLENA_ERES_DE_GRACIA"]}, {"id": "volver", "title": "Volver", "group": "Films", "points": ["AQA_SPAN_WORK_VOLVER"]}, {"id": "abel", "title": "Abel", "group": "Films", "points": ["AQA_SPAN_WORK_ABEL"]}, {"id": "las-13-rosas", "title": "Las 13 rosas", "group": "Films", "points": ["AQA_SPAN_WORK_LAS_13_ROSAS"]}]}]},
  AQA_ALEVEL_GEOG_7037: {"noun": "options", "slots": [{"id": "landscape", "label": "Paper 1, Section B: your landscape option", "options": [{"id": "hot-deserts", "title": "Hot desert systems and landscapes", "prefixes": ["AQA_GEOG_3.1.2."]}, {"id": "coasts", "title": "Coastal systems and landscapes", "prefixes": ["AQA_GEOG_3.1.3."]}, {"id": "glacial", "title": "Glacial systems and landscapes", "prefixes": ["AQA_GEOG_3.1.4."]}]}, {"id": "physical", "label": "Paper 1, Section C: your physical option", "options": [{"id": "hazards", "title": "Hazards", "prefixes": ["AQA_GEOG_3.1.5."]}, {"id": "ecosystems", "title": "Ecosystems under stress", "prefixes": ["AQA_GEOG_3.1.6."]}]}, {"id": "human", "label": "Paper 2, Section C: your human option", "options": [{"id": "urban", "title": "Contemporary urban environments", "prefixes": ["AQA_GEOG_3.2.3."]}, {"id": "population", "title": "Population and the environment", "prefixes": ["AQA_GEOG_3.2.4."]}, {"id": "resources", "title": "Resource security", "prefixes": ["AQA_GEOG_3.2.5."]}]}]},
  AQA_GCSE_GEOG_8035: {"noun": "options", "slots": [{"id": "living", "label": "Paper 1, Section B: hot deserts or cold environments", "options": [{"id": "hot-deserts", "title": "Hot deserts", "prefixes": ["AQA_GCSE_GEOG_LIVING_2.3."]}, {"id": "cold", "title": "Cold environments", "prefixes": ["AQA_GCSE_GEOG_LIVING_2.4."]}]}, {"id": "landscapes", "label": "Paper 1, Section C: your two UK landscapes", "pick": 2, "pick_words": "the two landscapes you study", "options": [{"id": "coasts", "title": "Coastal landscapes", "prefixes": ["AQA_GCSE_GEOG_UKLAND_3.2."]}, {"id": "rivers", "title": "River landscapes", "prefixes": ["AQA_GCSE_GEOG_UKLAND_3.3."]}, {"id": "glacial", "title": "Glacial landscapes", "prefixes": ["AQA_GCSE_GEOG_UKLAND_3.4."]}]}, {"id": "resource", "label": "Paper 2, Section C: food, water or energy", "options": [{"id": "food", "title": "Food", "prefixes": ["AQA_GCSE_GEOG_RES_6.2."]}, {"id": "water", "title": "Water", "prefixes": ["AQA_GCSE_GEOG_RES_6.3."]}, {"id": "energy", "title": "Energy", "prefixes": ["AQA_GCSE_GEOG_RES_6.4."]}]}]},
  AQA_ALEVEL_PSYCH_7182: {"noun": "options", "slots": [{"id": "b", "label": "Paper 3, Section B", "options": [{"id": "relationships", "title": "Relationships", "prefixes": ["AQA_PSYCH_4.3.2_"]}, {"id": "gender", "title": "Gender", "prefixes": ["AQA_PSYCH_4.3.3_"]}, {"id": "cogdev", "title": "Cognition and development", "prefixes": ["AQA_PSYCH_4.3.4_"]}]}, {"id": "c", "label": "Paper 3, Section C", "options": [{"id": "schizophrenia", "title": "Schizophrenia", "prefixes": ["AQA_PSYCH_4.3.5_"]}, {"id": "eating", "title": "Eating behaviour", "prefixes": ["AQA_PSYCH_4.3.6_"]}, {"id": "stress", "title": "Stress", "prefixes": ["AQA_PSYCH_4.3.7_"]}]}, {"id": "d", "label": "Paper 3, Section D", "options": [{"id": "aggression", "title": "Aggression", "prefixes": ["AQA_PSYCH_4.3.8_"]}, {"id": "forensic", "title": "Forensic psychology", "prefixes": ["AQA_PSYCH_4.3.9_"]}, {"id": "addiction", "title": "Addiction", "prefixes": ["AQA_PSYCH_4.3.10_"]}]}]},
  AQA_ALEVEL_SOC_7192: {"noun": "options", "slots": [{"id": "a", "label": "Paper 2, Section A", "options": [{"id": "culture", "title": "Culture and identity", "prefixes": ["AQA_SOC_4.2.1_"]}, {"id": "families", "title": "Families and households", "prefixes": ["AQA_SOC_4.2.2_"]}, {"id": "health", "title": "Health", "prefixes": ["AQA_SOC_4.2.3_"]}, {"id": "work", "title": "Work, poverty and welfare", "prefixes": ["AQA_SOC_4.2.4_"]}]}, {"id": "b", "label": "Paper 2, Section B", "options": [{"id": "beliefs", "title": "Beliefs in society", "prefixes": ["AQA_SOC_4.2.5_"]}, {"id": "globaldev", "title": "Global development", "prefixes": ["AQA_SOC_4.2.6_"]}, {"id": "media", "title": "The media", "prefixes": ["AQA_SOC_4.2.7_"]}, {"id": "strat", "title": "Stratification and differentiation", "prefixes": ["AQA_SOC_4.2.8_"]}]}]},
  AQA_GCSE_RS_8062: {"noun": "options", "slots": [{"id": "religions", "label": "Paper 1: your two religions", "pick": 2, "pick_words": "the two religions you study", "options": [{"id": "christianity", "title": "Christianity", "prefixes": ["AQA_GCSE_RS_CHR_"]}, {"id": "islam", "title": "Islam", "prefixes": ["AQA_GCSE_RS_ISL_"]}], "elsewhere": "Buddhism, Catholic Christianity, Hinduism, Judaism, Sikhism"}, {"id": "themes", "label": "Paper 2: your four themes", "pick": 4, "pick_words": "the four themes you study", "options": [{"id": "theme-a", "title": "Relationships and families", "points": ["AQA_GCSE_RS_THEMES_A"]}, {"id": "theme-b", "title": "Religion and life", "points": ["AQA_GCSE_RS_THEMES_B"]}, {"id": "theme-c", "title": "The existence of God and revelation", "points": ["AQA_GCSE_RS_THEMES_C"]}, {"id": "theme-d", "title": "Religion, peace and conflict", "points": ["AQA_GCSE_RS_THEMES_D"]}, {"id": "theme-e", "title": "Religion, crime and punishment", "points": ["AQA_GCSE_RS_THEMES_E"]}, {"id": "theme-f", "title": "Religion, human rights and social justice", "points": ["AQA_GCSE_RS_THEMES_F"]}]}]},
  AQA_ALEVEL_POL_7152: {"noun": "options", "slots": [{"id": "ideology", "label": "Paper 3: your other ideology", "options": [{"id": "nationalism", "title": "Nationalism", "points": ["AQA_POL_3.3.2.1"]}, {"id": "feminism", "title": "Feminism", "points": ["AQA_POL_3.3.2.2"]}, {"id": "multiculturalism", "title": "Multiculturalism", "points": ["AQA_POL_3.3.2.3"]}, {"id": "anarchism", "title": "Anarchism", "points": ["AQA_POL_3.3.2.4"]}, {"id": "ecologism", "title": "Ecologism", "points": ["AQA_POL_3.3.2.5"]}]}]},
  OCR_GCSE_HIST_J411: {"noun": "options", "slots": [{"id": "thematic", "label": "Paper 1: British thematic study", "options": [{"id": "crime", "title": "Crime and Punishment, c.1250 to present", "prefixes": ["OCR_GCSE_HIST_CRIME_"]}, {"id": "health", "title": "The People’s Health, c.1250 to present", "prefixes": ["OCR_GCSE_HIST_HEALTH_"]}, {"id": "migrants", "title": "Migrants to Britain, c.1250 to present", "prefixes": ["OCR_GCSE_HIST_MIGRANTS_"]}]}, {"id": "british-depth", "label": "Paper 1: British depth study", "options": [{"id": "norman", "title": "The Norman Conquest, 1065–1087", "prefixes": ["OCR_GCSE_HIST_NORMAN_"]}, {"id": "eliz", "title": "The Elizabethans, 1580–1603", "prefixes": ["OCR_GCSE_HIST_ELIZ_"]}, {"id": "peacewar", "title": "Britain in Peace and War, 1900–1918", "prefixes": ["OCR_GCSE_HIST_PEACEWAR_"]}]}, {"id": "period", "label": "Paper 3: world period study", "options": [{"id": "viking", "title": "Viking Expansion, c.750–c.1050", "prefixes": ["OCR_GCSE_HIST_VIKING_"]}, {"id": "mughal", "title": "The Mughal Empire, 1526–1707", "prefixes": ["OCR_GCSE_HIST_MUGHAL_"]}, {"id": "america", "title": "The Making of America, 1789–1900", "prefixes": ["OCR_GCSE_HIST_AMERICA_"]}]}, {"id": "world-depth", "label": "Paper 3: world depth study", "options": [{"id": "crusade", "title": "The First Crusade, c.1070–1100", "prefixes": ["OCR_GCSE_HIST_CRUSADE_"]}, {"id": "aztecs", "title": "Aztecs and the Spanish Conquest, 1519–1535", "prefixes": ["OCR_GCSE_HIST_AZTECS_"]}, {"id": "nazi", "title": "Living under Nazi Rule, 1933–1945", "prefixes": ["OCR_GCSE_HIST_NAZI_"]}]}]},
  EDX_IGCSE_HIST_4HI1: {"noun": "options", "slots": [{"id": "p1", "label": "Paper 1: your two depth studies", "options": [{"id": "d1", "title": "D1 The French Revolution, c1780–99", "prefixes": ["EDX_IGCSE_HIST_D1_"]}, {"id": "d2", "title": "D2 Development of a nation: unification of Italy, 1848–70", "prefixes": ["EDX_IGCSE_HIST_D2_"]}, {"id": "d3", "title": "D3 Germany: development of dictatorship, 1918–45", "prefixes": ["EDX_IGCSE_HIST_D3_"]}, {"id": "d4", "title": "D4 Colonial rule and the nationalist challenge in India, 1919–47", "prefixes": ["EDX_IGCSE_HIST_D4_"]}, {"id": "d5", "title": "D5 Dictatorship and conflict in the USSR, 1924–53", "prefixes": ["EDX_IGCSE_HIST_D5_"]}, {"id": "d6", "title": "D6 A world divided: superpower relations, 1943–72", "prefixes": ["EDX_IGCSE_HIST_D6_"]}, {"id": "d7", "title": "D7 A divided union: civil rights in the USA, 1945–74", "prefixes": ["EDX_IGCSE_HIST_D7_"]}, {"id": "d8", "title": "D8 South Africa: from union to the end of apartheid, 1948–94", "prefixes": ["EDX_IGCSE_HIST_D8_"]}], "pick": 2}, {"id": "p2a", "label": "Paper 2 Section A: historical investigation", "options": [{"id": "a1", "title": "A1 The origins and course of the First World War, 1905–18", "prefixes": ["EDX_IGCSE_HIST_A1_"]}, {"id": "a2", "title": "A2 Russia and the Soviet Union, 1905–24", "prefixes": ["EDX_IGCSE_HIST_A2_"]}, {"id": "a3", "title": "A3 The USA, 1918–41", "prefixes": ["EDX_IGCSE_HIST_A3_"]}, {"id": "a4", "title": "A4 The Vietnam Conflict, 1945–75", "prefixes": ["EDX_IGCSE_HIST_A4_"]}, {"id": "a5", "title": "A5 East Germany, 1958–90", "prefixes": ["EDX_IGCSE_HIST_A5_"]}]}, {"id": "p2b", "label": "Paper 2 Section B: breadth study in change", "options": [{"id": "b1", "title": "B1 America: from new nation to divided union, 1783–1877", "prefixes": ["EDX_IGCSE_HIST_B1_"]}, {"id": "b2", "title": "B2 Changes in medicine, c1848–c1948", "prefixes": ["EDX_IGCSE_HIST_B2_"]}, {"id": "b3", "title": "B3 Japan in transformation, 1853–1945", "prefixes": ["EDX_IGCSE_HIST_B3_"]}, {"id": "b4", "title": "B4 China: conflict, crisis and change, 1900–89", "prefixes": ["EDX_IGCSE_HIST_B4_"]}, {"id": "b5", "title": "B5 The changing role of international organisations: the League and the UN, 1919–c2011", "prefixes": ["EDX_IGCSE_HIST_B5_"]}, {"id": "b6", "title": "B6 The changing nature of warfare and international conflict, 1919–2011", "prefixes": ["EDX_IGCSE_HIST_B6_"]}, {"id": "b7", "title": "B7 The Middle East: conflict, crisis and change, 1917–2012", "prefixes": ["EDX_IGCSE_HIST_B7_"]}, {"id": "b8", "title": "B8 Diversity, rights and equality in Britain, 1914–2010", "prefixes": ["EDX_IGCSE_HIST_B8_"]}]}]},
  EDX_ALEVEL_HIST_9HI0: {"noun": "options", "slots": [{"id": "p1", "label": "Paper 1: breadth study", "options": [{"id": "1a", "title": "1A: The crusades, c1095–1204", "prefixes": ["EDX_HIST_1A_"]}, {"id": "1b", "title": "1B: England, 1509–1603: authority, nation and religion", "prefixes": ["EDX_HIST_1B_"]}, {"id": "1c", "title": "1C: Britain, 1625–1701: conflict, revolution and settlement", "prefixes": ["EDX_HIST_1C_"]}, {"id": "1d", "title": "1D: Britain, c1785–c1870: democracy, protest and reform", "prefixes": ["EDX_HIST_1D_"]}, {"id": "1e", "title": "1E: Russia, 1917–91: from Lenin to Yeltsin", "prefixes": ["EDX_HIST_1E_"]}, {"id": "1f", "title": "1F: In search of the American Dream: the USA, c1917–96", "prefixes": ["EDX_HIST_1F_"]}, {"id": "1g", "title": "1G: Germany and West Germany, 1918–89", "prefixes": ["EDX_HIST_1G_"]}, {"id": "1h", "title": "1H: Britain transformed, 1918–97", "prefixes": ["EDX_HIST_1H_"]}]}, {"id": "p2", "label": "Paper 2: depth study", "options": [{"id": "2a1", "title": "2A.1: Anglo-Saxon England and the Anglo-Norman Kingdom, c1053–1106", "prefixes": ["EDX_HIST_2A1_"]}, {"id": "2a2", "title": "2A.2: England and the Angevin Empire in the reign of Henry II, 1154–89", "prefixes": ["EDX_HIST_2A2_"]}, {"id": "2b1", "title": "2B.1: Luther and the German Reformation, c1515–55", "prefixes": ["EDX_HIST_2B1_"]}, {"id": "2b2", "title": "2B.2: The Dutch Revolt, c1563–1609", "prefixes": ["EDX_HIST_2B2_"]}, {"id": "2c1", "title": "2C.1: France in revolution, 1774–99", "prefixes": ["EDX_HIST_2C1_"]}, {"id": "2c2", "title": "2C.2: Russia in revolution, 1894–1924", "prefixes": ["EDX_HIST_2C2_"]}, {"id": "2d1", "title": "2D.1: The unification of Italy, c1830–70", "prefixes": ["EDX_HIST_2D1_"]}, {"id": "2d2", "title": "2D.2: The unification of Germany, c1840–71", "prefixes": ["EDX_HIST_2D2_"]}, {"id": "2e1", "title": "2E.1: Mao’s China, 1949–76", "prefixes": ["EDX_HIST_2E1_"]}, {"id": "2e2", "title": "2E.2: The German Democratic Republic, 1949–90", "prefixes": ["EDX_HIST_2E2_"]}, {"id": "2f1", "title": "2F.1: India, c1914–48: the road to independence", "prefixes": ["EDX_HIST_2F1_"]}, {"id": "2f2", "title": "2F.2: South Africa, 1948–94: from apartheid state to ‘rainbow nation’", "prefixes": ["EDX_HIST_2F2_"]}, {"id": "2g1", "title": "2G.1: The rise and fall of fascism in Italy, c1911–46", "prefixes": ["EDX_HIST_2G1_"]}, {"id": "2g2", "title": "2G.2: Spain, 1930–78: republicanism, Francoism and the re-establishment of democracy", "prefixes": ["EDX_HIST_2G2_"]}, {"id": "2h1", "title": "2H.1: The USA, c1920–55: boom, bust and recovery", "prefixes": ["EDX_HIST_2H1_"]}, {"id": "2h2", "title": "2H.2: The USA, 1955–92: conformity and challenge", "prefixes": ["EDX_HIST_2H2_"]}]}, {"id": "p3", "label": "Paper 3: themes in breadth with aspects in depth", "options": [{"id": "30", "title": "30: Lancastrians, Yorkists and Henry VII, 1399–1509", "prefixes": ["EDX_HIST_30_"]}, {"id": "31", "title": "31: Rebellion and disorder under the Tudors, 1485–1603", "prefixes": ["EDX_HIST_31_"]}, {"id": "32", "title": "32: The Golden Age of Spain, 1474–1598", "prefixes": ["EDX_HIST_32_"]}, {"id": "33", "title": "33: The witch craze in Britain, Europe and North America, c1580–c1750", "prefixes": ["EDX_HIST_33_"]}, {"id": "341", "title": "34.1: Industrialisation and social change in Britain, 1759–1928: forging a new society", "prefixes": ["EDX_HIST_341_"]}, {"id": "342", "title": "34.2: Poverty, public health and the state in Britain, c1780–1939", "prefixes": ["EDX_HIST_342_"]}, {"id": "351", "title": "35.1: Britain: losing and gaining an empire, 1763–1914", "prefixes": ["EDX_HIST_351_"]}, {"id": "352", "title": "35.2: The British experience of warfare, c1790–1918", "prefixes": ["EDX_HIST_352_"]}, {"id": "361", "title": "36.1: Protest, agitation and parliamentary reform in Britain, c1780–1928", "prefixes": ["EDX_HIST_361_"]}, {"id": "362", "title": "36.2: Ireland and the Union, c1774–1923", "prefixes": ["EDX_HIST_362_"]}, {"id": "371", "title": "37.1: The changing nature of warfare, 1859–1991: perception and reality", "prefixes": ["EDX_HIST_371_"]}, {"id": "372", "title": "37.2: Germany, 1871–1990: united, divided and reunited", "prefixes": ["EDX_HIST_372_"]}, {"id": "381", "title": "38.1: The making of modern Russia, 1855–1991", "prefixes": ["EDX_HIST_381_"]}, {"id": "382", "title": "38.2: The making of modern China, 1860–1997", "prefixes": ["EDX_HIST_382_"]}, {"id": "391", "title": "39.1: Civil rights and race relations in the USA, 1850–2009", "prefixes": ["EDX_HIST_391_"]}, {"id": "392", "title": "39.2: Mass media and social change in Britain, 1882–2004", "prefixes": ["EDX_HIST_392_"]}]}]},
});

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
});

// Specification trees — GCSE humanities, languages, applied and creative subjects.
// Format documented in alevel-stem.mjs.

export default {
  AQA_GCSE_ENGLANG_8700: [
    { key: 'P1', title: 'Paper 1: Explorations in creative reading and writing', topics: [
      ['P1READ', 'A', 'Section A: Reading (one literature fiction text)', [
        'A.1|Question 1: identifying explicit information',
        'A.2|Question 2: analysing language',
        'A.3|Question 3: analysing structure',
        'A.4|Question 4: critical evaluation',
      ], { kind: 'skill' }],
      ['P1WRITE', 'B', 'Section B: Writing', [
        'B.1|Question 5: descriptive or narrative writing',
      ], { kind: 'skill' }],
    ] },
    { key: 'P2', title: "Paper 2: Writers' viewpoints and perspectives", topics: [
      ['P2READ', 'A', 'Section A: Reading (two linked non-fiction texts)', [
        'A.1|Question 1: identifying true statements',
        'A.2|Question 2: summarising differences or similarities',
        'A.3|Question 3: analysing language',
        "A.4|Question 4: comparing writers' viewpoints and methods",
      ], { kind: 'skill' }],
      ['P2WRITE', 'B', 'Section B: Writing', [
        'B.1|Question 5: writing to present a viewpoint',
      ], { kind: 'skill' }],
    ] },
  ],

  EDUQAS_GCSE_ENGLIT_C720QS: [
    { key: 'C1', title: 'Component 1: Shakespeare and Poetry', topics: [
      ['SHAKES', 'A', 'Section A: Shakespeare', [
        'A.1|Romeo and Juliet',
        'A.2|Macbeth',
        'A.3|Othello',
        'A.4|Much Ado About Nothing',
        'A.5|Henry V',
        'A.6|The Merchant of Venice',
      ], { kind: 'set_text' }],
      ['ANTH', 'B', 'Section B: Poetry from 1789 to the present day', [
        'B.1|Anthology poem: single poem response',
        'B.2|Anthology poems: comparison',
      ], { kind: 'skill' }],
    ] },
    { key: 'C2', title: 'Component 2: Post-1914 Prose/Drama, 19th Century Prose and Unseen Poetry', topics: [
      ['POST1914', 'A', 'Section A: Post-1914 prose/drama', [
        'A.1|An Inspector Calls',
        'A.2|Blood Brothers',
        'A.3|Lord of the Flies',
        'A.4|Never Let Me Go',
      ], { kind: 'set_text' }],
      ['C19', 'B', 'Section B: 19th century prose', [
        'B.1|A Christmas Carol',
        'B.2|The Strange Case of Dr Jekyll and Mr Hyde',
        'B.3|Jane Eyre',
        'B.4|Pride and Prejudice',
        'B.5|Silas Marner',
        'B.6|The War of the Worlds',
      ], { kind: 'set_text' }],
      ['UNSEEN', 'C', 'Section C: Unseen poetry', [
        'C.1|Unseen poem: single poem response',
        'C.2|Unseen poems: comparison',
      ], { kind: 'skill' }],
    ] },
  ],

  AQA_GCSE_GEOG_8035: [
    { key: 'P1', title: 'Paper 1: Living with the physical environment', topics: [
      ['HAZ', '3.1.1', 'The challenge of natural hazards', [
        '1.1|Natural hazards',
        '1.2|Tectonic hazards',
        '1.3|Weather hazards: tropical storms and UK extreme weather',
        '1.4|Climate change',
      ]],
      ['LIVING', '3.1.2', 'The living world', [
        '2.1|Ecosystems',
        '2.2|Tropical rainforests',
        '2.3|Hot deserts',
        '2.4|Cold environments',
      ]],
      ['UKLAND', '3.1.3', 'Physical landscapes in the UK', [
        '3.1|UK physical landscapes',
        '3.2|Coastal landscapes in the UK',
        '3.3|River landscapes in the UK',
        '3.4|Glacial landscapes in the UK',
      ]],
    ] },
    { key: 'P2', title: 'Paper 2: Challenges in the human environment', topics: [
      ['URBAN', '3.2.1', 'Urban issues and challenges', [
        '4.1|Global urbanisation and a city in an LIC or NEE',
        '4.2|Urban change in the UK',
        '4.3|Urban sustainability',
      ]],
      ['ECON', '3.2.2', 'The changing economic world', [
        '5.1|Global variations in economic development and quality of life',
        '5.2|Strategies for reducing the global development gap',
        '5.3|Rapid economic development in an LIC or NEE',
        '5.4|Economic futures in the UK',
      ]],
      ['RES', '3.2.3', 'The challenge of resource management', [
        '6.1|Resource management: food, water and energy in the UK',
        '6.2|Food',
        '6.3|Water',
        '6.4|Energy',
      ]],
    ] },
    { key: 'P3', title: 'Paper 3: Geographical applications', topics: [
      ['APP', '3.3', 'Geographical applications and skills', [
        '7.1|Issue evaluation',
        '7.2|Fieldwork',
        '7.3|Geographical skills: maps, graphs, numbers and statistics',
      ], { kind: 'skill' }],
    ] },
  ],

  OCR_GCSE_HIST_J411: [
    { key: 'P1', title: 'J411/14: British thematic study and British depth study', topics: [
      ['CRIME', '1', 'Crime and Punishment, c.1250 to present', [
        '1.1|Medieval Britain, c.1250–c.1500',
        '1.2|Early Modern Britain, c.1500–c.1750',
        '1.3|Industrial Britain, c.1750–c.1900',
        '1.4|Britain since c.1900',
      ]],
      ['NORMAN', '2', 'The Norman Conquest, 1065–1087', [
        '2.1|England on the eve of the conquest',
        '2.2|Invasion and victory',
        '2.3|Resistance and response',
        '2.4|Castles',
        '2.5|Conquest and control',
        '2.6|Interpretations of the Norman Conquest',
      ]],
    ] },
    { key: 'P2', title: 'J411/21: History Around Us', topics: [
      ['HAU', '3', 'History Around Us (your school\'s chosen site)', [
        '3.1|The physical features of the site as evidence about its past',
        '3.2|How the site fits into its wider historical context',
      ]],
    ] },
    { key: 'P3', title: 'J411/33: World period study and world depth study', topics: [
      ['VIKING', '4', 'Viking Expansion, c.750–c.1050', [
        '4.1|Homelands',
        '4.2|Volga Vikings',
        '4.3|Raiders and invaders',
        '4.4|Settlers',
        '4.5|Kings',
      ]],
      ['NAZI', '5', 'Living under Nazi Rule, 1933–1945', [
        '5.1|Dictatorship',
        '5.2|Control and opposition, 1933–1939',
        '5.3|Changing lives, 1933–1939',
        '5.4|Germany in war',
        '5.5|Occupation',
        '5.6|Interpretations of living under Nazi rule',
      ]],
    ] },
  ],

  AQA_GCSE_RS_8062: [
    { key: 'P1', title: 'Paper 1: The study of religions', topics: [
      ['CHR', '3.1.2', 'Christianity', [
        '1.1|Christianity: beliefs and teachings',
        '1.2|Christianity: practices',
      ]],
      ['ISL', '3.1.5', 'Islam', [
        '2.1|Islam: beliefs and teachings',
        '2.2|Islam: practices',
      ]],
    ] },
    { key: 'P2', title: 'Paper 2: Thematic studies', note: 'Four themes are studied', topics: [
      ['THEMES', '3.2', 'Religious, philosophical and ethical studies', [
        'A|Theme A: Relationships and families',
        'B|Theme B: Religion and life',
        'C|Theme C: The existence of God and revelation',
        'D|Theme D: Religion, peace and conflict',
        'E|Theme E: Religion, crime and punishment',
        'F|Theme F: Religion, human rights and social justice',
      ], { kind: 'option' }],
    ] },
  ],

  EDX_GCSE_SPAN_1SP1: [
    { key: 'THEMES', title: 'Thematic contexts', topics: [
      ['T1', '1', 'My personal world', ['1.1|My personal world']],
      ['T2', '2', 'Lifestyle and wellbeing', ['2.1|Lifestyle and wellbeing']],
      ['T3', '3', 'My neighbourhood', ['3.1|My neighbourhood']],
      ['T4', '4', 'Media and technology', ['4.1|Media and technology']],
      ['T5', '5', 'Studying and my future', ['5.1|Studying and my future']],
      ['T6', '6', 'Travel and tourism', ['6.1|Travel and tourism']],
    ] },
    { key: 'SKILLS', title: 'Skills', topics: [
      ['SK', '7', 'Listening, reading, writing and translation skills', [
        '7.1|Listening and understanding, including dictation',
        '7.2|Reading and understanding',
        '7.3|Translation into English',
        '7.4|Translation into Spanish',
        '7.5|Writing',
        '7.6|Grammar',
      ], { kind: 'skill' }],
    ] },
  ],

  EDX_GCSE_BUS_1BS0: [
    { key: 'T1', title: 'Theme 1: Investigating small business', note: 'Paper 1', topics: [
      ['1.1', '1.1', 'Enterprise and entrepreneurship', [
        '1.1.1|The dynamic nature of business',
        '1.1.2|Risk and reward',
        '1.1.3|The role of business enterprise',
      ]],
      ['1.2', '1.2', 'Spotting a business opportunity', [
        '1.2.1|Customer needs',
        '1.2.2|Market research',
        '1.2.3|Market segmentation',
        '1.2.4|The competitive environment',
      ]],
      ['1.3', '1.3', 'Putting a business idea into practice', [
        '1.3.1|Business aims and objectives',
        '1.3.2|Business revenues, costs and profits',
        '1.3.3|Cash and cash-flow',
        '1.3.4|Sources of business finance',
      ]],
      ['1.4', '1.4', 'Making the business effective', [
        '1.4.1|The options for start-up and small businesses',
        '1.4.2|Business location',
        '1.4.3|The marketing mix',
        '1.4.4|Business plans',
      ]],
      ['1.5', '1.5', 'Understanding external influences on business', [
        '1.5.1|Business stakeholders',
        '1.5.2|Technology and business',
        '1.5.3|Legislation and business',
        '1.5.4|The economy and business',
        '1.5.5|External influences',
      ]],
    ] },
    { key: 'T2', title: 'Theme 2: Building a business', note: 'Paper 2', topics: [
      ['2.1', '2.1', 'Growing the business', [
        '2.1.1|Business growth',
        '2.1.2|Changes in business aims and objectives',
        '2.1.3|Business and globalisation',
        '2.1.4|Ethics, the environment and business',
      ]],
      ['2.2', '2.2', 'Making marketing decisions', [
        '2.2.1|Product',
        '2.2.2|Price',
        '2.2.3|Promotion',
        '2.2.4|Place',
        '2.2.5|Using the marketing mix to make business decisions',
      ]],
      ['2.3', '2.3', 'Making operational decisions', [
        '2.3.1|Business operations',
        '2.3.2|Working with suppliers',
        '2.3.3|Managing quality',
        '2.3.4|The sales process',
      ]],
      ['2.4', '2.4', 'Making financial decisions', [
        '2.4.1|Business calculations',
        '2.4.2|Understanding business performance',
      ]],
      ['2.5', '2.5', 'Making human resource decisions', [
        '2.5.1|Organisational structures',
        '2.5.2|Effective recruitment',
        '2.5.3|Effective training and development',
        '2.5.4|Motivation',
      ]],
    ] },
    { key: 'APP2', title: 'Appendix 2: Quantitative skills', note: 'Papers 1 and 2', topics: [
      ['APP2', 'APP2', 'Quantitative skills', [
        'APP2.CALC|Calculations in a business context',
        'APP2.INTERPRET|Interpretation and use of quantitative data',
      ], { kind: 'skill' }],
    ] },
  ],

  AQA_GCSE_BUS_8132: [
    { key: 'P1', title: 'Paper 1: Influences of operations and HRM on business activity', note: 'Paper 1 (3.1 and 3.2 are also assessed in Paper 2)', topics: [
      ['REAL', '3.1', 'Business in the real world', [
        '3.1.1|The purpose and nature of businesses',
        '3.1.2|Business ownership',
        '3.1.3|Setting business aims and objectives',
        '3.1.4|Stakeholders',
        '3.1.5|Business location',
        '3.1.6|Business planning',
        '3.1.7|Expanding a business',
      ]],
      ['INFL', '3.2', 'Influences on business', [
        '3.2.1|Technology',
        '3.2.2|Ethical and environmental considerations',
        '3.2.3|The economic climate on businesses',
        '3.2.4|Globalisation',
        '3.2.5|Legislation',
        '3.2.6|Competitive environment',
      ]],
      ['OPS', '3.3', 'Business operations', [
        '3.3.1|Production processes',
        '3.3.2|The role of procurement',
        '3.3.3|The concept of quality',
        '3.3.4|Good customer services',
      ]],
      ['HR', '3.4', 'Human resources', [
        '3.4.1|Organisational structures',
        '3.4.2|Recruitment and selection of employees',
        '3.4.3|Motivating employees',
        '3.4.4|Training',
      ]],
    ] },
    { key: 'P2', title: 'Paper 2: Influences of marketing and finance on business activity', topics: [
      ['MKT', '3.5', 'Marketing', [
        '3.5.1|Identifying and understanding customers',
        '3.5.2|Segmentation',
        '3.5.3|The purpose and methods of market research',
        '3.5.4|The elements of the marketing mix: price, product, promotion and place',
      ]],
      ['FIN', '3.6', 'Finance', [
        '3.6.1|Sources of finance',
        '3.6.2|Cash flow',
        '3.6.3|Financial terms and calculations',
        '3.6.4|Analysing the financial performance of a business',
      ]],
    ] },
  ],

  AQA_GCSE_PSYCH_8182: [
    { key: 'P1', title: 'Paper 1: Cognition and behaviour', topics: [
      ['MEMORY', '3.1.1', 'Memory', [
        '1.1|Processes and structures of memory; the multi-store model',
        '1.2|Memory as an active process and factors affecting accuracy',
      ]],
      ['PERCEPT', '3.1.2', 'Perception', [
        "2.1|Sensation, perception, visual cues and constancies",
        "2.2|Gibson's and Gregory's theories; visual illusions",
        '2.3|Factors affecting perception',
      ]],
      ['DEVELOP', '3.1.3', 'Development', [
        "3.1|Early brain development and Piaget's stage theory",
        '3.2|The effects of learning on development (Dweck and Willingham)',
      ]],
      ['RM', '3.1.4', 'Research methods', [
        '4.1|Hypotheses, variables, sampling and experimental design',
        '4.2|Ethics, correlation and data handling',
      ]],
    ] },
    { key: 'P2', title: 'Paper 2: Social context and behaviour', topics: [
      ['SOCIAL', '3.2.1', 'Social influence', [
        '5.1|Conformity and obedience',
        '5.2|Prosocial behaviour, crowd and collective behaviour',
      ]],
      ['LANG', '3.2.2', 'Language, thought and communication', [
        '6.1|The relationship between language and thought',
        '6.2|Human and animal communication; non-verbal communication',
      ]],
      ['BRAIN', '3.2.3', 'Brain and neuropsychology', [
        '7.1|Structure and function of the nervous system and neurons',
        '7.2|Structure and function of the brain; neuropsychology',
      ]],
      ['PROBLEMS', '3.2.4', 'Psychological problems', [
        '8.1|An introduction to mental health',
        '8.2|Depression: types, theories and therapies',
        '8.3|Addiction: theories and therapies',
      ]],
    ] },
  ],

  EDUQAS_GCSE_DRAMA_C690QS: [
    { key: 'C3', title: 'Component 3: Interpreting theatre', topics: [
      ['SETTEXT', 'A', 'Section A: Set text', [
        'A.1|Interpreting the set text as a performer',
        'A.2|Interpreting the set text as a director',
        'A.3|Interpreting the set text as a designer',
        'A.4|Social, historical and cultural context of the set text',
      ], { kind: 'skill' }],
      ['LIVE', 'B', 'Section B: Live theatre review', [
        'B.1|Analysing and evaluating acting in a live production',
        'B.2|Analysing and evaluating design in a live production',
      ], { kind: 'skill' }],
    ] },
  ],

  OCR_GCSE_PE_J587: [
    { key: 'C1', title: 'Component 01: Physical factors affecting performance', topics: [
      ['1.1', '1.1', 'Applied anatomy and physiology', [
        '1.1.a|The structure and function of the skeletal system',
        '1.1.b|The structure and function of the muscular system',
        '1.1.c|Movement analysis: levers, planes and axes',
        '1.1.d|The cardiovascular and respiratory systems',
        '1.1.e|Effects of exercise on body systems',
      ]],
      ['1.2', '1.2', 'Physical training', [
        '1.2.a|Components of fitness',
        '1.2.b|Applying the principles of training',
        '1.2.c|Preventing injury in physical activity and training',
      ]],
    ] },
    { key: 'C2', title: 'Component 02: Socio-cultural issues and sports psychology', topics: [
      ['2.1', '2.1', 'Socio-cultural influences', [
        '2.1.a|Engagement patterns of different social groups in physical activities and sports',
        '2.1.b|Commercialisation of physical activity and sport',
        '2.1.c|Ethical and socio-cultural issues in physical activity and sport',
      ]],
      ['2.2', '2.2', 'Sports psychology', [
        '2.2.a|Characteristics of skilful movement and classification of skills',
        '2.2.b|Goal setting, mental preparation, guidance and feedback',
      ]],
      ['2.3', '2.3', 'Health, fitness and well-being', [
        '2.3.a|Health, fitness and well-being',
        '2.3.b|Diet and nutrition',
      ]],
    ] },
  ],

  EDUQAS_GCSE_FOOD_C560P1: [
    { key: 'C1', title: 'Component 1: Principles of food preparation and nutrition', topics: [
      ['A1', '1', 'Food commodities', [
        '1.1|Cereals, bread, rice, potatoes and pasta',
        '1.2|Fruit and vegetables',
        '1.3|Milk, cheese, yoghurt, meat, fish, eggs and alternatives',
        '1.4|Fats, oils and sugars',
      ]],
      ['A2', '2', 'Principles of nutrition', [
        '2.1|Macronutrients',
        '2.2|Micronutrients',
      ]],
      ['A3', '3', 'Diet and good health', [
        '3.1|Energy requirements of individuals',
        '3.2|Planning balanced diets',
        '3.3|Calculating energy and nutritional values of recipes, meals and diets',
      ]],
      ['A4', '4', 'The science of food', [
        '4.1|The effect of cooking on food',
        '4.2|Food spoilage',
      ]],
      ['A5', '5', 'Where food comes from', [
        '5.1|Food provenance',
        '5.2|Food manufacturing',
      ]],
      ['A6', '6', 'Cooking and food preparation', [
        '6.1|Factors affecting food choice',
        '6.2|Preparation and cooking techniques',
        '6.3|Developing recipes and meals',
      ]],
    ] },
  ],

  OCR_GCSE_SPORT_J829: [
    { key: 'R184', title: 'Unit R184: Contemporary issues in sport', note: 'Externally examined · mandatory', topics: [
      ['TA1', '1', 'Issues which affect participation in sport', [
        '1.1|User groups',
        '1.2|Possible barriers',
        '1.3|Possible barrier solutions',
        '1.4|Factors which can positively and negatively impact upon the popularity of sport in the UK',
        '1.5|Emerging/new sports in the UK',
      ]],
      ['TA2', '2', 'The role of sport in promoting values', [
        '2.1|Sport values',
        '2.2|The Olympic and Paralympic movement',
        '2.3|Sporting values initiatives and campaigns',
        '2.4|The importance of etiquette and sporting behaviour',
        '2.5|The use of Performance Enhancing Drugs (PEDs) in sport',
      ]],
      ['TA3', '3', 'The implications of hosting a major sporting event for a city or country', [
        '3.1|The features of a major sporting event',
        '3.2|Positive and negative pre-event aspects of hosting a major sporting event',
        '3.3|Potential positive and negative aspects of hosting a major sporting event',
      ]],
      ['TA4', '4', 'The role National Governing Bodies (NGBs) play in the development of their sport', [
        '4.1|National Governing Bodies (NGBs)',
      ]],
      ['TA5', '5', 'The use of technology in sport', [
        '5.1|The role of technology in sport',
        '5.2|Positive and negative effects of the use of technology in sport',
      ]],
    ] },
  ],

  OCR_GCSE_SPORT_J828: [
    { key: 'R180', title: 'Unit R180: Reducing the risk of sports injuries and dealing with common medical conditions', note: 'Externally examined · mandatory', topics: [
      ['TA1', '1', 'Different factors which influence the risk and severity of injury', [
        '1.1|Extrinsic factors',
        '1.2|Intrinsic factors',
      ]],
      ['TA2', '2', 'Warm up and cool down routines', [
        '2.1|Key components of a warm up',
        '2.2|Physiological and psychological benefits of a warm up',
        '2.3|Key components of a cool down',
        '2.4|Physiological benefits of a cool down',
      ]],
      ['TA3', '3', 'Different types and causes of sports injuries', [
        '3.1|Acute injuries',
        '3.2|Chronic injuries',
      ]],
      ['TA4', '4', 'Reducing risk, treatment and rehabilitation of sports injuries and medical conditions', [
        '4.1|Measures that can be taken before and during participation in sport or physical activity to reduce risk and severity of injury/medical conditions',
        '4.2|Responses and treatment to injuries and medical conditions in a sporting context',
      ]],
      ['TA5', '5', 'Causes, symptoms and treatment of medical conditions', [
        '5.1|Asthma',
        '5.2|Diabetes',
        '5.3|Epilepsy',
        '5.4|Sudden Cardiac Arrest (SCA)',
        '5.5|Other medical conditions',
      ]],
    ] },
  ],

  AQA_GCSE_ART_8201: [],
};

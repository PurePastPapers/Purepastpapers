// Permitted answers, not new curriculum tags. Each option contains one list per
// required film. Alternative prescribed pairs are separate options. Only map
// editions whose printed lists have been checked. Never infer the next sitting.
const list = names => names.split('|');
const one = names => [[list(names)]];
const both = (a, b) => [[list(a), list(b)]];
const two = names => both(names, names);

const keaton = 'Keaton shorts (One Week, The Scarecrow, The High Sign and Cops)';
const camera = 'Man with a Movie Camera and À propos de Nice';
const daisies = 'Daisies and Saute ma ville';
const silent = one([keaton, camera, 'Strike', 'Sunrise', 'Spies'].join('|'));

// A670QS. The second specimen uses the revised lists first examined in 2025.
const original = [
  both('Casablanca|The Lady from Shanghai|Johnny Guitar|Vertigo|Some Like It Hot',
    'Bonnie and Clyde|One Flew Over the Cuckoo’s Nest|Apocalypse Now|Blade Runner|Do the Right Thing'),
  both('No Country for Old Men|Inception|Selma|Carol|La La Land',
    'Winter’s Bone|Frances Ha!|Beasts of the Southern Wild|Boyhood|Captain Fantastic'),
  two('Secrets and Lies|Trainspotting|Sweet Sixteen|Shaun of the Dead|This Is England|Moon|Fish Tank|We Need to Talk About Kevin|Sightseers|Under the Skin'),
  both('Life Is Beautiful|Pan’s Labyrinth|The Diving Bell and the Butterfly|Ida|Mustang|Victoria',
    'Dil Se|City of God|House of Flying Daggers|Timbuktu|Wild Tales|Taxi Tehran'),
  one('Sisters in Law|The Arbor|Stories We Tell|20,000 Days on Earth|Amy'),
  silent,
  one('Vivre sa vie|' + daisies + '|Pulp Fiction|Fallen Angels|Timecode'),
];
const revised = [
  both('Casablanca|All About Eve|Vertigo|Imitation of Life|Some Like It Hot',
    'Bonnie and Clyde|Night of the Living Dead|One Flew Over the Cuckoo’s Nest|Alien|Do the Right Thing'),
  both('Carol|La La Land|Joker|Little Women|Nomadland',
    'Beasts of the Southern Wild|Captain Fantastic|Moonlight|Get Out|Promising Young Woman'),
  two('Trainspotting|Shaun of the Dead|This Is England|Fish Tank|We Need to Talk About Kevin|Under the Skin|Saint Maud|Mangrove|Mogul Mowgli|Belfast'),
  both('Life Is Beautiful|Pan’s Labyrinth|Mustang|Portrait of a Lady on Fire|Another Round|The Worst Person in the World',
    'City of God|House of Flying Daggers|Taxi Tehran|A Fantastic Woman|Roma|Parasite'),
  one('Sisters in Law|Stories We Tell|Amy|For Sama|Exit Through the Gift Shop'),
  silent,
  one('Cléo from 5 to 7|' + daisies + '|Fallen Angels|Memento|Mulholland Drive'),
];
const aSections = ['1A · Hollywood', '1B · American film since 2005', '1C · British film',
  '2A · Global film', '2B · Documentary', '2C · Silent cinema', '2D · Experimental film'];

// C670QS. Only the two films in the same printed row can be paired for Q3.
function gcse(pairs, independent, english, other, british) {
  return [
    [[pairs.map(pair => pair[0])]], [[pairs.map(pair => pair[1])]],
    pairs.map(([a, b]) => [[a], [b]]), [], one(independent),
    one(english), one(other), one(british),
  ];
}
const rain = ['Singin’ in the Rain', 'Grease'];
const rebel = ['Rebel Without a Cause', 'Ferris Bueller’s Day Off'];
const invasion = ['Invasion of the Body Snatchers', 'E.T. the Extra-Terrestrial'];
const gcseOld = gcse([
  ['King Solomon’s Mines', 'Raiders of the Lost Ark'], rain, ['Rear Window', 'Witness'], rebel, invasion,
], 'Little Miss Sunshine|Juno|The Hurt Locker|Whiplash|Me and Earl and the Dying Girl',
'Rabbit-Proof Fence|Slumdog Millionaire|District 9|An Education|Song of the Sea',
'Spirited Away|Tsotsi|Let the Right One In|The Wave|Wadjda',
'Submarine|Attack the Block|My Brother the Devil|Skyfall|Brooklyn');
const gcseNew = gcse([
  ['Dracula', 'The Lost Boys'], rain, rebel, invasion, ['Pillow Talk', 'When Harry Met Sally'],
], 'Juno|The Hurt Locker|Whiplash|Ladybird|The Hate U Give',
'Slumdog Millionaire|District 9|The Babadook|The Breadwinner|Jojo Rabbit',
'Tsotsi|The Wave|Wadjda|Girlhood|The Farewell',
'Submarine|Attack the Block|Skyfall|Blinded by the Light|Rocks');
const gcseSections = ['1A · US film 1930–60', '1A · US film 1961–90', '1A · Compare the pair',
  '1B · Key developments', '1C · US independent film', '2A · Global film in English',
  '2B · Global film in another language', '2C · Contemporary UK film'];

// H410/01. The same question number can ask about different periods or movements.
const expressionist = list('The Cabinet of Dr. Caligari|Nosferatu|Metropolis');
const newWave = list('The 400 Blows|À bout de souffle|Cléo from 5 to 7');
const surrealists = ['Un Chien Andalou', 'L’Age d’Or'];
function h410One(paper, number, text) {
  if (number <= 4) {
    const silentEra = /^OCR_H410_202[12]_/.test(paper) ? 'Birth of a Nation' : 'Wings';
    const slots = [];
    if (/silent (era|film)/i.test(text)) slots.push([silentEra, 'The Gold Rush', 'The Mark of Zorro', 'The General', 'Sunrise', 'The Wind']);
    if (/1930\D+(?:19)?60\b/.test(text)) slots.push(list('Citizen Kane|Singin’ in the Rain|Stagecoach|Vertigo|Double Indemnity|All That Heaven Allows'));
    if (/1961\D+(?:19)?90\b/.test(text)) slots.push(list('2001: A Space Odyssey|Raging Bull|E.T.|Do the Right Thing|The Conversation|West Side Story'));
    return { section: '1A · US film', choices: slots.length ? [slots] : [] };
  }
  const section = '1B · European film';
  if (/surrealis/i.test(text)) {
    const single = /one experimental/i.test(text);
    return { section, choices: single ? [[surrealists]] : [surrealists.map(film => [film])] };
  }
  if (/expressionis/i.test(text) && /new wave/i.test(text)) return { section, choices: [[expressionist], [newWave]] };
  return { section, choices: [] };
}

// H410/02. Each ideology question uses three national cinema groups.
const ideology = [
  ['Family and home', 'Moonrise Kingdom|The Tree of Life', 'Room|Animal Kingdom', 'A Separation|Our Little Sister'],
  ['Outsiders', 'A Girl Walks Home Alone at Night|Elephant', 'The Babadook|The Piano', 'Yojimbo (The Bodyguard)|Y Tu Mamá También'],
  ['Conflict', 'The Hurt Locker|Whiplash', 'District 9|Mad Max', 'Battle of Algiers|The Grandmaster'],
];
function h410Two(paper, n) {
  if (n <= 2) {
    const from2028 = paper.includes('FROM2028');
    return { section: '2A · British and US film', choices: both(
      'Pride|Ex-Machina|The Angel’s Share|Skyfall|' + (from2028 ? 'Aftersun|Rye Lane' : 'Gone Too Far|We Need to Talk About Kevin'),
      'Guardians of the Galaxy|The Hunger Games|Star Wars: The Force Awakens|The Dark Knight Rises|' +
        (from2028 ? 'Barbie|Everything Everywhere All at Once' : 'Zootopia|Jurassic World')) };
  }
  if (n <= 4) return { section: '2B · Documentary',
    choices: one('Stories We Tell|Searching for Sugarman|5 Broken Cameras|The Act of Killing|Man on Wire|Citizenfour') };
  const [theme, ...groups] = ideology[Math.floor((n - 5) / 2)];
  return { section: '2C · ' + theme, choices: [groups.map(list)] };
}

export function filmTask(question, text) {
  const id = question.paper_id;
  const n = parseInt(question.question_number, 10);
  if (/^EDUQAS_A670QS_(?:2019_JUNE|202[01]_AUTUMN|202[2-5]_JUNE|SAM2017|SAM2023)_C[12]$/.test(id)) {
    const i = (id.endsWith('C1') ? 0 : 3) + n - 1;
    const options = /_2025_|_SAM2023_/.test(id) ? revised : original;
    return { section: aSections[i], choices: options[i] };
  }
  if (/^EDUQAS_C670QS_(?:202[01]_AUTUMN|202[2-5]_SUMMER)_[12]$/.test(id)) {
    const i = (id.endsWith('_1') ? 0 : 5) + n - 1;
    const options = /_202[45]_/.test(id) ? gcseNew : gcseOld;
    return { section: gcseSections[i], choices: /understand by the term/i.test(text) ? [] : options[i] };
  }
  if (/^OCR_H410_(?:2021_OCTOBER|202[2-5]_JUNE|SAM_COMMON)_01$/.test(id)) return h410One(id, n, text);
  if (/^OCR_H410_(?:2021_OCTOBER|202[2-5]_JUNE|SAM_FROM2028|SAM_TO2027)_02$/.test(id)) return h410Two(id, n);
  return null;
}

// Partial selections are allowed if they can be completed. Two choices from
// one list never fill two different slots. British Film allows two distinct titles.
export function canUse(choices, films, movement) {
  if (!films.length && !movement) return true;
  if (new Set(films).size !== films.length) return false;
  const assign = (slots, index) => index === films.length || slots.some((slot, i) =>
    slot.includes(films[index]) && assign(slots.filter((_, j) => i !== j), index + 1));
  return choices.some(slots => (!movement || movementOf(slots) === movement) && assign(slots, 0));
}

export function movementOf(slots) {
  if (slots[0] === expressionist) return 'German Expressionism';
  if (slots[0] === newWave) return 'French New Wave';
  if (surrealists.includes(slots[0]?.[0])) return 'Surrealism';
  return '';
}

export const aliases = new Map([
  [keaton, ['Keaton', 'Keaton shorts', 'One Week', 'The Scarecrow', 'The High Sign', 'Cops']],
  [camera, ['Man with a Movie Camera', 'À propos de Nice']],
  [daisies, ['Daisies', 'Saute ma ville']],
  ['E.T. the Extra-Terrestrial', ['ET', 'E.T.']], ['E.T.', ['ET']],
  ['Ladybird', ['Lady Bird']], ['Yojimbo (The Bodyguard)', ['Yojimbo', 'The Bodyguard']],
  ['Searching for Sugarman', ['Searching for Sugar Man']], ['Birth of a Nation', ['The Birth of a Nation']],
  ['The Diving Bell and the Butterfly', ['The Driving Bell and the Butterfly']],
  ['Star Wars: The Force Awakens', ['The Force Awakens', 'Star Wars']],
]);

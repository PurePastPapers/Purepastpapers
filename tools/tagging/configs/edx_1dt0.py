import re as _re
SUBJECT = 'EDX_GCSE_DT_1DT0'; STEM = 'EDX_1DT0'
OLD_RX = r'^EDX_GCSE_DT_1DT0_\w+$'
SOURCE_NOTE = 'Pearson Edexcel GCSE Design and Technology (1DT0): Topic 1 core content (Section A, all papers) and Topics 2-7 material categories (Section B of each option paper); tagged by keyword rules and a text model within the paper section'
CORE = [
 ('C1', 'New and emerging technologies, sustainability and the environment', r'new and emerging|remote working|laptop|smart ?phone|internet|emerging technolog|automation|robot|cad\b|cam\b|computer.aided|flexible manufactur|just in time|lean|enterprise|crowd ?fund|fair ?trade|virtual market|co-?operative|sustainab|environment|life cycle|lca|carbon footprint|recycl|reuse|planned obsolescence|culture|society|people|ethic|global|pollution|finite|non-finite|six rs|6 rs|disposal|landfill'),
 ('C2', 'Energy generation and storage', r'energy|fossil|coal|oil\b|gas\b|nuclear|renewable|solar|wind|hydro|tidal|biomass|battery|batteries|kinetic pump|power station|generat'),
 ('C3', 'Modern and smart materials, composites and technical textiles', r'smart material|modern material|shape memory|nitinol|thermochromic|photochromic|piezo|quantum tunnelling|qtc|graphene|metal foam|titanium|polymorph|e-?ink|composite|glass reinforced|grp|carbon fibre|cfrp|concrete|plywood|technical textile|kevlar|gore-?tex|conductive fabric|fire.?resistant|microencapsul'),
 ('C4', 'Electronic systems and programmable components', r'electronic|sensor|input|output|process|microcontroller|programmable|pic\b|led\b|buzzer|switch|resistor|ldr|thermistor|transistor|circuit|system|control|flowchart|program'),
 ('C5', 'Mechanical devices: motion, levers, linkages, cams, gears and pulleys', r'mechanical|motion|linear|rotary|reciprocat|oscillat|lever|fulcrum|linkage|bell crank|cam\b|follower|gear|pulley|belt|chain|sprocket|rack and pinion|worm|mechanical advantage|velocity ratio|crank|slider'),
 ('C6', 'Materials and their working properties', r'working propert|physical propert|mechanical propert|propert|hardness|toughness|malleab|ductil|conductiv|absorben|elastic|tensile|compressive|density|stiffness|insulat|categor|classif|ferrous|thermoplastic|thermoset|manufactured board|natural fibre|synthetic fibre'),
 ('C8', 'Mathematical skills in design and technology', r'calculat|percentage|ratio|\\barea\\b|volume|total|how many|scale|\\bmean\\b|work out|graph|chart|data'),
 ('C7', 'Design approaches, communication and influential designers', r'designer|design brief|specification|iterative|user.?centred|systems approach|collaborat|sketch|isometric|oblique|orthographic|exploded|rendering|model|prototype|anthropometr|ergonomic|inclusive design|aesthetic|client|user need|evaluat|test'),
]
def mat(code, title, words):
    w = words
    return {'code': code, 'title': f'Section B: {title}', 'components': [code], 'topics': [{'code': code, 'title': title, 'points': [
     ('M1', f'{title}: sources, origins, properties and selection', r'source|origin|extract|properties|property|select|chosen|choose|suitab|why .{0,30}used|ecological|social footprint|aesthetic|cost|availability|function|' + w['m1']),
     ('M2', f'{title}: stock forms, types, sizes and calculations', r'stock (form|size)|standard component|sizes?\b|thickness|gauge|calculat|area|volume|percentage|ratio|how many|cost of|waste|' + w['m2']),
     ('M3', f'{title}: processes, tools, equipment and scales of production', r'process|tool|equipment|machine|manufactur|one-?off|batch|mass|continuous|production|jig|template|mould|cut|join|assembl|quality control|tolerance|accura|' + w['m3']),
     ('M4', f'{title}: surface treatments and finishes', r'finish|surface treatment|coat|paint|varnish|lacquer|polish|' + w['m4'])]}]}
SECTIONS = [{'code': 'CORE', 'title': 'Section A: Core content', 'components': None, 'topics': [{'code': '1', 'title': 'Topic 1: Core content', 'points': CORE}]},
 mat('1A', 'Metals', dict(m1=r'ferrous|steel|aluminium|copper|brass|ore|bauxite|corrosion', m2=r'sheet|bar|tube|rod|section|angle', m3=r'casting|sand cast|die cast|forging|press|weld|braz|solder|rivet|bend|turn|lathe|mill|drill|cnc|plasma|laser|anneal', m4=r'galvanis|powder coat|anodis|plating|dip coat|electroplat|enamel')),
 mat('1B', 'Papers and boards', dict(m1=r'cartridge|layout paper|tracing|corrugated|duplex|foil|foam ?board|card|board|pulp|wood pulp', m2=r'gsm|micron|sheet size|a4|a3|a2|net\b|development', m3=r'die cut|crease|score|fold|lithograph|offset|screen print|flexograph|gravure|digital print|bind|laminate|emboss|deboss|perforat', m4=r'varnish|uv varnish|spot varnish|foil block|laminat|emboss')),
 mat('1C', 'Polymers', dict(m1=r'acrylic|pmma|hips|abs|polypropylene|pvc|nylon|polyester resin|epoxy|crude oil|polymeris', m2=r'sheet|granule|rod|tube|film|powder', m3=r'injection mould|blow mould|vacuum form|line bend|strip heat|extru|rotational|compression mould|3d print|laser cut|cement|solvent', m4=r'polish|flame polish|buff|wet and dry|self.?finish|printing|vinyl')),
 mat('1D', 'Systems', dict(m1=r'component|resistor|capacitor|transistor|diode|led|ldr|thermistor|switch|microcontroller|pic|motor|buzzer|speaker|lamp|relay', m2=r'e24|resistor value|colour code|ohm|voltage|current|power|v\s*=\s*i\s*r|value', m3=r'pcb|printed circuit|solder|etch|photo.?etch|surface mount|through.?hole|breadboard|prototype board|stripboard|program|flowchart|simulat|test|multimeter', m4=r'casing|enclosure|lacquer|tin|conformal|silk screen')),
 mat('1E', 'Textiles', dict(m1=r'cotton|wool|silk|linen|polyester|nylon|elastane|lycra|acrylic|viscose|fibre|yarn|woven|knitted|non-woven|felt|blend', m2=r'roll|bolt|width|metre|pattern|lay plan|seam allowance', m3=r'sew|stitch|seam|overlock|dart|pleat|gather|tuck|pattern|cut|lay plan|cad|cam|laser|embroider|applique|quilt|print|dye|tie.?dye|batik|screen print|sublimation|fastening|zip|button|velcro', m4=r'stain resist|waterproof|flame retard|anti.?static|brushing|calendering|mercerising|crease resist|sanforis|bleach|dye')),
 mat('1F', 'Timbers', dict(m1=r'oak|beech|mahogany|ash|teak|pine|spruce|cedar|larch|balsa|hardwood|softwood|mdf|plywood|chipboard|hardboard|seasoning|kiln|log|tree|forest', m2=r'plank|board|strip|square|dowel|moulding|sawn|planed|par\b|pse', m3=r'saw|chisel|plane|router|lathe|turn|drill|joint|dovetail|mortise|tenon|dowel|biscuit|butt|lap|housing|steam bend|laminat|knock.?down|screw|nail|glue|pva|cnc|laser', m4=r'wax|oil|stain|varnish|paint|french polish|preservative|sand|tanalis'))]
_MAT = {'1A', '1B', '1C', '1D', '1E', '1F'}
def ALLOW(q):
    s = q.get('section') or ''
    if s.startswith('Section A'): return ['CORE']
    if s.startswith('Section B'): return [q.get('component')]
    return None

SUBJECT = 'BTEC_L3_APPSCI'; STEM = 'BTEC_L3_APPSCI'
OLD_RE = r'^BTEC_L3_APPSCI_(U\d+[A-Z]?)$'
SOURCE_NOTE = 'BTEC Nationals Applied Science Units 1 and 5 content areas by science (Pearson specification); questions tagged by keyword rules and a text model'
def S(code, title, comps, pts):
    return {'code': code, 'title': title, 'components': comps, 'topics': [{'code': code, 'title': title, 'points': pts}]}
SECTIONS = [
 S('U1B', 'Unit 1 Biology: cells and tissues', ['U1B'], [
  ('CELL', 'Cell structure and function, microscopy', r'cell|organelle|nucleus|mitochondri|ribosome|chloroplast|membrane|microscop|magnif|eukaryot|prokaryot|golgi|endoplasmic|vacuole|lysosome|centriole'),
  ('SPEC', 'Specialised cells and gametes', r'specialised|sperm|egg|ovum|gamete|red blood cell|palisade|root hair|guard cell'),
  ('TISS', 'Tissues: epithelial, muscle and nervous tissue', r'tissue|epitheli|muscle|myofibril|actin|myosin|sarcomere|nerve|neuron|synapse|neurotransmitter|dopamine|acetylcholine|action potential|myelin|impulse|lymphocyte|immune|antibod|alveol')]),
 S('U1C', 'Unit 1 Chemistry: periodic table and properties of elements', ['U1C'], [
  ('ATOM', 'Atomic structure and electronic configuration', r'atom|proton|neutron|electron|isotope|shell|subshell|orbital|configuration|ionisation energ|mass number|atomic number'),
  ('BOND', 'Bonding and structure', r'bond|ionic|covalent|metallic|lattice|intermolecular|van der waals|hydrogen bond|electronegativ|shape|structure'),
  ('QUANT', 'Quantities: moles, equations and concentration', r'mol\b|moles?|concentration|mass|calculate|equation|yield|relative formula|titration|dm'),
  ('PER', 'The periodic table, groups and periodicity', r'periodic table|group|period\b|period 3|alkali|halogen|lithium|sodium|potassium|chlorine|bromine|iodine|transition|reactiv|oxid|melting point|fertiliser')]),
 S('U1P', 'Unit 1 Physics: waves in communication', ['U1P'], [
  ('WAVE', 'Working with waves: wave properties, stationary waves and oscillation', r'wave|amplitude|frequency|wavelength|transverse|longitudinal|harmonic|stationary|standing|oscillat|spring|period\b|phase|diffraction|interference|superposition'),
  ('LIGHT', 'Light and the electromagnetic spectrum; refraction and optical fibres', r'light|refract|reflect|optical fibre|total internal|critical angle|lens|electromagnetic|em spectrum|infrared|ultraviolet|microwave|radio|x-ray|gamma|satellite|signal|communication')]),
 S('U5B', 'Unit 5 Biology: physiology of body systems and biological molecules', ['U5B'], [
  ('MOL', 'Biological molecules, enzymes and metabolism', r'membrane|fluid mosaic|phospholipid|enzyme|protein|carbohydrate|lipid|glucose|starch|amino acid|dna|rna|molecule|substrate|active site|respiration|atp|metabol'),
  ('CVS', 'Cardiovascular system and blood', r'heart|cardi|blood|artery|arteries|vein|capillar|ecg|myogenic|atri|ventric|sino|coronary|haemoglobin|blood group|pressure|cholesterol'),
  ('KID', 'Kidneys, homeostasis and the endocrine system', r'kidney|renal|nephron|urine|ureter|dialysis|homeostasis|hormone|insulin|glucagon|diabet|adh\b|thermoregulat|endocrine'),
  ('GAS', 'Digestive and respiratory systems', r'digest|stomach|intestin|villi|goblet|mucus|mucin|lung|alveol|ventilation|breath|trachea|surface area|diffusion')]),
 S('U5C', 'Unit 5 Chemistry: structure, bonding and production of substances', ['U5C'], [
  ('ORG', 'Organic chemistry: functional groups, reactions and uses', r'alkane|alkene|alcohol|carboxylic|ester|organic|polymer|combustion|fuel|reagent|functional group|isomer|halogenoalkane|aldehyde|ketone|fractional'),
  ('ENER', 'Energetics, rates and equilibrium', r'enthalpy|exothermic|endothermic|activation energy|catalyst|rate|equilibrium|le chatelier|collision|temperature|pressure|yield'),
  ('INORG', 'Structure and bonding; transition metals, electrolysis and industrial processes', r'oxide|amphoteric|period 3|transition metal|electrolysis|electrode|cathode|anode|brine|complex ion|ligand|oxidation state|redox|bond|lattice|shape|industrial|haber|contact process')]),
 S('U5P', 'Unit 5 Physics: thermal physics, materials and fluids', ['U5P'], [
  ('THERM', 'Thermal physics: heat, temperature and gas laws', r'thermal|heat|temperature|specific heat|latent|melt|freez|evaporat|boil|gas law|pressure|kinetic theory|thermometer|molecules|internal energy|°c'),
  ('MAT', 'Materials: stress, strain, Young modulus and fatigue', r'stress|strain|young|modulus|elastic|plastic|fatigue|tensile|hooke|extension|brittle|ductile|girder|wire'),
  ('FLU', 'Fluids: flow, viscosity and pressure', r'fluid|flow|viscos|turbulent|laminar|streamline|stokes|density|upthrust|pipe|liquid'),
  ('WORK', 'Work, energy and power', r'work done|power|watt|energy|efficien|joule|lift|force')]),
]

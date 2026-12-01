"""Identify OCR specification sections from the assessed terms in a scored unit."""
import re

# Recognisable terms are more discriminative than generic nouns in the specification titles.
BIOLOGY = {
    '1.1.1': r'control variable|independent variable|dependent variable|fair test|plan an investigation',
    '1.1.2': r'calibrat|graduated (?:pipette|cylinder)|micropipette|serial dilution|aseptic technique|safety precaution',
    '1.1.3': r'standard deviation|standard error|null hypothesis|critical value|significance level|t-test|spearman|statistically significant|degrees of freedom',
    '1.1.4': r'limitation[s]? of (?:the|this) (?:method|study|experiment)|improv\w+ (?:the|this) (?:method|investigation|experiment)|reliability|repeatability|reproducibility|validity|systematic error',
    '2.1.1': r'microscop\w*|micrograph|magnification|ultrastructure|resolution|centriole|lysosom\w*|golgi|endoplasmic reticulum|cytoskeleton|organelle',
    '2.1.2': r'biuret|benedict|iodine solution|emulsion test|amylopectin|amylose|glycogen|triglyceride|fatty acid|glycosidic|peptide bond|tertiary structure|hydrogen bond|cohesion|monosaccharide|polysaccharide|protein structure|collagen|conjugated protein|prosthetic group|inorganic ions',
    '2.1.3': r'phosphodiester|semi-conservative|DNA polymerase|helicase|nucleotid\w*|nucleic acid|complementary base|\bmRNA\b|\btRNA\b|replicat\w* DNA|DNA replication',
    '2.1.4': r'catalase|substrate concentration|enzyme-substrate|reaction rate|enzyme activity|allosteric|competitive inhibit\w*|active site|end-product inhibition|activation energy|denatur\w*|enzyme',
    '2.1.5': r'phospholipid bilayer|plasma membrane|cell-surface membrane|fluid mosaic|facilitated diffusion|osmosis|water potential|membrane permeab\w*|exocytosis|endocytosis',
    '2.1.6': r'mitosis|mitotic|cell cycle|stem cell|totipotent|pluripotent|multipotent|differentiation|specialised cell|spindle|metaphase|anaphase|telophase|prophase',
    '3.1.1': r'counter.current|gas(?:eous)? exchange|exchange surface|gill|lamell\w*|alveol\w*|tracheol\w*|spiromet\w*|tidal volume|vital capacity|ventilat\w*|breathing',
    '3.1.2': r'erythrocyte|haemoglobin|haemocyanin|oxygen dissociation|Bohr effect|myoglobin|cardiac cycle|electrocardiogram|\bECG\b|tachycardia|ventricle|stroke volume|cardiac output|heart rate|diastole|systole|arteriole|capillar\w*|blood vessels|tissue fluid',
    '3.1.3': r'phloem|xylem|sieve tube|transpir\w*|translocat\w*|potometer|companion cell|cohesion.tension|Casparian strip|root hair|stomatal density|assimilates',
    '4.1.1': r'antibod\w*|phagocyt\w*|opsonin|antigen|immun\w*|vaccin\w*|lymphocyt\w*|macrophage|neutrophil|pathogen|antibiotic|malaria|infectious|callose',
    '4.2.1': r'biodiversity|species (?:richness|evenness|diversity|abundance)|Simpson.s index|polymorphic|transect|quadrat|random sampling|ecological sampling',
    '4.2.2': r'natural selection|selection pressure|selective advantage|Darwin|phylogen\w*|classification|taxonomy|taxonomic|speciation|convergent evolution|genetic drift|evolutionary relationships',
    '5.1.1': r'negative feedback|positive feedback|thermoregulation|endotherm|ectotherm|set point|homeostasis|sweat\w*|vasodilat\w*|vasoconstrict\w*',
    '5.1.2': r'glomerul\w*|kidney|nephron|water reabsorption|ultrafiltration|loop of Henle|collecting duct|dialysis|deamination|urea|ornithine cycle|osmoregulation|Kupffer|liver',
    '5.1.3': r'neurone|neuron\w*|synaps\w*|acetylcholine|repolarisation|depolarisation|action potential|resting potential|saltatory|myelin|neurotransmit\w*',
    '5.1.4': r'insulin|glucagon|adrenaline|endocrine|insulin receptor|pancreas|diabet\w*|thyroid|second messenger|adenylyl cyclase|hormonal',
    '5.1.5': r'auxin|gibberellin|tropism|apical dominance|neuromuscular|sarcomere|sliding filament|actin|myosin|plant hormone|autonomic|sympathetic|parasympathetic|muscle contraction',
    '5.2.1': r'photosynth\w*|chloroplast|Rubisco|RuBP|Calvin cycle|thylakoid|grana|chlorophyll|light-dependent|light-independent|photophosphorylation|photosynthetic pigment',
    '5.2.2': r'respiration|glycolysis|Krebs cycle|link reaction|pyruvate|oxidative phosphorylation|respirometer|respiratory quotient|chemiosmosis|electron transport chain|lactate',
    '6.1.1': r'gene expression|transcription|translation|operon|introns|exons|amino acid sequence|regulatory gene|homeobox|mutat\w*|epigenetic|apoptosis',
    '6.1.2': r'Hardy.Weinberg|autosomal|sex-linked|epistasis|dihybrid|monohybrid|phenotypic ratio|inheritance|pedigree|codominan\w*|heterozygous|homozygous|chi.square|allele frequency|genetic cross',
    '6.1.3': r'genetic engineering|genetically modified|\bPCR\b|polymerase chain reaction|gene therap\w*|electrophoresis|recombinant|plasmid|restriction enzyme|DNA profiling|DNA sequencing|DNA ligase',
    '6.2.1': r'clon\w*|somatic cell nuclear transfer|biotechnology|bioreactor|batch culture|fermenter|immobilis\w* enzyme|mycoprotein|totipotency|micropropagation|aseptic|culture medium|yeast',
    '6.3.1': r'ecosystem|nitrogen cycle|carbon cycle|decompos\w*|ecological succession|pioneer species|assimilation efficiency|trophic level|food chain|food web|biomass|primary productiv\w*|nitrif\w*',
    '6.3.2': r'carrying capacity|conservation|sustainab\w*|in situ|ex situ|preservation|population growth|competition|predator|prey|mark.release.recapture|Lincoln index',
}
PHYSICS = {
    '1.1.1': r'control variable|independent variable|dependent variable|plan an investigation',
    '1.1.2': r'calibrat\w*|data logger|light gate|micrometer|calliper|measure(?:ment)? using',
    '1.1.3': r'line of best fit|worst acceptable line|plot the|percentage difference|intercept|gradient',
    '1.1.4': r'limitation|systematic error|zero.error|reliability|validity|repeatability|reproducibility|improv\w+ (?:the|this) (?:method|investigation|experiment)',
    '2.1.1': r'order of magnitude|estimate .*quantity',
    '2.1.2': r'base (?:SI )?unit|S\.?I\.? unit|homogeneity|derived units?|dimensional',
    '2.2.1': r'uncertaint\w*|precision|significant figures|percentage error|error bars',
    '2.3.1': r'scalar|vector|resolve.*component',
    '3.1.1': r'displacement|speed and velocity|distance.time|velocity.time|acceleration.time',
    '3.1.2': r'free fall|falls from rest|uniform acceleration|stopping distance|braking distance|constant acceleration|kinematic',
    '3.1.3': r'projectile|horizontal (?:distance|component|velocity|speed)|vertic(?:al|ally) .*horizont(?:al|ally)|horizont(?:al|ally) .*vertic(?:al|ally)',
    '3.2.1': r'\bF\s*=\s*ma\b|resultant force|net force|tension in (?:the|a) (?:string|rope|wire)|frictional force',
    '3.2.2': r'terminal velocity|terminal speed|air resistance|drag force|viscous|drag coefficient',
    '3.2.3': r'principle of moments|moment of|centre of (?:mass|gravity)|pivot|equilibrium|torque|couple',
    '3.2.4': r'density|hydraulic|pressure at|upthrust|Archimedes|buoyant',
    '3.3.1': r'work done|conservation of energy|energy transfer|mechanical energy',
    '3.3.2': r'kinetic energy|gravitational potential energy',
    '3.3.3': r'power developed|mechanical power|efficiency|power output',
    '3.4.1': r'Hooke|spring|force constant|elastic potential energy|force.extension',
    '3.4.2': r'Young.s? modulus|stress|strain|elastic limit|plastic deformation|brittle|ductile|loading and unloading',
    '3.5.1': r'Newton.s (?:first|second|third|[123][a-z]*|laws?)|impulse|change (?:of|in) momentum|rate of change of momentum',
    '3.5.2': r'collision|conservation of momentum|elastic collision|inelastic|explosion|recoil',
    '4.1.1': r'conventional current|charge carriers|charge flowing|elementary charge|ampere.second',
    '4.1.2': r'drift (?:velocity|speed)|number density|free electron density',
    '4.2.1': r'circuit symbol|draw a circuit',
    '4.2.2': r'electromotive force|\be\.?m\.?f\.?\b|potential difference',
    '4.2.3': r'Ohm.s law|filament lamp|I.V characteristic|thermistor|resistance',
    '4.2.4': r'resistivity',
    '4.2.5': r'power dissipated|electrical power|kilowatt.hour',
    '4.3.1': r'Kirchhoff|resistors? (?:connected )?in (?:series|parallel)|total resistance|current in the branch|parallel circuit',
    '4.3.2': r'internal resistance|terminal p\.?d\.?|lost volts',
    '4.3.3': r'potential divider|light.dependent resistor|\bLDR\b|voltage divider',
    '4.4.1': r'longitudinal wave|transverse wave|progressive wave|wave speed|wavefront|amplitude|wave motion|inverse.square law',
    '4.4.2': r'polarisation|polarised|electromagnetic spectrum|critical angle|refractive index|total internal reflection|Snell',
    '4.4.3': r'superposition|coherent|interference|diffraction grat\w*|double.slit|fringe|path difference|diffraction',
    '4.4.4': r'antinode|standing wave|stationary wave|harmonic|fundamental frequency|node',
    '4.5.1': r'photon energy|energy of (?:a|the) photon|Planck constant|electronvolt|photon of',
    '4.5.2': r'photoelectric|photoelectron|work function|threshold frequency|stopping potential',
    '4.5.3': r'de Broglie|electron diffraction|wave.particle duality',
    '5.1.1': r'absolute zero|kelvin|thermodynamic temperature|Celsius',
    '5.1.2': r'change(?:s)? state|change of state|melting|evaporation|internal energy|kinetic theory',
    '5.1.3': r'specific heat|specific latent heat|latent heat|heat capacit',
    '5.1.4': r'ideal gas|Boyle|Boltzmann|Avogadro|root mean square|molar mass|mean square speed|gas molecules|kinetic model',
    '5.2.1': r'angular (?:velocity|speed)|radians? per second|rotat\w* frequency|circular motion|revolutions per',
    '5.2.2': r'centripetal|moves in a circle|circular path|circular trajectory',
    '5.3.1': r'simple harmonic|oscillat\w*|pendulum|restoring force|\bSHM\b',
    '5.3.2': r'energy .*oscillat\w*|oscillat\w* .*energy|simple harmonic oscillator',
    '5.3.3': r'damp\w*|resonance|natural frequency|forced oscillations',
    '5.4.1': r'gravitational field|spherical mass',
    '5.4.2': r'Newton.s law of gravitation|gravitational constant|gravitational force',
    '5.4.3': r'Kepler|satellite|orbital period|circular orbit|geostationary|low Earth orbit|planetary motion',
    '5.4.4': r'escape velocity|gravitational potential',
    '5.5.1': r'white dwarf|neutron star|main sequence|stellar evolution|Hertzsprung|Chandrasekhar|supernova|red giant|spectral class',
    '5.5.2': r'Wien|Stefan|luminosity|peak wavelength|black.?body|stellar spectra|stellar parallax|emission line|spectral line|line spectrum|absorption line',
    '5.5.3': r'Hubble|Big Bang|recession velocity|cosmolog\w*|cosmic microwave|red.?shift|Doppler|expand\w* Universe',
    '6.1.1': r'capacitance|capacitor|permittivity|dielectric',
    '6.1.2': r'energy stored .*capacitor|capacitor .*energy stored',
    '6.1.3': r'discharge .*capacitor|capacitor .*discharge|capacitor .*charging|time constant|exponential discharge',
    '6.2.1': r'field lines|spherical charge|electric field',
    '6.2.2': r'Coulomb.s law|electrostatic force|force between .*charge',
    '6.2.3': r'uniform electric field|parallel (?:conducting )?plates|parallel metal plates',
    '6.2.4': r'electric potential|equipotential',
    '6.3.1': r'flux density|force .*current.carrying|magnetic field',
    '6.3.2': r'charged particl\w* .*magnetic|electron .*magnetic field|cyclotron|velocity selector',
    '6.3.3': r'Faraday|Lenz|magnetic flux linkage|electromagnetic induction|induced e\.?m\.?f|transformer|solenoid',
    '6.4.1': r'Rutherford|alpha scattering|isotope|nucleon number|atomic nucleus',
    '6.4.2': r'quark|lepton|hadron|baryon|meson|antiparticle|annihilat\w*|pair produc\w*|positron|neutrino',
    '6.4.3': r'radioactiv\w*|activity of .*source|decay constant|half.life|count rate|gamma photons|alpha particl\w*|beta decay|background count',
    '6.4.4': r'fission|fusion|mass defect|binding energy|chain reaction',
    '6.5.1': r'X.ray|X.radiation|attenuation|Compton|contrast material|computed tomography|Hounsfield',
    '6.5.2': r'gamma camera|technetium|tracer|PET scan|medical imaging|collimator',
    '6.5.3': r'ultrasound|acoustic impedance|piezoelectric|ultrason\w*',
}


def keywords(topic):
    return {code: re.compile(rf'\b(?:{rx})\b', re.I) for code, rx in topic.items()}


TABLES = {'H420': keywords(BIOLOGY), 'H556': keywords(PHYSICS)}


def sections_for(config, paper, prompt, context, answer):
    """Return a conservative subject match, with practical skills where directly assessed."""
    table = TABLES[config['qualification_code']]
    allowed = set(config['components'][paper['component']]['modules'])
    scores = {}
    for code, pattern in table.items():
        if int(code[0]) not in allowed:
            continue
        prompt_hits = {m[0].lower() for m in pattern.finditer(prompt)}
        context_hits = {m[0].lower() for m in pattern.finditer(context)}
        answer_hits = {m[0].lower() for m in pattern.finditer(answer)}
        scores[code] = min(3, len(prompt_hits))*5 + min(2, len(context_hits))*2 + min(3, len(answer_hits))*4
    ranked = sorted(scores, key=lambda code: (-scores[code], code))
    if not ranked or scores[ranked[0]] < 5:
        return [], []
    primary = [ranked[0]]
    crossovers = [code for code in ranked[1:4] if scores[code] >= max(8, scores[ranked[0]]*.67)]
    return primary, crossovers

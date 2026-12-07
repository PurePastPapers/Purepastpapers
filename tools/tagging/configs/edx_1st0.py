SUBJECT = 'EDX_GCSE_STATS_1ST0'; STEM = 'EDX_1ST0'
OLD_RX = r'^EDX_GCSE_STATS_1ST0_\w+$'
SOURCE_NOTE = 'Pearson Edexcel GCSE Statistics (1ST0) specification topics 1-3 (both papers examine all content); questions tagged by keyword rules and a text model'
SECTIONS = [{'code': 'ST', 'title': 'Statistics', 'components': None, 'topics': [
 {'code': '1', 'title': 'The collection of data', 'points': [
  ('1A', 'Planning an investigation and the statistical enquiry cycle', r'hypothes|enquiry|investigat|plan|pilot|data handling cycle|problem.{0,20}specif'),
  ('1B', 'Types of data and sources of data', r'primary data|secondary data|discrete|continuous|qualitative|quantitative|categorical|ordinal|nominal|raw data|bivariate|explanatory|response variable|grouped data'),
  ('1C', 'Population and sampling methods', r'sampl|random sampl|simple random|random number|stratified|systematic|quota|cluster|opportunity|convenience|census|population|sampling frame|petersen|capture|recapture|bias'),
  ('1D', 'Collecting data: surveys, questionnaires and experiments', r'questionnaire|survey|interview|response box|leading question|experiment|control group|observation|extraneous|matched pair|data logging|cleaning|outlier.{0,20}remov')]},
 {'code': '2', 'title': 'Processing, representing and analysing data', 'points': [
  ('2A', 'Tabulation and charts: bar, pie, pictogram, stem-and-leaf, population pyramid', r'bar chart|pie chart|pictogram|stem and leaf|stem-and-leaf|two-way table|tally|population pyramid|choropleth|comparative pie|composite bar|dual bar|frequency table|frequency polygon|misleading|sketch'),
  ('2B', 'Histograms and cumulative frequency', r'histogram|frequency density|cumulative frequency|class width|ogive|unequal'),
  ('2C', 'Measures of central tendency', r'\bmean\b|median|\bmode\b|modal|average|weighted mean|estimate.{0,10}mean|midpoint'),
  ('2D', 'Measures of dispersion, box plots, outliers and skewness', r'\brange\b|interquartile|quartile|box plot|outlier|skew|percentile|decile|standard deviation|variance|spread|standardised score|\bz\b'),
  ('2E', 'Scatter diagrams, correlation and regression', r'scatter|correlation|spearman|pearson|product moment|line of best fit|regression|y\s*=\s*a\s*\+\s*bx|interpolat|extrapolat|\brank'),
  ('2F', 'Time series, moving averages and index numbers', r'time series|moving average|seasonal|trend|index number|chain base|weighted index|retail price index|\brpi\b|\bcpi\b|base year|crude rate|standardised rate|birth rate|death rate'),
  ('2G', 'Quality assurance and control charts', r'quality assurance|control chart|action limit|warning limit|target value')]},
 {'code': '3', 'title': 'Probability', 'points': [
  ('3A', 'Probability, tree and Venn diagrams', r'probabilit|tree diagram|venn|mutually exclusive|independent|sample space|expected|relative frequency|risk|conditional|at random|fair|biased|spinner|dice'),
  ('3B', 'Probability distributions: binomial and normal', r'binomial|normal distribution|bell|symmetrical|distribution')]}]}]

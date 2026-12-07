SUBJECT = 'BTEC_L3_BUS'; STEM = 'BTEC_L3_BUS'
OLD_RE = r'^BTEC_L3_BUS_(U\d+)$'
SOURCE_NOTE = 'BTEC Nationals Business Unit 3 Personal and Business Finance learning aims (Pearson specification); questions tagged by paper section, keyword rules and a text model'
SECTIONS = [{'code': 'U3', 'title': 'Unit 3: Personal and Business Finance', 'components': None, 'topics': [
 {'code': 'A', 'title': 'Personal finance', 'points': [
  ('A1', 'Functions and role of money; financial planning and budgeting', r'money|budget|income|expenditure|saving|life stage|financial plan|disposable|wage|salary|pension|tax|national insurance|payslip'),
  ('A2', 'Personal financial products and choosing them', r'current account|savings account|isa\b|bond|loan|overdraft|credit card|mortgage|insurance|interest|apr|aer|store card|payday|hire purchase|investment|shares'),
  ('A3', 'Consumer protection and financial institutions', r'consumer protection|financial conduct|fca\b|ombudsman|regulat|bank|building societ|credit union|insurer|advice|adviser|financial services compensation|identity theft|fraud|scam')]},
 {'code': 'B', 'title': 'Business finance', 'points': [
  ('B1', 'Accounting terms, costs, revenue and profit', r'fixed cost|variable cost|total cost|revenue|profit|capital expenditure|revenue expenditure|income|asset|liabilit|depreciation'),
  ('B2', 'Sources of business finance', r'source of finance|sources of finance|venture capital|crowdfund|share|retained profit|loan|overdraft|leasing|hire purchase|trade credit|debt factoring|grant|angel'),
  ('B3', 'Cash flow forecasts and break-even analysis', r'cash ?flow|forecast|break-?even|margin of safety|contribution'),
  ('B4', 'Investment appraisal', r'investment appraisal|payback|average rate of return|\barr\b|net present value|npv|discount'),
  ('B5', 'Financial statements and ratio analysis', r'statement of (comprehensive income|financial position)|income statement|balance sheet|ratio|gross profit margin|mark-?up|current ratio|liquid|acid test|return on capital|gearing|trade receivable|inventory turnover')]}]}]
_sec = lambda q: 'A' if (q.get('section') or '').startswith('Section A') else 'B' if (q.get('section') or '').startswith('Section B') else None
RESTRICT_FN = lambda q: {'A': ['U3_A1', 'U3_A2', 'U3_A3'], 'B': ['U3_B1', 'U3_B2', 'U3_B3', 'U3_B4', 'U3_B5']}.get(_sec(q))

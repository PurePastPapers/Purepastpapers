from _soc import SOC as SECTIONS
SUBJECT = 'AQA_GCSE_SOC_8192'; STEM = 'AQA_8192'
SOURCE_NOTE = 'AQA GCSE Sociology 8192 content areas; questions tagged by keyword rules and a text model'
_m = ['SOC_T2', 'SOC_T1']
RESTRICT = {('1', 'Section A'): ['SOC_F1'] + _m + ['SOC_O4'], ('1', 'Section B'): ['SOC_E1'] + _m,
            ('2', 'Section A'): ['SOC_C1'] + _m, ('2', 'Section B'): ['SOC_S1'] + _m}

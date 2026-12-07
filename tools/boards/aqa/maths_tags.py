"""DfE GCSE maths content tags for AQA 8300 archive parts.

Text model from tools/tagging/tag_gcse_maths.py (reviewed Edexcel 1MA1 and AQA 8300
tags, keyword rules in gcse_maths_rules.py), limited to codes the 8300 spec carries.
Parts this builder auto-tagged are left out of training.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/tagging"))

from textclf import build_model, clean, predict, questions, with_context  # noqa: E402
from gcse_maths_rules import RULES  # noqa: E402
TRAIN = ['EDX_GCSE_MATH_1MA1', 'AQA_GCSE_MATH_8300']  # as tools/tagging/tag_gcse_maths.py
code = re.compile(r'_([NARGPS]\d+)$')


class Tagger:
    def __init__(self, leaves):
        self.leaves = set(leaves)
        X, Y = [], []
        for sid in TRAIN:
            items = [q for q in questions(sid)
                     if (q.get("provenance") or {}).get("review_status") not in ("auto_tagged",)]
            for q, text in zip(items, with_context(items)):
                cs = [m.group(1) for i in q.get("primary_spec_points") or [] if (m := code.search(i))]
                cs = [c for c in cs if c in self.leaves]
                if cs and text:
                    X.append(text)
                    Y.append(cs[0])
        self.vec, self.clf = build_model(X, Y)
        self.rules = [(pat, lab) for pat, lab in RULES if str(lab) in self.leaves]

    def tags(self, text, stem=""):
        own = clean(text)
        full = own if not stem else own + " || " + clean(stem)[:160]
        labs, _conf, _basis = predict(self.vec, self.clf, [full], self.rules, [own])[0]
        return [lab for lab in labs if lab in self.leaves]

"""ExamKI shadows for EDX_1MA1_2022_NOVEMBER_3H: merges the per-part generators (edx_1ma1_2022_november_3h_a, edx_1ma1_2022_november_3h_b)."""
import importlib
P = "EDX_1MA1_2022_NOVEMBER_3H"
U = {}; SKIP = {}
for _p in ['a', 'b']:
    try:
        _m = importlib.import_module(f"edx_1ma1_2022_november_3h_{_p}")
    except ModuleNotFoundError:
        continue
    U.update(_m.U); SKIP.update(getattr(_m, "SKIP", {}))

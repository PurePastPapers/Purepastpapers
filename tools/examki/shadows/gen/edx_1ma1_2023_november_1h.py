"""ExamKI shadows for EDX_1MA1_2023_NOVEMBER_1H: merges the per-part generators (edx_1ma1_2023_november_1h_a, edx_1ma1_2023_november_1h_b)."""
import importlib
P = "EDX_1MA1_2023_NOVEMBER_1H"
U = {}; SKIP = {}
for _p in ['a', 'b']:
    try:
        _m = importlib.import_module(f"edx_1ma1_2023_november_1h_{_p}")
    except ModuleNotFoundError:
        continue
    U.update(_m.U); SKIP.update(getattr(_m, "SKIP", {}))

"""ExamKI shadows for EDX_9MA0_2021_NOVEMBER_31: merges the per-part generators (edx_9ma0_2021_november_31_a, edx_9ma0_2021_november_31_b)."""
import importlib
P = "EDX_9MA0_2021_NOVEMBER_31"
U = {}; SKIP = {}
for _p in ['a', 'b']:
    try:
        _m = importlib.import_module(f"edx_9ma0_2021_november_31_{_p}")
    except ModuleNotFoundError:
        continue
    U.update(_m.U); SKIP.update(getattr(_m, "SKIP", {}))

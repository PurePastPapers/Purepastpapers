"""ExamKI shadows for EDX_9MA0_2021_NOVEMBER_01: merges the per-part generators (edx_9ma0_2021_november_01_a, edx_9ma0_2021_november_01_b)."""
import importlib
P = "EDX_9MA0_2021_NOVEMBER_01"
U = {}; SKIP = {}
for _p in ['a', 'b']:
    try:
        _m = importlib.import_module(f"edx_9ma0_2021_november_01_{_p}")
    except ModuleNotFoundError:
        continue
    U.update(_m.U); SKIP.update(getattr(_m, "SKIP", {}))

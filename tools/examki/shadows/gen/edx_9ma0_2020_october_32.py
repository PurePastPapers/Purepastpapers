"""ExamKI shadows for EDX_9MA0_2020_OCTOBER_32: merges the per-part generators (edx_9ma0_2020_october_32_a, edx_9ma0_2020_october_32_b)."""
import importlib
P = "EDX_9MA0_2020_OCTOBER_32"
U = {}; SKIP = {}
for _p in ['a', 'b']:
    try:
        _m = importlib.import_module(f"edx_9ma0_2020_october_32_{_p}")
    except ModuleNotFoundError:
        continue
    U.update(_m.U); SKIP.update(getattr(_m, "SKIP", {}))

"""ExamKI shadows for EDX_9MA0_2024_JUNE_02: merges the per-part generators (edx_9ma0_2024_june_02_a, edx_9ma0_2024_june_02_b)."""
import importlib
P = "EDX_9MA0_2024_JUNE_02"
U = {}; SKIP = {}
for _p in ['a', 'b']:
    try:
        _m = importlib.import_module(f"edx_9ma0_2024_june_02_{_p}")
    except ModuleNotFoundError:
        continue
    U.update(_m.U); SKIP.update(getattr(_m, "SKIP", {}))

"""ExamKI shadows for EDX_9MA0_SAMPLE_03: merges the per-part generators (edx_9ma0_sample_03_a, edx_9ma0_sample_03_b)."""
import importlib
P = "EDX_9MA0_SAMPLE_03"
U = {}; SKIP = {}
for _p in ['a', 'b']:
    try:
        _m = importlib.import_module(f"edx_9ma0_sample_03_{_p}")
    except ModuleNotFoundError:
        continue
    U.update(_m.U); SKIP.update(getattr(_m, "SKIP", {}))

"""py_compile check for the patched experiment + solver + test files."""
import py_compile
import sys

FILES = [
    "workspace/exp_dinkelbach_ext.py",
    "workspace/qp_solver.py",
    "workspace/test_qp_solver.py",
]

ok = True
for f in FILES:
    try:
        py_compile.compile(f, doraise=True)
        print("OK   ", f)
    except py_compile.PyCompileError as e:
        ok = False
        print("FAIL ", f)
        print(e)

# sanity: confirm the three batch2 patches are present in the source
src = open("workspace/exp_dinkelbach_ext.py", "r", encoding="utf-8").read()
for needle in ["errs[1:]", "floor_dhat", "k_stop_flooraware", "D_hat_lb"]:
    print("has", repr(needle), "->", needle in src)

sys.exit(0 if ok else 1)

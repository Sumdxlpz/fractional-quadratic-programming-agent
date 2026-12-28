import importlib
import sys

print("python:", sys.version)
for pkg in ["numpy", "scipy", "cvxpy", "sympy"]:
    try:
        m = importlib.import_module(pkg)
        print(pkg, "OK", getattr(m, "__version__", "?"))
    except Exception as e:
        print(pkg, "MISSING", repr(e))

try:
    import cvxpy as cp
    print("cvxpy solvers:", cp.installed_solvers())
except Exception as e:
    print("cvxpy solver list failed:", repr(e))

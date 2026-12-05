import gurobipy as gp

from src.optimization.models.damodaran2004.instances import (
    example1 as damodaran_example1,
    random_instance as damodaran_random_instance,
)
from src.optimization.models.damodaran2004.model import solve as damodaran_solve
from src.optimization.models.liao2008 import (
    example1 as liao_example1,
    random_instance as liao_random_instance,
    solve as liao_solve,
)

_STATUS = {
    gp.GRB.OPTIMAL: "optimal",
    gp.GRB.SUBOPTIMAL: "suboptimal",
    gp.GRB.INFEASIBLE: "infeasible",
    gp.GRB.INF_OR_UNBD: "inf or unbd",
    gp.GRB.UNBOUNDED: "unbounded",
    gp.GRB.TIME_LIMIT: "time limit",
    gp.GRB.INTERRUPTED: "interrupted",
}

MODELS = [
    ("liao2008", liao_example1, liao_random_instance, liao_solve),
    ("damodaran2004", damodaran_example1, damodaran_random_instance, damodaran_solve),
]


def _fmt_jobs(jobs: list[int]) -> str:
    return "{" + ",".join(str(j) for j in jobs) + "}"


def _fmt_window(start: float, end: float) -> str:
    return f"[{start:g},{end:g})"


def _cases(example, random_instance):
    return [example()]# + [random_instance(8, d, seed=0) for d in ("I", "II", "III")]


def _print_results(results):
    """Print one summary + schedule block per (model, instance) result."""
    print()
    for model_name, inst, r, exc in results:
        label = f"{model_name}/{inst.name}"

        if exc is not None:
            print(f"{label}  |  ERROR  |  {type(exc).__name__}: {exc}\n")
            continue

        status = _STATUS.get(r.status, f"code {r.status}")
        cmax = f"{r.cmax:g}" if r.cmax is not None else "—"
        print(f"{label}  |  {status}  |  Cmax={cmax}  |  {r.runtime:.2f}s")

        if not r.batches:
            print("  (no feasible schedule)\n")
            continue

        print(f"  {'#':>2}  {'jobs':<16} {'M1 [start,end)':>16}  {'M2 [start,end)':>16}")
        print(f"  {'-' * 2}  {'-' * 16} {'-' * 16}  {'-' * 16}")
        for k, b in enumerate(r.batches, 1):
            m1 = _fmt_window(b.start[0], b.c[0])
            m2 = _fmt_window(b.start[1], b.c[1])
            print(f"  {k:>2}  {_fmt_jobs(b.jobs):<16} {m1:>16}  {m2:>16}")
        print()


def main():
    results = []
    for model_name, example, random_instance, solve in MODELS:
        for inst in _cases(example, random_instance):
            try:
                r = solve(inst, time_limit=60, verbose=True)
            except Exception as exc:  # keep going while a model is under construction
                results.append((model_name, inst, None, exc))
            else:
                results.append((model_name, inst, r, None))

    _print_results(results)


if __name__ == "__main__":
    main()

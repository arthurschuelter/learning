from functools import partial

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
from src.optimization.models.trindade2021.instances import (
    chen_instance as trindade_chen_instance,
    example_fig4 as trindade_example,
)
from src.optimization.models.trindade2021.model import solve as trindade_solve

_STATUS = {
    gp.GRB.OPTIMAL: "optimal",
    gp.GRB.SUBOPTIMAL: "suboptimal",
    gp.GRB.INFEASIBLE: "infeasible",
    gp.GRB.INF_OR_UNBD: "inf or unbd",
    gp.GRB.UNBOUNDED: "unbounded",
    gp.GRB.TIME_LIMIT: "time limit",
    gp.GRB.INTERRUPTED: "interrupted",
}


def trindade_random_instance(n: int, dist: str = "I", seed: int | None = None):
    """Chen et al. settings (p2 = U[1,20], B = 10) behind the I/II/III labels."""
    sizes = {"I": "s2", "II": "s3", "III": "s1"}[dist]  # small, large, mixed
    return trindade_chen_instance(n, "p2", sizes, seed)


FLOW_MODELS = [
    ("liao2008", liao_example1, liao_random_instance, liao_solve),
    ("damodaran2004", damodaran_example1, damodaran_random_instance, damodaran_solve),
]

BATCH_MODELS = [
    (f"trindade2021-{m}", trindade_example, trindade_random_instance,
     partial(trindade_solve, model=m))
    for m in ("milp1", "milp1+", "flow")
]


def _fmt_jobs(jobs: list[int]) -> str:
    return "{" + ",".join(str(j) for j in jobs) + "}"


def _fmt_window(start: float, end: float) -> str:
    return f"[{start:g},{end:g})"


def _cases(example, random_instance):
    return [example()]# + [random_instance(8, d, seed=0) for d in ("I", "II", "III")]


def _print_schedule(batches):
    """Print the batch table for a one-machine or two-machine schedule."""
    two_machines = isinstance(batches[0].c, tuple)
    heads = ("M1 [start,end)", "M2 [start,end)") if two_machines else ("[start,end)",)

    print(f"  {'#':>2}  {'jobs':<16}" + "".join(f" {h:>16} " for h in heads))
    print(f"  {'-' * 2}  {'-' * 16}" + "".join(f" {'-' * 16} " for _ in heads))
    for k, b in enumerate(batches, 1):
        spans = zip(b.start, b.c) if two_machines else [(b.start, b.c)]
        windows = "".join(f" {_fmt_window(s, e):>16} " for s, e in spans)
        print(f"  {k:>2}  {_fmt_jobs(b.jobs):<16}{windows}")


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
        line = f"{label}  |  {status}  |  Cmax={cmax}  |  {r.runtime:.2f}s"
        if hasattr(r, "build_time"):
            line += f"  (+{r.build_time:.2f}s build)"
        print(line)

        if not r.batches:
            print("  (no feasible schedule)\n")
            continue

        _print_schedule(r.batches)
        print()


def main():
    # Flow Models
    flow_results = []
    for model_name, example, random_instance, solve in FLOW_MODELS:
        for inst in _cases(example, random_instance):
            try:
                r = solve(inst, time_limit=60, verbose=True)
            except Exception as exc:  # keep going while a model is under construction
                flow_results.append((model_name, inst, None, exc))
            else:
                flow_results.append((model_name, inst, r, None))


    # Batch Models
    batch_results = []
    for model_name, example, random_instance, solve in BATCH_MODELS:
        for inst in _cases(example, random_instance):
            try:
                r = solve(inst, time_limit=60, verbose=True)
            except Exception as exc:  # keep going while a model is under construction
                batch_results.append((model_name, inst, None, exc))
            else:
                batch_results.append((model_name, inst, r, None))
    
    print("=== FLOW MODELS ===")
    _print_results(flow_results)
    
    print("=== BATCH MODELS ===")
    _print_results(batch_results)


if __name__ == "__main__":
    main()
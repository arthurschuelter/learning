import gurobipy as gp

from src.optimization.models.liao2008 import example1, random_instance, solve

_STATUS = {
    gp.GRB.OPTIMAL: "optimal",
    gp.GRB.SUBOPTIMAL: "suboptimal",
    gp.GRB.INFEASIBLE: "infeasible",
    gp.GRB.INF_OR_UNBD: "inf or unbd",
    gp.GRB.UNBOUNDED: "unbounded",
    gp.GRB.TIME_LIMIT: "time limit",
    gp.GRB.INTERRUPTED: "interrupted",
}


def _fmt_jobs(jobs: list[int]) -> str:
    return "{" + ",".join(str(j) for j in jobs) + "}"


def _fmt_window(start: float, end: float) -> str:
    return f"[{start:g},{end:g})"


def main():
    cases = [example1()] # + [random_instance(8, d, seed=0) for d in ("I", "II", "III")]

    results = []
    for inst in cases:
        r = solve(inst, time_limit=60, verbose=True)
        results.append((inst, r))

    print("\nLiao and Liao (2008)")
    for inst, r in results:
        status = _STATUS.get(r.status, f"code {r.status}")
        cmax = f"{r.cmax:g}" if r.cmax is not None else "—"
        print(f"{inst.name}  |  {status}  |  Cmax={cmax}  |  {r.runtime:.2f}s")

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


if __name__ == "__main__":
    main()

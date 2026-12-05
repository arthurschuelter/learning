from src.optimization.models.liao2004 import example1, random_instance, solve

if __name__ == "__main__":
    cases = [example1()] + [random_instance(8, d, seed=0) for d in ("I", "II", "III")]

    for inst in cases:
        r = solve(inst, time_limit=60)
        print(f"{inst.name:20} Cmax={r.cmax}  t={r.runtime:.2f}s  batches={r.batches}")
#!/usr/bin/env python3
"""Exact FT06 orientation replay. Python 3 standard library only.

Non-preemptive jobs, fixed machine routes, one operation per machine at a time.
An order fixes the relative order of all operations on every machine. The
earliest-start schedule realizes its minimum possible makespan if acyclic.
We count distinct orders, not distinct start-time schedules.
"""
from itertools import combinations, permutations, product
from functools import lru_cache
from collections import Counter
from time import perf_counter

# Fisher & Thompson (1963), FT06 / mt06; machines are zero-indexed.
# Numerical instance: https://github.com/tamy0612/JSPLIB/blob/master/instances/ft06
JOBS = (
    ((2,1),(0,3),(1,6),(3,7),(5,3),(4,6)),
    ((1,8),(2,5),(4,10),(5,10),(0,10),(3,4)),
    ((2,5),(3,4),(5,8),(0,9),(1,1),(4,7)),
    ((1,5),(0,5),(2,5),(3,3),(4,8),(5,9)),
    ((2,9),(1,3),(4,5),(5,4),(0,3),(3,1)),
    ((1,3),(3,3),(5,9),(0,10),(4,4),(2,1)),
)
OPS = tuple(op for job in JOBS for op in job)
N = len(OPS)
D = tuple(d for _,d in OPS)
MACHINES = tuple(tuple(i for i,(machine,_) in enumerate(OPS) if machine==m) for m in range(6))
PAIRS = tuple(pair for machine in MACHINES for pair in combinations(machine,2))
BASE = tuple(1 << (i+1) if i%6!=5 else 0 for i in range(N))

def bits(value):
    while value:
        low = value & -value
        yield low.bit_length()-1
        value ^= low

def graph_state(adj):
    """Return exact topological heads, tails and reachability; None if cyclic."""
    indeg = [0]*N
    for row in adj:
        for i in bits(row):
            indeg[i] += 1
    order = [i for i in range(N) if not indeg[i]]
    head = [0]*N
    for i in order:
        end = head[i]+D[i]
        for j in bits(adj[i]):
            if head[j]<end: head[j]=end
            indeg[j]-=1
            if indeg[j]==0: order.append(j)
    if len(order)!=N: return None
    tail = [0]*N
    reach = [0]*N
    for i in reversed(order):
        for j in bits(adj[i]):
            tail[i]=max(tail[i],D[j]+tail[j])
            reach[i]|=(1<<j)|reach[j]
    return head,tail,reach,max(h+d for h,d in zip(head,D))

def exact_orders(cap):
    """Enumerate *orders*, not alternative idle-time schedules, with makespan <= cap."""
    solutions={}
    nodes=0
    def visit(adj):
        nonlocal nodes
        nodes+=1
        while True:
            state=graph_state(adj)
            if state is None: return
            h,t,re,makespan=state
            if makespan>cap: return
            forced=[]
            choose=None
            score=None
            for a,b in PAIRS:
                if re[a]&(1<<b) or re[b]&(1<<a): continue
                # A before B requires a path through their durations.
                # This lower bound is necessary; failing it proves that order impossible.
                ab=h[a]+D[a]+D[b]+t[b]
                ba=h[b]+D[b]+D[a]+t[a]
                if ab>cap and ba>cap: return
                if ab>cap: forced.append((b,a))
                elif ba>cap: forced.append((a,b))
                else:
                    priority=(min(cap-ab,cap-ba),max(cap-ab,cap-ba),a,b)
                    if score is None or priority<score:
                        choose=(a,b)
                        score=priority
            if forced:
                adj=list(adj)
                for a,b in forced: adj[a]|=1<<b
                adj=tuple(adj)
                continue
            if choose is None:
                key=tuple(int(bool(re[b]&(1<<a))) for a,b in PAIRS)
                assert key not in solutions, "duplicate machine order"
                solutions[key]=tuple(h)
                return
            a,b=choose
            for u,v in ((a,b),(b,a)):
                child=list(adj)
                child[u]|=1<<v
                visit(tuple(child))
            return
    visit(BASE)
    return solutions,nodes

def validate_schedule(start, cap):
    """Independent literal job and machine replay, no graph closure used."""
    if len(start)!=N or min(start)<0 or any(s+d>cap for s,d in zip(start,D)):
        return False
    if any(start[i]+D[i]>start[i+1] for i in range(N) if i%6!=5):
        return False
    return all(start[a]+D[a]<=start[b] or start[b]+D[b]<=start[a] for a,b in PAIRS)

def projection(row,indices):
    return tuple(row[i] for i in indices)

def replay_machine_extensions(fixed):
    """Second enumeration: product of machine permutations + predecessor recursion.

    Conditioned on the fixed directions found in the complete first search.
    Unlike exact_orders(), this does not use cap pruning or transitive closure.
    """
    alternatives=[]
    for machine in MACHINES:
        constraints=[]
        for i,value in fixed.items():
            a,b=PAIRS[i]
            if a in machine:
                constraints.append((b,a) if value else (a,b))
        alternatives.append([
            order for order in permutations(machine)
            if all(order.index(a)<order.index(b) for a,b in constraints)
        ])
    results={}
    for orders in product(*alternatives):
        previous=[[] for _ in OPS]
        for i in range(N):
            if i%6: previous[i].append(i-1)
        for order in orders:
            for a,b in zip(order,order[1:]):
                previous[b].append(a)
        visiting=set()
        @lru_cache(None)
        def end(i):
            if i in visiting: raise ValueError("cycle")
            visiting.add(i)
            value=D[i]+max((end(j) for j in previous[i]),default=0)
            visiting.remove(i)
            return value
        try:
            finish=[end(i) for i in range(N)]
        except ValueError:
            continue
        start=tuple(f-d for f,d in zip(finish,D))
        makespan=max(finish)
        assert validate_schedule(start,makespan)
        key=tuple(int(start[b]+D[b]<=start[a]) for a,b in PAIRS)
        assert key not in results
        results[key]=makespan
    return results

def main():
    start=perf_counter()
    below,n54=exact_orders(54)
    optimum,n55=exact_orders(55)
    assert not below and optimum
    assert all(validate_schedule(s,55) for s in optimum.values())
    # Reconstruct each complete orientation independently from the start times.
    assert all(tuple(int(s[b]+D[b]<=s[a]) for a,b in PAIRS)==key
               for key,s in optimum.items())
    fixed=tuple(i for i in range(len(PAIRS)) if len({r[i] for r in optimum})==1)
    free=tuple(i for i in range(len(PAIRS)) if i not in fixed)
    actual={projection(row,free) for row in optimum}
    assert len(actual)==len(optimum), "projection lost distinct optimal orders"
    all_assignments=set(product((0,1), repeat=len(free)))
    pair_ids=tuple(combinations(range(len(free)),2))
    support2={ij:{projection(r,ij) for r in actual} for ij in pair_ids}
    missing_pairs=sum(4-len(support) for support in support2.values())
    pairwise={row for row in all_assignments if all(projection(row,ij) in support2[ij] for ij in pair_ids)}
    # Minimal triple conflict: no optimal completion has the triple,
    # even though all of its pairwise projections do have one.
    triple_conflicts=[]
    for ijk in combinations(range(len(free)),3):
        supported={projection(row,ijk) for row in actual}
        for vals in product((0,1),repeat=3):
            if vals in supported: continue
            if all((vals[a],vals[b]) in support2[(ijk[a],ijk[b])] for a,b in combinations(range(3),2)):
                triple_conflicts.append((ijk,vals))
    triplewise={row for row in pairwise if not any(projection(row,ijk)==vals for ijk,vals in triple_conflicts)}
    # Compare complete orientation sets, not just sizes.
    assert triplewise==actual
    # Second algorithm independently reconstructs all legal extensions of
    # the fixed optimum backbone, and checks that every optimum agrees.
    fixed_values={i:next(iter(optimum))[i] for i in fixed}
    extensions=replay_machine_extensions(fixed_values)
    assert len(extensions)==1152
    assert {row for row,cost in extensions.items() if cost==55}==set(optimum)
    assert min(extensions.values())==55
    cost_by_free={projection(row,free):cost for row,cost in extensions.items()}
    false_costs=Counter(cost_by_free[row] for row in pairwise-actual)
    assert false_costs=={56:4,57:8,62:2}
    assert (len(PAIRS),len(fixed),len(free),len(all_assignments),len(actual),missing_pairs,
            len(pairwise),len(triple_conflicts),len(triplewise))==(90,77,13,8192,53,53,67,7,53)
    print("OPTIMUM MAKESPAN                   55 (54 infeasible)")
    print(f"Flexible binary decisions          {len(free)}")
    print(f"All possible assignments           {len(all_assignments):,}")
    print(f"Optimal machine orders             {len(actual)}")
    print(f"Missing pairs (of {len(pair_ids)*4})            {missing_pairs}")
    print(f"Survive pairwise checks            {len(pairwise)}")
    print(f"Minimal three-way conflicts        {len(triple_conflicts)}")
    print(f"Survive pairs + triples            {len(triplewise)} (exact set match)")
    print("Pairwise false positives (makespan: count): " +
          ", ".join(f"{cost}: {count}" for cost,count in sorted(false_costs.items())))
    print(f"Independent replay: {len(extensions):,} legal machine extensions; optimal sets agree.")
    print(f"Replay: all {len(optimum)} optimal orders valid; search nodes {n54}+{n55}; {perf_counter()-start:.3f}s")
    # Give a concrete higher-order witness, not just aggregate counts.
    indices, values=triple_conflicts[0]
    print("\nOne minimal triple conflict (job.step, numbered from 1):")
    for label, i, v in zip("ABC",indices,values):
        a,b=PAIRS[free[i]]
        if v: a,b=b,a
        print(f"  {label}: J{a//6+1}.{a%6+1} before J{b//6+1}.{b%6+1}")
    def matching(parts):
        return sum(all(row[indices[i]]==values[i] for i in parts) for row in actual)
    print("Optimal orders respecting AB, AC, BC, ABC:",
          *(matching(q) for q in ((0,1),(0,2),(1,2),(0,1,2))))
    return optimum, free, actual, pairwise, triple_conflicts

if __name__=="__main__":
    main()

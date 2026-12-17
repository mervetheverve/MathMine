"""Finds piles that answer a job, for playing the sites in tests."""
from itertools import combinations


def answers(job):
    """Every set of piles that fills the job exactly, smallest first."""
    piles = range(len(job.rack))
    return [c for size in range(1, len(job.rack)+1) for c in combinations(piles, size)
            if job.start+sum(job.rack[i] for i in c) == job.need]


def solve(g):
    """Place piles that fit the current problem, if there is one."""
    m = g.sites[g.mode]
    if m.job:
        m.clear()
        for i in answers(m.job)[0]:
            m.toggle(g, i)

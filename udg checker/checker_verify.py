"""Exact verification of unit disk graph (UDG) representations.

A graph is a UDG if each vertex can be placed at a point in the plane so that
two vertices are joined by an edge exactly when their points are at distance
at most 1. (Equivalently: disks of radius 1/2 centred at the points
intersect or touch exactly for the edges.)

This module does not search for points. It only checks points you supply,
so it can be used to confirm a representation from any source.
"""
from fractions import Fraction
from itertools import combinations


def verify(points, edges):
    """Return True if the points represent the graph, otherwise False.

    Parameters
    ----------
    points : sequence of (x, y) pairs
        points[i] is the position of vertex i, so there is one pair for every
        vertex, including isolated ones. Coordinates may be strings such as
        "0.25", integers, Fractions or floats. A string means exactly the
        decimal written; a float means exactly its stored binary value.
    edges : iterable of (u, v) pairs
        Vertices are numbered from 0. The order within a pair does not matter.
        Each pair must join two different vertices that appear in points.

    A False result means only that these points do not work. It does NOT mean
    that the graph is not a UDG.

    Example
    -------
    >>> verify([("0.0", "0.0"), ("1.0", "0.0"), ("2.0", "0.0")], [(0, 1), (1, 2)])
    True
    """
    # Exact rational numbers, so that no rounding can change the answer.
    exact = [(Fraction(x), Fraction(y)) for x, y in points]

    # frozenset ignores order: (u, v) and (v, u) are the same edge.
    edge_set = {frozenset(e) for e in edges}

    # Check every pair of vertices, both edges and non-edges.
    for u, v in combinations(range(len(exact)), 2):
        dx = exact[u][0] - exact[v][0]
        dy = exact[u][1] - exact[v][1]

        # Compare the squared distance with 1, which avoids a square root.
        is_close = dx * dx + dy * dy <= 1

        # Close pairs must be edges, and distant pairs must not be.
        if is_close != (frozenset((u, v)) in edge_set):
            return False

    return True
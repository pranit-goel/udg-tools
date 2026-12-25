"""Search for a unit disk graph (UDG) representation of a graph.

Goal: place each vertex at a point in the plane so that two vertices are
joined by an edge exactly when their points are at distance at most 1.

Method: start from random points and give a penalty to every pair of vertices
that is too far apart (for an edge) or too close (for a non-edge). A numerical
optimiser then moves the points to reduce the total penalty. The result is
checked exactly. If the check fails, try again from new random points.

This is a heuristic: it can show that a graph IS a UDG, but it can never
show that a graph is NOT one.
"""
import time

import numpy as np
from scipy.optimize import minimize

from checker_verify import verify

# Settings. These affect speed and success rate, but not the correctness of a
# "UDG" answer, because every answer is checked exactly by verify().

# Maximum number of attempts, each from a new random starting layout.
N_RESTARTS = 1000
# Starting points are chosen uniformly in the square [0, BOUND] x [0, BOUND].
BOUND = 5.0
# Safety margins, applied to SQUARED distances. The optimiser aims slightly
# past the true threshold of 1, so that small numerical errors do not put a
# pair on the wrong side of it.
EPS_MIN = 1e-3      # non-edges: aim for squared distance >= 1 + EPS_MIN
EDGE_MARGIN = 1e-4  # edges:     aim for squared distance <= 1 - EDGE_MARGIN


class _Deadline(Exception):
    """Raised inside the optimiser when the time limit is reached."""


def penalty_and_gradient(z, I, J, is_edge):
    """Return the total penalty of a layout and its gradient.

    Parameters
    ----------
    z : array of length 2n
        Coordinates of all n vertices as [x0, y0, x1, y1, ...].
    I, J : integer arrays
        The k-th vertex pair is (I[k], J[k]).
    is_edge : boolean array
        is_edge[k] is True if the k-th pair is an edge.

    The penalty is zero exactly when every pair meets its target distance,
    including the safety margin.
    """
    points = z.reshape(-1, 2)          # one row (x, y) per vertex
    diff = points[I] - points[J]       # vector between the points of each pair
    d2 = np.sum(diff ** 2, axis=1)     # squared distance of each pair

    # How far each pair is from its target (0 if the target is met).
    violation = np.maximum(0, np.where(is_edge, d2 - 1 + EDGE_MARGIN, 1 + EPS_MIN - d2))

    # Gradient of violation**2 with respect to the first point of each pair is
    # coef * diff; for the second point it is the negative. The sign makes
    # gradient descent pull edges together and push non-edges apart.
    coef = 4 * violation * np.where(is_edge, 1.0, -1.0)
    grad = np.zeros_like(points)
    # np.add.at sums correctly when a vertex appears in many pairs.
    np.add.at(grad, I, coef[:, None] * diff)
    np.add.at(grad, J, -coef[:, None] * diff)

    return np.sum(violation ** 2), grad.ravel()


def search_representation(n, edges, timeout, seed=None):
    """Search for a unit disk representation of a graph.

    Parameters
    ----------
    n : int
        Number of vertices, numbered 0 to n-1.
    edges : iterable of (u, v) pairs
        The edges of the graph.
    timeout : float
        Time limit in seconds. It is checked between optimiser iterations,
        so the run may slightly exceed it.
    seed : int, optional
        Fixes the random starting layouts, to help reproduce a run.

    Returns
    -------
    (status, coordinates)
        "UDG": a representation was found and verified. coordinates[i] is the
            pair of decimal strings (x, y) for vertex i.
        "TIMEOUT": the time limit was reached. coordinates is None.
        "INCONCLUSIVE": all restarts failed. coordinates is None.

    Neither "TIMEOUT" nor "INCONCLUSIVE" means that the graph is not a UDG.
    """
    deadline = time.perf_counter() + timeout
    rng = np.random.default_rng(seed)

    # List every pair of vertices once, and mark which pairs are edges.
    edge_set = {frozenset(e) for e in edges}
    I, J = np.triu_indices(n, k=1)
    is_edge = np.array(
        [frozenset(pair) in edge_set for pair in zip(I.tolist(), J.tolist())], dtype=bool
    )

    # Called by the optimiser after each iteration, to enforce the time limit.
    def stop_at_deadline(_):
        if time.perf_counter() >= deadline:
            raise _Deadline

    BOUND = 2*np.ceil(np.sqrt(n))
    for _ in range(N_RESTARTS):
        if time.perf_counter() >= deadline:
            return "TIMEOUT", None

        start = rng.uniform(0, BOUND, 2 * n)  # random starting layout

        try:
            # L-BFGS-B is a gradient-based method. jac=True means that our
            # function returns the gradient along with the penalty.
            result = minimize(
                penalty_and_gradient, start, args=(I, J, is_edge), jac=True,
                method="L-BFGS-B", callback=stop_at_deadline,
                options={"maxiter": 2000, "ftol": 1e-15, "gtol": 1e-10},
            )
        except _Deadline:
            return "TIMEOUT", None

        # Convert to decimal strings first, so that the numbers we verify are
        # exactly the numbers we return.
        coords = [(repr(float(x)), repr(float(y))) for x, y in result.x.reshape(-1, 2)]
        if verify(coords, edges):
            return "UDG", coords

    return "INCONCLUSIVE", None

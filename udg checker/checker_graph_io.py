"""Reading graphs from text files."""


def read_graph(path):
    """Read a graph from a text file.

    File format
    -----------
    - The first non-blank line is the number of vertices, n.
    - Each following line is one edge "u v", two vertex numbers separated
      by spaces. Vertices are numbered 1 to n.
    - Blank lines are ignored. Comments are not supported.
    - A vertex that appears in no edge is an isolated vertex.
    - Listing an edge twice, or in both directions, is allowed.

    Example (a path on 3 vertices, plus 1 isolated vertex):

        4
        1 2
        2 3

    Parameters
    ----------
    path : str
        Location of the file.

    Returns
    -------
    n : int
        Number of vertices.
    edges : list of (u, v) pairs
        Vertices are renumbered 0 to n-1, so vertex 1 in the file is
        vertex 0 here. The example above gives (4, [(0, 1), (1, 2)]).

    Raises
    ------
    OSError
        If the file cannot be opened.
    ValueError
        If the file is empty or a line is invalid. The message gives the
        line number where possible.
    """
    # Split each non-blank line into words, remembering its line number
    # in the file for error messages.
    with open(path) as f:
        lines = [(number, line.split()) for number, line in enumerate(f, 1) if line.strip()]
    if not lines:
        raise ValueError("The file is empty.")

    # The first line must be a single positive whole number.
    number, first = lines[0]
    if len(first) != 1 or not first[0].isdecimal() or int(first[0]) < 1:
        raise ValueError(f"Line {number}: expected the number of vertices.")
    n = int(first[0])

    # Every other line must be a valid edge.
    edges = []
    for number, fields in lines[1:]:
        if len(fields) != 2 or not all(x.isdecimal() for x in fields):
            raise ValueError(f"Line {number}: expected an edge 'u v'.")
        u, v = int(fields[0]), int(fields[1])
        if not (1 <= u <= n and 1 <= v <= n):
            raise ValueError(f"Line {number}: vertices must be between 1 and {n}.")
        if u == v:
            raise ValueError(f"Line {number}: self-loops are not allowed.")

        # Convert from the file's numbering (from 1) to Python's (from 0).
        edges.append((u - 1, v - 1))
    return n, edges
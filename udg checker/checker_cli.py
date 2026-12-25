"""Command line interface: search for a unit disk graph representation.

Usage
-----
    udg graph.txt
    udg graph.txt --time-limit 300 --seed 1

Run "udg --help" for all options.
"""
import argparse

from checker_graph_io import read_graph
from checker_search import search_representation

# Shown to the user by "udg --help".
DESCRIPTION = """\
Search for a unit disk representation of a graph: one point per vertex, so
that two vertices are adjacent exactly when their points are at distance
at most 1.
"""

EPILOG = """\
input file:
  First line: the number of vertices n. Then one edge "u v" per line,
  with vertices numbered 1 to n.

results:
  UDG           a representation was found and checked exactly
  TIMEOUT       the time limit was reached
  INCONCLUSIVE  all attempts failed
  TIMEOUT and INCONCLUSIVE do NOT show that the graph is not a UDG.

example:
  udg graph.txt --time-limit 300 --seed 1
"""


def main():
    """Read the graph, run the search and print the result."""
    # RawDescriptionHelpFormatter keeps the line breaks in the text above.
    parser = argparse.ArgumentParser(
        description=DESCRIPTION,
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("graph", help="text file describing the graph")
    parser.add_argument("--time-limit", type=float, default=60,
                        help="maximum search time in seconds (default: 60)")
    parser.add_argument("--seed", type=int,
                        help="random seed, to help reproduce a run")
    args = parser.parse_args()

    # Report a missing or badly formatted file as a short message.
    try:
        n, edges = read_graph(args.graph)
    except (OSError, ValueError) as error:
        parser.error(str(error))  # prints the message and exits

    status, coords = search_representation(n, edges, args.time_limit, args.seed)

    print(status)
    if status == "UDG":
        # The coordinates are exact decimals: check them with exact
        # arithmetic (for example Fraction), not floating point.
        print("# vertex x y  (adjacent exactly when distance <= 1)")
        for vertex, (x, y) in enumerate(coords, 1):  # number from 1, as in the input
            print(vertex, x, y)
    else:
        print("No representation found. This does not show the graph is not a UDG.")


if __name__ == "__main__":
    main()

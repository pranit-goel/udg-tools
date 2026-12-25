# udg-checker

Checks whether a graph is a **unit disk graph** (UDG): can its vertices be
placed as points so that two are at distance at most 1 exactly when joined by
an edge?

## Setup (once)

1. Install Python 3.9 or newer from https://www.python.org/downloads/
   (on Windows, tick "Add Python to PATH" if asked).
2. Unzip the download and open a terminal in the `UDG checker` folder.
   - Windows: click the folder window's address bar, type `cmd`, press Enter.
   - Mac: open Terminal, type `cd `, drag the folder in, press Enter.
3. Run `python -m pip install .` (Mac or Linux: `python3 -m pip install .`).

## Run it

    udg graph.txt

The included `graph.txt` is a square. The first line is the number of vertices;
each other line is an edge. Edit it to check your own graph.

    4
    1 2
    2 3
    3 4
    1 4

## Extra choices

You never need these. Add them after the file name, in any order.

**Defaults:** the time limit is 60 seconds. There is no default seed: each run
makes new random choices unless you give `--seed`.

| What you want                             | Command                                                |
| ----------------------------------------- | ------------------------------------------------------ |
| Normal run (up to 60 seconds)             | `udg graph.txt`                                        |
| Stop sooner (10 seconds)                  | `udg graph.txt --time-limit 10`                        |
| Search longer (5 minutes)                 | `udg graph.txt --time-limit 300`                       |
| Repeat a run with the same random choices | `udg graph.txt --seed 1`                               |
| Try different random choices              | `udg graph.txt --seed 2`                               |
| Time limit and seed together              | `udg graph.txt --time-limit 300 --seed 1`              |
| Save the answer to a file                 | `udg graph.txt > result.txt`                           |
| Save, with both                           | `udg graph.txt --time-limit 300 --seed 1 > result.txt` |
| **See all options**                       | `udg --help`                                           |

A longer limit does not help if the program has already used all its attempts
(`INCONCLUSIVE`). Then try another seed. Saving replaces any old `result.txt`.

## Answers

- `UDG`: yes. Each following line is a vertex number, x and y.
- `TIMEOUT`: try a larger `--time-limit`.
- `INCONCLUSIVE`: try another `--seed`.

The last two do **not** mean the graph is not a UDG.

If `udg` is not found, type `python -m checker_cli` (Mac or Linux:
`python3 -m checker_cli`) in its place.

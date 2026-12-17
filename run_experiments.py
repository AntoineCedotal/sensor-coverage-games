import csv
import os
import time

import numpy as np

import sim # Import sim.py

GAMES = 10000

BASE_SEED = 20261123

# Make sure the folder for the results exists
os.makedirs("results", exist_ok = True)
OUT_FILE = "results/per_game.csv"

COLUMNS = ["experiment", "n", "m", "k", "dist", "game", "q_ci", "q_es", "qbest_ci", "qbest_es", "neq_ci", "neq_es"]

def list_all_settings():
    # Make the to-so list: one (experiment, n, m, k, dist) per setting
    settings = []

    # Experiment A: Vary the number of sensors
    for n in range(2, 9): # Number of sensors ranging from 2-8
        settings.append(("A", n, 2*n, 3, "uniform")) # experiment A, n = n, m = 2n, k = 3, dist = uniform

    # Experiment B: Vary k and m
    for k in (2, 3, 4): # Number of locations (targets) that cameras can see
        for m in (6, 9, 12, 18): # Number of locations (targets)
            settings.append(("B", 6, m, k, "uniform")) # experiment B, 6 sensors, # of targets, sensor range, dist = uniform

    # Experiment C: Vary the kind of target values
    for dist in sim.DISTRIBUTIONS: # Cycle through the different distributions
        settings.append(("C", 6, 12, 3, dist)) # experiment C, 6 sensors, 12 targets, range of 3, dist id unique

    return settings

def main():
    start_time = time.time()
    summary_rows = []

    with open(OUT_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(COLUMNS)

        # Each game is made here - then pulled through make game and analyze game after
        for (experiment, n, m, k, dist) in list_all_settings():

            # Each setting gets its own seed, so settings don't affect each other.
            # (Same seed recipe as before, so the games are exactly the same)

            seed = [BASE_SEED, ord(experiment), n, m, k, sim.DISTRIBUTIONS.index(dist)]
            rng = np.random.default_rng(seed)

            ci_scores = [] # Quality of each game under CI
            es_scores = [] # Quality of each game under ES

            for game_number in range(GAMES):
                values, reach = sim.make_game(n, m, k, rng, dist)
                result = sim.analyze_game(values, reach)

                ci_scores.append(result["q_ci"])
                es_scores.append(result["q_es"])

                writer.writerow([
                    experiment, n, m, k, dist, game_number,
                    result["q_ci"], result["q_es"],
                    result["qbest_ci"], result["qbest_es"],
                    result["neq_ci"], result["neq_es"],
                ])

            # Average over all the games
            avg_ci = sum(ci_scores) / len(ci_scores)
            avg_es = sum(es_scores) / len(es_scores)
            summary_rows.append((experiment, n, m, k, dist, avg_ci, avg_es))

            seconds = time.time() - start_time
            print("Done. ", experiment, " n = ", n, " m = ", m, " k = ", k, " dist = ", dist, " (%.0f seconds)" % seconds, flush = True)

    print("Finished. Results are in: ", OUT_FILE)
    print_summary(summary_rows)

def print_summary(summary_rows):
    print()
    print("AVERAGE QUALITY OF THE WORST STABEL ARRANGEMENT (per setting)")
    print("exp   n    m   k  values        CI      ES   ES - CI")
    for (experiment, n, m, k, dist, avg_ci, avg_es) in summary_rows:
        print("%-4s %2d %3d %2d %-11s %.3f %.3f %+.3f" % (experiment, n, m, k, dist, avg_ci, avg_es, avg_es - avg_ci))


if __name__ == "__main__":
    main()

import sys

import numpy as np

import sim # Import sim.py

# Checks that sim.py gives the right answers. Run it with:  python3 test.py
#
# 1. The two worst-case games from class give the known answers
# 2. A small game that I worked out by hand gives my numbers
# 3. sim.py agrees with a second, separately written version on 300 random games
# 4. 2,000 more random games: quality stays between 0 and 1, and an equilibrium always exists

TEST_SEED = 2026

# --- A slow, simple way to check sim.py ---
# This version is written separately from sim.py on purpose. It uses plain
# loops and no tricks, so it is easy to read and easy to trust.

def all_profiles(reach):
    # Write out every way the sensors can each pick one target they can see
    profiles = [[]]
    for targets in reach:
        longer = []
        for partial in profiles:
            for target in targets:
                longer.append(partial + [target])
        profiles = longer
    return profiles

def total_value(values, profile):
    # Add up the value of each watched target ONE time
    watched = set(profile)
    total = 0
    for target in watched:
        total = total + values[target]
    return total

def payoff(rule, values, profile, sensor):
    # What one sensor earns in this profile under the given rule
    if rule == "CI":
        return total_value(values, profile)

    # Equal Share: my target's value divided by how many sensors watch it
    my_target = profile[sensor]
    sensors_on_it = profile.count(my_target)
    return values[my_target] / sensors_on_it

def stable(rule, values, reach, profile):
    # True if no single sensor can earn more by switching to another target
    for sensor in range(len(profile)):
        current = payoff(rule, values, profile, sensor)

        for other_target in reach[sensor]:
            changed = list(profile)
            changed[sensor] = other_target

            if payoff(rule, values, changed, sensor) > current + sim.EPS:
                return False
    return True

def slow_analyze(values, reach):
    # Same job as sim.analyze_game, done the slow way
    profiles = all_profiles(reach)

    best_total = 0
    for profile in profiles:
        total = total_value(values, profile)
        if total > best_total:
            best_total = total

    result = {}
    for rule in ("CI", "ES"):
        # Collect the stable profiles, then find the worst one
        stable_totals = []
        for profile in profiles:
            if stable(rule, values, reach, profile):
                stable_totals.append(total_value(values, profile))

        key = rule.lower()
        if best_total <= 0:
            # Every reachable target is worth 0, so nothing can go wrong
            result["q_" + key] = 1.0
        else:
            result["q_" + key] = min(stable_totals) / best_total
        result["neq_" + key] = len(stable_totals)
    return result

# --- Reporting ---
def check(name, got, expected):
    # Print PASS or FAIL for one number. Returns True when they match
    ok = abs(got - expected) < 1e-9
    if ok:
        print("   PASS  %s: got %.6f, expected %.6f" % (name, got, expected))
    else:
        print("   FAIL  %s: got %.6f, expected %.6f" % (name, got, expected))
    return ok

def main():
    all_ok = True

    # --- Test 1: the worst-case games from class ---
    print("1. Worst-case games from class")

    # Common Interest: 2 sensors, 3 targets worth 1, 1, 0.
    # Sensor 1 sits on a target worth 1 and sensor 2 sits on the target worth 0.
    # Neither can raise the team total by moving, so this is stable.
    # It covers 1, but the best profile covers 2, so quality = 1/2.
    values = [1, 1, 0]
    reach = np.array([[0, 1], [1, 2]])
    result = sim.analyze_game(values, reach)
    all_ok = check("Common Interest worst case (1/2)", result["q_ci"], 0.5) and all_ok

    # Equal Share: n sensors. Targets 0 to n-1 are worth 1/n and target n is worth 1.
    # Sensor i can see target n and its own target i.
    # All sensors on target n is stable (each earns 1/n either way) and covers 1.
    # The best profile covers 2 - 1/n, so quality = n / (2n - 1).
    for n in range(2, 7):
        values = []
        for target in range(n):
            values.append(1.0 / n)
        values.append(1.0)

        reach = []
        for sensor in range(n):
            reach.append([n, sensor])
        reach = np.array(reach)

        result = sim.analyze_game(values, reach)
        name = "Equal Share worst case, n = %d (n/(2n-1))" % n
        all_ok = check(name, result["q_es"], n / (2 * n - 1)) and all_ok

    # --- Test 2: a small game worked out by hand ---
    print("2. Small game worked out by hand")

    # Targets: A = 2, B = 4, C = 1, D = 7  (numbered 0, 1, 2, 3)
    # Sensor 1 sees A and D. Sensor 2 sees A and C. Sensor 3 sees B and D.
    # That makes 2 * 2 * 2 = 8 profiles. The best covers 13 (D, A, B).
    # Common Interest has 2 stable profiles, and the worst covers 10 (A, C, D), so 10/13.
    # Equal Share has 1 stable profile, the best one, so quality = 1.
    values = [2, 4, 1, 7]
    reach = np.array([[0, 3], [0, 2], [1, 3]])
    result = sim.analyze_game(values, reach)
    all_ok = check("Common Interest quality (10/13)", result["q_ci"], 10 / 13) and all_ok
    all_ok = check("Equal Share quality", result["q_es"], 1.0) and all_ok
    all_ok = check("Common Interest stable profiles", result["neq_ci"], 2) and all_ok
    all_ok = check("Equal Share stable profiles", result["neq_es"], 1) and all_ok

    # --- Test 3: sim.py against the slow version on random games ---
    print("3. sim.py against the slow version on 300 random games")
    rng = np.random.default_rng(TEST_SEED)

    games_tested = 0
    games_that_differ = 0

    for dist in sim.DISTRIBUTIONS: # 5 distributions x 60 games = 300 games
        for game_number in range(60):
            # Small games, so the slow version finishes quickly
            n = int(rng.integers(2, 6))
            k = int(rng.integers(2, 4))
            m = int(rng.integers(max(k, 3), 9))

            values, reach = sim.make_game(n, m, k, rng, dist)
            from_sim = sim.analyze_game(values, reach)
            slow = slow_analyze(values, reach)
            games_tested = games_tested + 1

            differs = False
            for key in ("q_ci", "q_es"):
                if abs(from_sim[key] - slow[key]) > 1e-9:
                    differs = True
            for key in ("neq_ci", "neq_es"):
                if from_sim[key] != slow[key]:
                    differs = True
            if differs:
                games_that_differ = games_that_differ + 1

    if games_that_differ == 0:
        print("   PASS  %d random games, 0 mismatches" % games_tested)
    else:
        print("   FAIL  %d random games, %d mismatches" % (games_tested, games_that_differ))
        all_ok = False

    # --- Test 4: basic sanity on lots of random games ---
    print("4. 2,000 more random games: quality in [0, 1] and an equilibrium exists")
    problems = 0

    for game_number in range(2000):
        n = int(rng.integers(2, 7))
        values, reach = sim.make_game(n, 2 * n, 3, rng, "uniform")
        result = sim.analyze_game(values, reach)

        # Quality is a worst total divided by the best total, so it is between 0 and 1
        for key in ("q_ci", "q_es"):
            if result[key] < 0 or result[key] > 1 + 1e-9:
                problems = problems + 1

        # Both rules must have at least one stable profile
        for key in ("neq_ci", "neq_es"):
            if result[key] < 1:
                problems = problems + 1

    if problems == 0:
        print("   PASS  2000 random games, 0 problems")
    else:
        print("   FAIL  2000 random games, %d problems" % problems)
        all_ok = False

    # --- Finish ---
    print()
    if all_ok:
        print("ALL TESTS PASSED")
    else:
        print("SOME TESTS FAILED")
        sys.exit(1)


if __name__ == "__main__":
    main()

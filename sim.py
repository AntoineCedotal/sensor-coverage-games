import itertools

import numpy as np

EPS = 1e-12

# --- Making a random game ---
DISTRIBUTIONS = ("uniform", "exponential", "pareto", "jackpot", "binary")

def draw_values(m, rng, dist = "uniform"):
    # Give each of the m targets a random value
    if dist == "uniform":
        return rng.random(m)
    if dist == "exponential":
        return rng.exponential(1.0, m)
    if dist == "pareto":
        return rng.pareto(1.5, m) + 1.0
    if dist == "jackpot":
        values = rng.random(m)
        lucky_target = rng.integers(m)
        values[lucky_target] = values[lucky_target] * 10.0
        return values
    if dist == "binary":
        return rng.integers(0, 2, m).astype(float)
    raise ValueError("Unknown Distribution: " + dist)

def make_game(n, m, k, rng, dist = "uniform"):
    # Builds the "Reach Table": Which targets each sensor can see
    values = draw_values(m, rng, dist)

    reach = []
    for sensor in range(n):
        # Pick k different targets for this sensor
        its_targets = rng.choice(m, size = k, replace = False)
        reach.append(list(its_targets))

    # Returns target values, and the reach array
    return values, np.array(reach)

# --- Scoring a profile ---
def team_total(profile, values):
    # Add up the values of every target that is watched at least once
    total = 0
    for target in set(profile):
        total = total + values[target]
    
    return total

def my_share(profile, sensor, values):
    # Equal Share payoff: My target's value divided by how many watch it
    target = profile[sensor]
    how_many_watching = profile.count(target)

    return values[target] / how_many_watching

def after_switch(profile, sensor, new_target):
    # Return a copy of the profile where ONE sensor picked a different target
    new_profile = list(profile)
    new_profile[sensor] = new_target

    return tuple(new_profile)

# --- Testing profile stability ---
def is_stable(profile, reach, values, rule):
    # True if no sensor can improve by changing its own pick
    # Rule is CI (Common Interest) or ES (Equal Share)
    for sensor in range(len(reach)):
        # How happy is the sensor right now
        if rule == "CI":
            happy_now = team_total(profile, values)
        else:
            happy_now = my_share(profile, sensor, values)

        # Testing target swithing
        for new_target in reach[sensor]:
            new_profile = after_switch(profile, sensor, new_target)

            if rule == "CI":
                happy_after = team_total(new_profile, values)
            else:
                happy_after = my_share(new_profile, sensor, values)

            if happy_after > happy_now + EPS:
                return False
    return True

# --- Put it all together ---
def quality(stable_profiles, best_total, values):
    # Return (worst quality, best quality, how many stable profiles)
    if best_total <= 0:
        # Each reachable target is worth 0, so nothing can go wrong
        return 1.0, 1.0, len(stable_profiles)

    # Loop through every profile and add it to totals
    totals = []
    for profile in stable_profiles:
        totals.append(team_total(profile, values))

    # Calculate the worst and best quality scores
    worst = min(totals) / best_total
    best = max(totals) / best_total

    return worst, best, len(stable_profiles)

def analyze_game(values, reach):
    # Find the stable profiles under both rules and report their quality

    # Step 1: Write out every possible profile
    all_profiles = list(itertools.product(*reach))

    # Step 2: Find the best possible team totals
    best_total = 0
    for profile in all_profiles:
        total = team_total(profile, values)
        if total > best_total:
            best_total = total

    # Step 3: Collect the stable profiles under each rule
    stable_ci = []
    stable_es = []
    for profile in all_profiles:
        if is_stable(profile, reach, values, "CI"):
            stable_ci.append(profile)
        if is_stable(profile, reach, values, "ES"):
            stable_es.append(profile)

    # Step 4: Turn those lists into quality numbers
    q_ci, qbest_ci, neq_ci = quality(stable_ci, best_total, values)
    q_es, qbest_es, neq_es = quality(stable_es, best_total, values)

    return {
        "q_ci": q_ci, "qbest_ci": qbest_ci, "neq_ci": neq_ci,
        "q_es": q_es, "qbest_es": qbest_es, "neq_es": neq_es,
        "best_total": float(best_total)
    }

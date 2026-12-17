# Pseudocode

# ----------- run_experiments.py --------------------------------

import files


def main():
    Start timer and create rows

    Open file for writing output

    for (experiment, n, m, k, dist) in list_all_setting(): # Creates a for loop for all the variables
        generate a "unique" seed for each setting
        generate rng numbers

        create the quality array

        for games in 10000:
            """START"""
            'Run Make Game' (using given variables) --- rng is the randomiser that assignes targets and values
            'Run Analyze game' to get results ---

            add the results of q_ci and q_es to the scores array

            Write the profile results into the file

        average all the gaames
        append to summary

    finish

def print_summary():
    print the summary

if __main__():
    main()

# ----------- sim.py -------------------------------------------

imports

EPS # Stupid number because floats dumb

Distributions list

def draw_values(m, rng, dist = uniform):
    given the form of distribution:
        generate random numbers that fit
        (these are values for the targets)

def make_game(n, m, k, rng, dist = uniform):
    'Calls draw_values' to assign target values

    Assign sensor sight according to k
    returns sight map

def team_total():
    calculates total value of seen cameras

def my_share():
    calculates equal share value by looking at the profile

def after_switch():
    creates new profile with the change
    (no testing done to see if stable, just worked)

def is_stable():
    for sensors in reach:
        set the current happy now
        'call team total'
        'call my share'

        create new happys
        'call team total'
        'call my share'

        if happynew > happynow
            equilibrium = false
            return false
    return true

def quality():
    if besttotal<=0:
        return 1 = perfect

    if not perfect
    totals[]
    for profiles in stable
        add profile to list

    worst = minTotal / best # besttotal comes from analyze
    bset = maxTotals / best

def analyzegame():
    list all profiles

    find best total

    'run is stable' for CI
    'run is stable' for ES

    'run quality'

    return quality numbers to run_experiments

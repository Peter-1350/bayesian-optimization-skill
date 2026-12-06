"""Offline replay evaluator for the example runner config.

A real evaluator is a black box: it takes one point as a list of floats and
returns one scalar. This one is a smooth 2-D peak so `--mode optimize` can be
exercised without any lab or simulation.
"""


def score(point):
    x1, x2 = point
    return 0.6 - ((x1 - 0.5) ** 2 + (x2 - 0.55) ** 2)

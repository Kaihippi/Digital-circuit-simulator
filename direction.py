"""Facing/direction helper used throughout the simulator.

A component's "direction" is which way it's facing on the grid, and it
drives both how its artwork is rotated (see window.py) and which
neighbouring tiles it's allowed to connect to (see the various
`get_input_direction()`/`get_output_direction()` implementations).

Directions are represented as small (x, y) tuples rather than an enum -
this lets `flip_direction()` compute the opposite direction with simple
arithmetic, and lets components compare "is this neighbour's output
direction the same as one of my accepted input directions?" with plain
tuple equality/membership checks (see e.g. One_in_one_port.connect()).
"""

# This is in a sense "construct",
# primitive direction "classlet" that is actually
# very much needed elsewhere


# Directions are actually tuples
NORTH = (1, -1)
SOUTH = (-1, 1)
EAST = (1, 1)
WEST = (-1, -1)


# Does what is says like the rest of these functions
def rotate_90_degrees_right(direction):
    """Returns the direction 90 degrees clockwise from `direction`."""

    if(direction == NORTH):
        return(EAST)
    elif(direction == EAST):
        return(SOUTH)
    elif(direction == SOUTH):
        return(WEST)
    else:
        return(NORTH)


def rotate_90_degrees_left(direction):
    """Returns the direction 90 degrees counter-clockwise from `direction`."""

    if(direction == NORTH):
        return(WEST)
    elif(direction == WEST):
        return(SOUTH)
    elif(direction == SOUTH):
        return(EAST)
    else:
        return(NORTH)


def flip_direction(direction):
    """Returns the opposite direction (e.g. NORTH -> SOUTH), by negating
    both components of the direction tuple."""
    return( tuple(map(lambda x: x*(-1), direction)) )

"""Turning wire: passes current out to the left of the direction it faces."""

import One_in_one_out_wire
import direction


# Class for turn-left wire, inherits One_in_one_out_wire class
class Wire_3(One_in_one_out_wire.One_in_one_out_wire):


    ### INIT ###


    def __init__(self, name, direction):

        super().__init__(name, direction)
        return


    ### INIT END ###
    ### GETTERS ###


    ### THIS outputs to the left where this points
    def get_output_direction(self):
        return( [direction.rotate_90_degrees_left(self.direction)] )


    ### GETTERS END ###

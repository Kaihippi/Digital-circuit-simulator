"""Turning wire: passes current out to the right of the direction it faces."""

import One_in_one_out_wire
import direction


# Class for turnn-right wire, , inherits One_in_one_out_wire class
class Wire_2(One_in_one_out_wire.One_in_one_out_wire):


    ### INIT ###


    def __init__(self, name, direction):

        super().__init__(name, direction)
        return


    ### INIT END ###
    ### GETTERS ###


    # This outputs to right where this points
    def get_output_direction(self):
        return( [direction.rotate_90_degrees_right(self.direction)] )


    ### GETTERS END ###

"""Straight wire: passes current straight through, same direction it faces."""

import One_in_one_out_wire
import direction


# Class for straight wire, inherits One_in_one_out_wire class
class Wire_1(One_in_one_out_wire.One_in_one_out_wire):


    ### INIT ###


    def __init__(self, name, direction):

        super().__init__(name, direction)
        return


    ### INIT END ###
    ### GETTERS ###


    # This putputs straight forward
    def get_output_direction(self):
        return( [self.direction] )


    ### GETTERS END ###

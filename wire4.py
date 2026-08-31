"""Splitting wire: feeds the same current out to both sides at once.

Unlike Wire_1/2/3, this inherits directly from Wire (not
One_in_one_out_wire) since it has two output directions rather than
one."""

import wire
import direction


# Class for splitting wires, inherits wire class
class Wire_4(wire.Wire):


    ### INIT ###


    # NAME, direction -> see component class
    def __init__(self, name, direction):

        super().__init__(name, direction)
        return


    ### INIT END ###
    ### GETTERS ###


    # Actually the most interesting port in this sense, has two outputs
    # The outputs point into sides of the port's direction
    def get_output_direction(self):
        return( [direction.rotate_90_degrees_right(self.direction), \
                direction.rotate_90_degrees_left(self.direction)] )


    ### GETTERS END

"""Fixed input that is permanently off."""

import switch
import direction


# class for off-constant port, inherits switch-class
class Const_off(switch.Swicth):


    ### INIT ###

    # name, direction -> see component class
    # state and output set Off(0/False) as this is class of constant off
    def __init__(self, name, direction):
        super().__init__(name, direction)
        self.state = False
        self.output = False
        return


    ### INIT END ###
    ### GETTERS ###


    def get_output(self):
        return(self.state)


    # Same direction where this oints
    def get_output_direction(self):
        return( [self.direction] )


    ### GETTERS END ###

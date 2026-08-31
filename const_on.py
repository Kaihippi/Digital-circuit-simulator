"""Fixed input that is permanently on."""

import switch
import direction


# class for on-constant port, inherits switch-class
class Const_on(switch.Swicth):


    ### INIT ###


    # name, direction -> see component class
    # state and output set On(1/True) as this is class of constant on
    def __init__(self, name, direction):
        super().__init__(name, direction)
        self.state = True
        self.output = True
        return


    ### INIT END ###
    ### GETTERS ###


    def get_output(self):
        return(self.state)

    # Same direction where this oints
    def get_output_direction(self):
        return( [self.direction] )


    ### GETTERS END ###

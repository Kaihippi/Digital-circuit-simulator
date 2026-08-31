"""OR gate: state is True when either input is True.

Unlike AND, a lone connected input is enough to drive the output (see
update_state()) - only being fully disconnected on both sides forces
this to False."""

import Two_in_one_port
import direction


# Class for OR-gate, inherits Two_in_one_port
class Or(Two_in_one_port.Two_in_one_port):


    ### INIT ###


    def __init__(self, name, direction):

        super().__init__(name, direction)
        return


    ### INIT END ###
    ### FUNCTIONS ###


    # Naturally -> any of the inputs on -> this on
    # otherwise -> this off
    def update_state(self):

        if(self.input1 != None and self.input2 != None):
            self.state = self.input1.get_output() or self.input2.get_output()
        elif(self.input1 != None):
            self.state = self.input1.get_output()
        elif(self.input2 != None):
            self.state = self.input2.get_output()
        else:
            self.state = False

        return


    ### FUNCTION END ###

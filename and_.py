"""AND gate: state is True only when both inputs are True."""

import Two_in_one_port
import direction

 
# Class for AND-gate, inherits Two_in_one_port-class
class And(Two_in_one_port.Two_in_one_port):


    ### INIT ###


    def __init__(self, name, direction):

        super().__init__(name, direction)
        return


    ### INIT END ###
    ### FUNCTIONS ###


    # Updates state followingly:
    # If both inputs output True (1) -> This takes state True (1)
    # Otherwise takes state False (0)
    def update_state(self):

        if(self.input1 != None and self.input2 != None):
            self.state = self.input1.get_output() and self.input2.get_output()
        else:
            self.state = False
        return


    ### FUNCTION END ###

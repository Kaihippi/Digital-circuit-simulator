"""XOR gate (exclusive or): state is True when exactly one input is
True (i.e. the two inputs disagree)."""

import Two_in_one_port
import direction


# Class for XOR-gate, inherits Two_in_one_port
class Xor(Two_in_one_port.Two_in_one_port):


    ### INIT ###


    def __init__(self, name, direction):

        super().__init__(name, direction)
        return


    ### INIT END ###
    ### FUNCTIONS ###


    # If one input in on and another off -> this on
    # otherwise -> this off
    def update_state(self):

        if(self.input1 != None and self.input2 != None):
            self.state = ( not self.input1.get_output() and self.input2.get_output() ) or \
                         ( self.input1.get_output() and not self.input2.get_output() )
        elif(self.input1 != None):
            self.state = self.input1.get_output()
        elif(self.input2 != None):
            self.state = self.input2.get_output()
        else:
            self.state = False

    ### FUNCTION END ###

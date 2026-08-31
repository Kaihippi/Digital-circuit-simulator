"""NXOR gate (NOT XOR, i.e. XNOR / "both or nothing"): state is True
when both inputs agree (both True or both False).

Defaults to True when unconnected (negation of XOR's False default),
matching the NAND/NOR pattern above."""

import Two_in_one_port
import direction


# Class for NXOR-gate, inherits the Two_in_one_port
class Nxor(Two_in_one_port.Two_in_one_port):


    ### INIT ###


    # Again for name, direction -> see component class
    # Initialized as state and output on as no connection -> thus on
    def __init__(self, name, direction):

        super().__init__(name, direction)
        self.state = True
        self.output = True
        return


    ### INIT END ###
    ### FUNCTIONS ###


    # This: on if given inputs are same, otherwise this off
    def update_state(self):

        if(self.input1 != None and self.input2 != None):
            self.state = not( ( not self.input1.get_output() and self.input2.get_output() ) or \
                         ( self.input1.get_output() and not self.input2.get_output() ) )
        elif(self.input1 != None):
            self.state = not(self.input1.get_output())
        elif(self.input2 != None):
            self.state = not(self.input2.get_output())
        else:
            self.state = True


    ### FUNCTION END ###

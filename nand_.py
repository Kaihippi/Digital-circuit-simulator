"""NAND gate (NOT AND): state is False only when both inputs are True.

Note the "no inputs connected" default is True here (see __init__ and
update_state()) - unlike AND, whose unconnected default is False -
because NAND is defined as the negation of AND, and an unconnected AND
would read as False."""

import Two_in_one_port
import direction


# Class for NAND-gate, inherits Two_in_one_port
class Nand(Two_in_one_port.Two_in_one_port):


    ### INIT ###

    # name, direction -> See component class
    # Noteworthy: spawns with state and output as true, as if
    # both inputs off -> state true
    def __init__(self, name, direction):

        super().__init__(name, direction)
        self.state = True
        self.output = True
        return

 
    ### INIT END ###
    ### FUNCTIONS ###


    # Updates state followingly:
    # This is anti-AND -> if both inputs on -> change state off
    # otherwise -> change state on
    def update_state(self):

        if(self.input1 != None and self.input2 != None):
            self.state = not(self.input1.get_output() and self.input2.get_output())
        else:
            self.state = True
        return

    ### FUNCTION END ###

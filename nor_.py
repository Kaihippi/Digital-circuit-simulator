"""NOR gate (NOT OR): state is True only when neither input is True.

Like NAND, defaults to True when unconnected, since it's defined as the
negation of OR (whose unconnected default is False)."""

import Two_in_one_port
import direction


# Class for NOR-gate, inherits Two_in_one_port_class
class Nor(Two_in_one_port.Two_in_one_port):


    ### INIT ###


    # name, direction -> see component class
    # Note, on if no inputs taken -> spawns on
    def __init__(self, name, direction):

        super().__init__(name, direction)
        self.state = True
        self.output = True
        return


    ### INIT END ###
    ### FUNCTIONS ###


    # Anti-or:
    # If neither inputs on -> set on
    # otherwise -> set off
    def update_state(self):

        if(self.input1 != None and self.input2 != None):
            self.state = not(self.input1.get_output() or self.input2.get_output())
        else:
            self.state = True

        return


    ### FUNCTION END ###

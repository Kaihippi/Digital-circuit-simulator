"""YES gate: state simply mirrors the single input, unchanged.

Functionally a no-op buffer - included mainly to round out the set of
1-input gates and demonstrate the pattern (see the inline comment
below)."""

import One_in_one_port
import direction


# Class for YES-gate, inherits One_in_one_port
class Yes(One_in_one_port.One_in_one_port):


    ### INIT ###


    def __init__(self, name, direction):

        super().__init__(name, direction)
        return


    ### INIT END ###
    ### FUNCTIONS


    # Just passes the input into state
    def update_state(self):

        if(self.input1 != None):
            self.state = self.input1.get_output() # Yeah, pretty useless, just want to show the idea here
        else:
            self.state = False
        return


    ### FUNCTIONS END ###

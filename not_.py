"""NOT gate: state is the negation of its single input.

Defaults to True when unconnected - a NOT gate with nothing feeding it
is being asked to negate "nothing", which this codebase treats the same
way as negating a False input."""

import One_in_one_port
import direction


# Class for NOT-gate, inherits One_in_one_port class
class Not(One_in_one_port.One_in_one_port):


    ### INIT ###


    # name, direction -> see component class
    # Noteworthy, this class initializes as state on and output on as
    # NOT gate negates input -> negative (or no) input -> not gate pushes
    # on
    def __init__(self, name, direction):

        super().__init__(name, direction)
        self.output = True
        self.state = True
        return


    ### INIT END ###
    ### FUNCTIONS


    # Negates the input
    def update_state(self):

        if(self.input1 != None):
            self.state = not( self.input1.get_output() )
        else:
            self.state = True
        return


    ### FUNCTIONS END ###

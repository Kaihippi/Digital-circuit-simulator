"""Base class for anything that behaves like a logic gate.

A Logicport takes one or more inputs and derives its own on/off state
from them; unlike Wire (see wire.py), a logic port's *output* is just
its own state (see update_output() below) rather than a pass-through of
whatever feeds it - the state computation is where the actual gate
logic (AND, OR, NOT, ...) lives, in each concrete subclass's
update_state().
"""

import component
import direction


# Abstract class for logicports, inherits component-class
# Logicports get input and pass input
class Logicport(component.Component):


    ### INIT ###


    # name, direction , state, output -> see component
    # input1 -> every logicport has at least one to connect with other
    def __init__(self, name, direction):

        super().__init__(name, direction)
        self.input1 = None
        return


    ### INIT END ###
    ### GETTERS ###
    # They get the information


    def get_output(self):
        return(self.output)


    def get_input1(self):
        return(self.input1)


    # Output direction always same for ports
    # that is their direction, given in list
    def get_output_direction(self):
        return( [self.direction] )


    # Get input direction(s) as all logicports must have one or more
    def get_input_direction(self):
        """Which neighbouring tile direction(s) this port accepts a
        connection from. Overridden by One_in_one_port (accepts from
        directly behind) and Two_in_one_port (accepts from the two
        sides)."""
        pass


    ### GETTERS END ###
    ### CHANGERS ###


    # Change input to another
    def change_input1(self, input):

        self.input1 = input
        return


    # Change output state
    def change_output(self, output):

        self.output = output
        return


    ### CHANGERS END ###
    ### INFORMATORS ###


    # Every logic port is connectable
    def connectable(self):
        return(True)


    # Every logicport connector
    def connector(self):
        return(True)


    # Every logicport has an output
    def has_output(self):
        return(True)


    ### INFORMATORS END ###
    ### FUNCTIONS ###


    # For logicports, they just take their state as their output
    def update_output(self):
        """Logic ports report their internal `state` as their `output`
        one tick after that state was computed - this one-tick delay is
        what gives the whole circuit a notion of "propagation time"
        (see Circuit.clock() / clock_outcome())."""

        self.output = self.state
        return


    # This varies from port to port
    def connect(self):
        """Attempts to attach a candidate neighbour as this port's
        input. Implemented differently depending on how many inputs the
        port accepts - see One_in_one_port.connect() and
        Two_in_one_port.connect()."""
        pass


    ### FUNCTIONS END ###

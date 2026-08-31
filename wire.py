"""Base class for all wires.

Wires are transparent: rather than computing their own state from an
internal rule the way a Logicport does, a wire's `state`/`output` is
just whatever its input is currently outputting. This is what "wires
carry current instantly" means in this simulator - see get_output(),
which reads straight through to the connected input rather than
returning a value that was computed in an earlier clock tick.
"""

import component
import direction


# Abstract class for all wires, inherits component class
# Wires get input and pass input
class Wire(component.Component):


    ### INIT ###


    # name, direction -> see component
    # input1 -> every wire is connectable, this is where the input comes
    def __init__(self, name, direction):

        super().__init__(name, direction)
        self.input1 = None
        return


    ### INIT END ###
    ### GETTERS ###
    # Nothing interesting here


    def get_input1(self):
        return(self.input1)


    def get_input_direction(self):
        return( [self.direction] )


    def get_output_direction(self):
        """Which direction(s) this wire feeds its output towards.
        Straight wires feed forward, turning wires feed to a side, and
        splitting wires feed both sides - see Wire_1/2/3/4."""
        pass


    # Note, when from wires are asked the output, they do not
    # actually refer to their state but ask from the previous port
    # the output -> the wires instantly pass the "current"
    def get_output(self):

        if(self.input1 != None):
            return(self.input1.get_output())
        else:
            return(False)


    ### GETTERS END ###
    ### CHANGERS ###
    # Nothing interesting


    def change_input1(self, input):

        self.input1 = input
        return


    ### CHANGERS END ###
    ### INFORMATORS ###


    # Every wire is connectable
    def connectable(self):
        return(True)


    # Every wire connector
    def connector(self):
        return(True)


    # Every wire has an output
    def has_output(self):
        return(True)


    ### INFORMATORS END ###
    ### FUNCTIONS ###


    # This again for sake of compatibility (many functions ask this)
    def update_state(self):

        if(self.input1 != None):
            self.state = self.input1.get_output()
        else:
            self.state = False
        return


    # Again, update output
    def update_output(self):

        if(self.input1 != None):
            self.output = self.input1.get_output()
        else:
            self.output = None


    # Connect wire
    def connect(self, port):
        """Tries to connect `port` (a (component, direction) tuple, see
        One_in_one_port.connect() for the full explanation of this
        pattern) as this wire's input."""

        if( port[0].connector() ):
            for dir in port[0].get_output_direction():
                if( dir in self.get_input_direction() and direction.flip_direction(port[1]) in self.get_input_direction() ):
                    self.input1 = port[0]
                    return(True)
        else:
            return(False)

        return(False)


    def reset_input(self):

        self.input1 = None
        return


    ### FUNCTIONS END ###

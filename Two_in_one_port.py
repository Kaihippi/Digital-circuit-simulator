"""Base class for two-input logic gates (AND, NAND, OR, NOR, XOR, NXOR)."""

import logicport
import direction


# Abstract class for logicports takingn two inputs and returning one,
# inherits logicport
class Two_in_one_port(logicport.Logicport):


    ### INIT ###


    # name, direction -> see component
    # Note here is input2 as well
    def __init__(self, name, direction):

        super().__init__(name, direction)
        self.input2 = None
        return


    ### INIT END ###
    ### GETTERS ###


    def get_input2(self):
        return(self.input2)


    # Inputs from two sides, turn right and left from port's own direction
    # This applies for all this kind of ports
    def get_input_direction(self):
        return( [direction.rotate_90_degrees_right(self.direction),\
                 direction.rotate_90_degrees_left(self.direction)] )


    ### GETTERS END ###
    ### FUNCTIONS ###


    # Function for connecting into this
    # candidate is a tuple, containing candidate port and its direction from this port
    # ind0: port, ind1: direction
    def connect(self, candidate):
        """Tries to connect `candidate` as one of this gate's two
        inputs. Same directional/eligibility checks as
        One_in_one_port.connect(), but on a match this fills `input1`
        first and `input2` second - so which physical neighbour ends up
        as input1 vs input2 depends on the order Circuit.connect() tries
        them in, not on anything semantic. Returns True if connected."""

        connected = False
        # Check if connector
        if( candidate[0].connector() ):
            # Check if candidate is suitable for connecting
            # This happens by checking if the output direction is ok as well as the placement
            # placement should be next to input side of this port
            for dir in candidate[0].get_output_direction():
                if( dir in self.get_input_direction() and direction.flip_direction(candidate[1]) in self.get_input_direction() ):
                    if( self.input1 == None ):
                        self.input1 = candidate[0]
                        connected = True
                    else:
                        self.input2 = candidate[0]
                        connected = True
            return(connected)

        else:
            return(False)


    # Null the inputs
    def reset_input(self):

        self.input1 = None
        self.input2 = None
        return


    ### FUNCTIONS END ###

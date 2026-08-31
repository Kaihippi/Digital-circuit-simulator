"""Base class for single-input logic gates (NOT, YES)."""

import logicport
import direction


# Abstract class for logicports takingn one input and returning one,
# inherits from logicport
class One_in_one_port(logicport.Logicport):


    ### INIT ###


    # name, direction -> see component
    def __init__(self, name, direction):

        super().__init__(name, direction)
        return


    ### INIT END ###
    ### GETTERS ###


    # Inputs are ok for directions pointing same direction as this port
    def get_input_direction(self):
        return( [(self.direction)] )


    ### GETTERS END ###
    ### FUNCTIONS ###


    # Function for connecting into this
    # candidate is a tuple, containing port and its direction from this port
    # ind0 = port, ind1 = direction
    def connect(self, port):
        """Tries to connect `port` as this gate's single input.

        `port` is a (component, direction_from_this_port) tuple, as
        built by Circuit.connect(). The connection only succeeds if:
          - the candidate is actually a connector (has an output), and
          - one of the candidate's output directions matches one of
            this port's accepted input directions, AND the candidate is
            positioned on the correct side (behind this port, relative
            to the direction it's facing) - checked by flipping the
            candidate's direction-from-this-port and requiring that to
            also be an accepted input direction.

        Returns True if the connection was made, False otherwise."""

        # Check if connector (candidate)
        if( port[0].connector() ):
            # Check if candidate is suitable for connecting
            # This happens by checking if the output direction is ok as well as the placement
            # placement should be next to input side of this port
            for dir in port[0].get_output_direction():
                if( dir in self.get_input_direction() and direction.flip_direction(port[1]) in self.get_input_direction() ):
                    self.input1 = port[0]
                    return(True)
        else:
            return(False)

        return(False)


    # Resets inputs
    def reset_input(self):

        self.input1 = None
        return


    ### FUNCTIONS END ###

"""Lightbulb: the "sink" component that visually shows whether current
is reaching it.

A bulb is connectable (it takes an input) but is not itself a
connector - nothing can chain off the far side of a bulb, since it has
no output direction and has_output() is False."""

import component
import direction


# Class for Lightbulb, inherits the component class
# Bulb cannot produce output (although it might have in code for
# sake of compatibility)
class Bulb(component.Component):


    ### INIT ###


    # name, direction -> see component
    # input -> bulb can have an input, starts with None as input, like all other components as well
    def __init__(self, name, direction):

        super().__init__(name, direction)
        self.input = None
        return


    ### INIT END ###
    ### GETTERS ###
    # Nothing too surprising


    def get_input(self):
        return(self.input)


    # Gets input directions as list (The accepted input directions to this port)
    # This accepts teh directions pointingn into same direction as this port points
    def get_input_direction(self):
        return( [self.direction] )


    ### GETTERS END ###
    ### CHANGERS ###
    # Nothing surprising here


    def change_input(self, input):

        self.input = input
        return


    ### CHANGERS END ###
    ### INFORMATORS ###


    # To Bulb can be connected
    def connectable(self):
        return(True)


    # The bulb cannot be connected to something else
    def connector(self):
        return(False)


    # Bulb does not have an output
    def has_output(self):
        return(False)


    ### INFORMATORS END ###
    ### FUNCTIONS ###


    # Updates its state by taking the output of a port connected to it
    def update_state(self):

        if(self.input == None):
            self.state = False
        else:
            self.state = self.input.get_output()
            return


    # Function for connecting into this
    # candidate is a tuple, containing candidate port and its direction from this port
    # ind0: port, ind1: direction
    def connect(self, port):
        """Tries to connect `port` as this bulb's input - same
        directional-matching pattern used throughout the component
        classes (see One_in_one_port.connect() for the full
        explanation)."""

        # Check if candidate can be used to connect
        if( port[0].connector() ):
            # Check if candidate is suitable for connecting
            # This happens by checking if the output direction is ok as well as the placement
            # placement should be next to input side of this port
            for dir in port[0].get_output_direction():
                if( dir in self.get_input_direction() and direction.flip_direction(port[1]) in self.get_input_direction() ):
                    self.input = port[0]
                    return(True)
        else:
            return(False)

        return(False)


    # Reset
    def reset_input(self):

        self.input = None
        return


    ### FUNCTIONS END ###

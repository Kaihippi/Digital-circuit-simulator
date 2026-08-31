"""Base class for the three "source" components: Const_on, Const_off,
and Switchable_switch.

Switches never take an input (connectable() is False) - they're always
the start of a signal path, either fixed (Const_on/off) or user-toggled
(Switchable_switch)."""

import component
import direction


# Abstract class fow switches: constants(non-switchables) and switchable,
# inherits component class
# Switches cannot get input
#
# Note: "Swicth" is a typo for "Switch" that made it into the class name
# itself. It's left as-is here (rather than "fixed") because const_on.py,
# const_off.py, and switchable_switch.py all import and subclass it by
# this exact name - renaming it would require updating every subclass.
class Swicth(component.Component):


    ### INIT ###


    # name, direction -> see component
    def __init__(self, name, direction):

        super().__init__(name, direction)
        return


    ### INIT END ###
    ### GETTERS ###


    # Output direction, where these point out, again the direction same as
    # the direction of port's direction
    def get_output_direction(self):
        return( [self.direction] )


    ### GETTERS END ###
    ### INFORMATORS ###


    # Switches only produce output
    def connectable(self):
        return(False)


    # Every switch connector -> can be connected to another port
    def connector(self):
        return(True)


    # Has output
    def has_output(self):
        return(True)


    ### INFORMATORS END ###
    ### FUNCTIONS ###


    # update output from state
    def update_output(self):
        self.output = self.state


    # This mostly for compatibility as switchable_switch use swicth function
    def update_state(self):
        pass


    ### FUNCTIONS END ###

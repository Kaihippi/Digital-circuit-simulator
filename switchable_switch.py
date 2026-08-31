"""User-toggleable input source ("free input").

Unlike Const_on/Const_off, this switch's state can be flipped at any
time (via switch(), wired up to the GUI/CLI "SWITCH" command), which is
what makes it usable as a variable input when exploring a circuit's
truth table (see Circuit/CLI/Window "outcomes" functionality, which
enumerates every on/off combination of the Switchable_switch instances
in the circuit)."""

import switch
import direction


# class for off-constant port, inherits switch class
# These are considered free inputs that are used in some
# circuit functions
class Switchable_switch(switch.Swicth):


    ### INIT ###


    # NAME, direction -> SEE Component CLASS
    def __init__(self, name, direction):
        super().__init__(name, direction)
        return


    ### INIT END ###
    ### GETTERS ###


    def get_output(self):
        return(self.state)


    # Same where this points
    def get_output_direction(self):
        return( [self.direction] )


    ### GETTERS END ###
    ### FUNCTIONS ###


    # switch THE STATE
    def switch(self):
        """Flips this switch between on and off."""

        self.state = not(self.state)


    ### functions end

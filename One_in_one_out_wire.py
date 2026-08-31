"""Base class for non-splitting wires (straight, turn-right, turn-left).

Doesn't add any behaviour on top of Wire - it exists purely to group
Wire_1/2/3 together as "the wires with exactly one output direction",
as opposed to Wire_4 (the splitter), which inherits directly from Wire
instead."""

import wire
import direction


# Abstract class for simple non-splitting wires,
# inherits wire class (well, it became pretty useless class)
class One_in_one_out_wire(wire.Wire):


    ### INIT ###


    # name, direction -> see component class
    def __init__(self, name, direction):

        super().__init__(name, direction)
        return


    ### INIT END ###

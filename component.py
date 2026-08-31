"""Base class for every object that can sit on the circuit grid.

Class hierarchy at a glance (see the class docstrings in each module
for the specifics of each branch):

    Component
    +-- Logicport                  (logicport.py)
    |   +-- One_in_one_port        (One_in_one_port.py)
    |   |   +-- Not, Yes           (not_.py, yes_.py)
    |   +-- Two_in_one_port        (Two_in_one_port.py)
    |       +-- And, Nand, Or,
    |           Nor, Xor, Nxor     (and_.py, nand_.py, or_.py, nor_.py,
    |                                xor_.py, nxor_.py)
    +-- Wire                       (wire.py)
    |   +-- One_in_one_out_wire    (One_in_one_out_wire.py)
    |   |   +-- Wire_1, Wire_2,
    |   |       Wire_3             (wire1.py, wire2.py, wire3.py)
    |   +-- Wire_4 (splitter)      (wire4.py)
    +-- Swicth [sic]               (switch.py)
    |   +-- Const_on, Const_off    (const_on.py, const_off.py)
    |   +-- Switchable_switch      (switchable_switch.py)
    +-- Bulb                       (bulb.py)

`Component` itself only defines the shared fields (name, direction,
state, output) and stubs out the methods every subclass is expected to
override (`connectable`, `connector`, `has_output`, `update_state`,
`update_output`). It's never instantiated directly.
"""

import direction


# All Components

# There are the following components:

# 1. Logicports:
    # 1.1 2-IN-Ports:
        # 1.1.1 And
        # 1.1.2 Nand (Not-and)
        # 1.1.3 Or
        # 1.1.4 Nor (Not-or)
        # 1.1.5 Xor (Exclusive-or)
        # 1.1.6 Nxor (Not-Exclusive-or / Both-or-nothing)

    # 1.2 1-IN-Ports:
        # 1.2.1 Not
        # 1.2.2 Yes (Does nothing really)

# 2. Wires:
    # 2.1 1-IN-1-OUT-Wires:
        # 2.1.1 WIRE1 (Straight)
        # 2.1.2 WIRE2 (Turns right)
        # 2.1.3 WIRE3 (Turns left)

    # 2.2 1-IN-2-OUT-Wires:
        # 2.2.1 WIRE4 (Splits)

# 3. Switches
    # 3.1 Switch
    # 3.2 Const_on
    # 3.3 Const_off

# 4. Lightbulb


# Abstract class for components -> All that is in circuit
class Component:


    ### INIT ###


    # name -> self-explanatory
    # direction -> facing of component
    # status -> on/off (Every component starts as off, one exception)
    # output -> on/off, not all components really have this such as bulb (this indicated with off)
    def __init__(self, name = "Incognita", direction = direction.NORTH):
        """Creates a component with a display name and facing direction.
        `state` is the component's own internal on/off value (updated by
        update_state()); `output` is what neighbours actually see when
        they ask this component for its output (updated by
        update_output(), and for most component types simply mirrors
        `state` a tick later - see Logicport.update_output())."""

        self.name = name
        self.direction = direction
        self.state = False
        self.output = False
        return


    ### INIT END ###
    ### GETTERS ###
    # Nothing surprising here


    def get_name(self):
        return(self.name)


    def get_direction(self):
        return(self.direction)


    def get_state(self):
        return(self.state)


    def get_output(self):
        return(self.output)


    def get_type(self):
        return(self.type)


    ### GETTERS END ###
    ### CHANGERS ###
    # Nothing too surprising here

    def change_name(self, string):

        self.name = string
        return


    def change_direction(self, direction):

        self.direction = direction
        return


    def change_status(self, status):

        self.status = status
        return


    ### CHANGERS END ###
    ### INFORMATORS ###


    # Can anything be connected into this
    def connectable(self):
        """Whether this component can receive a connection from a
        neighbour (i.e. has an input side). Overridden by subclasses;
        the base implementation intentionally does nothing so a
        Component used directly would behave as neither connectable nor
        a connector."""
        pass


    # Can this be connected to something
    def connector(self):
        """Whether this component can act as an input source for a
        neighbour (i.e. has an output side)."""
        pass


    # Does it have an output
    def has_output(self):
        """Whether Circuit.clock() should call update_output() on this
        component each tick (some components, like Bulb, never produce
        an output and so are skipped)."""
        pass


    ### INFORMATORS END ###
    ### FUNCTIONS ###


    # Updates state according to component's protocol
    def update_state(self):
        """Recomputes `state` from this component's current input(s).
        Called on every component, every tick, before update_output()
        (see Circuit.clock())."""
        pass


    # Updates output according to component's protocol
    def update_output(self):
        """Recomputes `output` (what neighbours will see) from `state`.
        Only called on components where has_output() is True."""
        pass


    ### FUNCTIONS END ###

"""The circuit grid itself - the central piece of the simulation.

A Circuit owns a 2D grid of components (`ports`, indexed [x][y]) and is
responsible for:
  - wiring components together based on physical adjacency + facing
    direction (connect()),
  - advancing the simulation one tick at a time (clock()), including
    running enough ticks for a signal to fully propagate through a
    feedback-free circuit (clock_outcome()),
  - loading/saving the grid to a simple colon-separated text format
    (open_file() / save_file()) - see the format notes on those methods,
  - resizing the grid (add/destroy row/column).

Both front-ends (CLI.py and window.py) are thin wrappers that translate
user input into calls on a shared Circuit instance - all the actual
simulation logic lives here.
"""

import itertools
import constants
import direction
import logicport
import and_
import nand_
import or_
import nor_
import xor_
import nxor_
import yes_
import not_
import wire1
import wire2
import wire3
import wire4
import switchable_switch
import const_on
import const_off
import circuit
import bulb
import direction


# Class for circuit, the main component of the simulation
class Circuit:


    ### INIT ###

    # name -> I guess you can get this one
    # height, width -> size of initial circuit
    # ports -> fill the circuit with void(None)
    # time -> tells the number of clocks
    # height ->  number of rown
    # width -> number of columns
    def __init__(self, name, height = 1, width = 1):

        self.name = name
        self.height = height
        self.width = width
        self.ports = [[None]*height for i in range(0, width)]
        self.time = 0
        return


    ### INIT END ###
    ### GETTERS ###
    # Same o'same old


    def get_name(self):
        return(self.name)


    def get_height(self):
        return(self.height)


    def get_width(self):
        return(self.width)


    def get_ports(self):
        return(self.ports)


    def get_time(self):
        return(self.time)


    ### GETTERS END ###
    ### CHANGERS ###
    # Mostly useless but these exist


    def change_name(self, name):

        self.name = name
        return


    def change_height(self, height):

        self.height = height
        return


    def change_width(self, width):

        self.width = width
        return


    def change_ports(self, ports):

        self.ports = ports
        return


    def change_time(self, time):

        self.time = time
        return


    ### CHANGERS END ###
    ### FUNCTIONS ###
    # Note, all functions  that modify port amount should
    # use connect to "fix" everything after changes;
    # this happens in the end of the functions

    # commands in alphabetical order


    # Adds empty new column into ports
    def add_column(self):
        """Appends a new, empty column (of the current height) to the
        right edge of the grid. Note: unlike most of the other grid-size
        methods, this does not call connect() afterwards - since an
        all-None column can't affect any existing connections, that's
        harmless here, but it does mean this is inconsistent with the
        general "always reconnect after resizing" convention noted
        above."""

        new_ports = [None]*( len(self.ports[0]) )
        self.ports.append(new_ports)
        return


    # Adds given port into given place
    def add_port(self, port, x, y):
        """Places `port` at grid position (x, y), overwriting whatever
        was there, then reconnects the whole grid so the new component
        picks up (and offers) connections to its neighbours."""

        self.ports[x][y] = port
        self.connect()
        return


    # Add empty new row into ports
    def add_row(self):

        for i in self.ports:
            i.append(None)
        return


    # Change the state of every port in circuit according to current outputs, then update outputs again
    def clock(self):
        """Advances the simulation by exactly one tick.

        This happens in two full passes over the grid rather than one:
        first every component's `state` is recomputed from whatever
        `output` values its neighbours currently hold (i.e. from *last*
        tick), and only once every state has settled does the second
        pass recompute every component's new `output` from its (now
        updated) state. Doing it in two passes like this means the
        order components happen to be visited in doesn't affect the
        result - if state and output were both updated in a single
        combined pass, a component processed early could see its
        neighbour's *already-updated* output instead of last tick's
        value, making results depend on grid traversal order."""

        # First update states(from previous outputs)
        for i in self.ports:
            for j in i:
                if( j != None ):
                    j.update_state()

        # Then update from states new outputs (if port has output)
        for i in self.ports:
            for j in i:
                if( j != None and j.has_output() ):
                    j.update_output()

        # Also, note that time progresses
        self.time += 1

        return


    # Clocks outcome, should not be used if there are feedbackloops
    # As circuit handles time, the propagation of current is not immediate
    # The final outcome must be achieved in time grid_width*grid_height as current
    # must move at most 1 per clock and there are no feedback loops (or should not be)
    def clock_outcome(self):
        """Runs enough clock() ticks for a signal to finish propagating
        across the whole grid, assuming there are no feedback loops.

        The reasoning: each tick moves a signal at most one tile
        further along its path (see clock()'s two-pass design), so in
        the worst case a signal has to cross every tile in the grid -
        hence width*height ticks is always enough. If the circuit
        *does* contain a feedback loop, there may be no true "final"
        state at all, so this method's result isn't meaningful in that
        case (hence the warning in the comment above)."""

        n = len( self.ports )*len( self.ports[0] )
        for i in range(n):
            self.clock()

        return


    # This function checks for connectable ports and connects them
    def connect(self):
        """Rebuilds every component's input connection(s) from scratch,
        based purely on grid adjacency and facing direction.

        Two-phase process:
          1. Reset: every connectable component's inputs are cleared.
          2. Reconnect: for every non-empty tile, look at its four
             orthogonal neighbours (clamped to the grid edges - see the
             `max`/`min` below, which means edge tiles effectively see
             themselves as their own "neighbour" off the edge, but that
             self-candidate is filtered out by the `port != candidate[0]`
             check) and, for each neighbour that both exists and can act
             as a connector, ask this port to try connecting to it. Each
             component's own connect() method (see e.g.
             One_in_one_port.connect()) does the actual direction
             matching, so this method doesn't need to know anything
             about *which* directions are valid for which component
             type."""

        # First reset all ports
        for i in range( len( self.ports ) ):
            for j in range( len( self.ports[0] ) ):
                port = self.ports[i][j]
                if(port != None and port.connectable()):
                    port.reset_input()

        # Start going through ports (all coordinates)
        for i in range( len( self.ports ) ):
            for j in range( len( self.ports[0] ) ):

                # This is the port to which trying to connect to
                port = self.ports[i][j]

                # In none case naturally cannot connect -> continue
                if(port == None):
                    continue

                # The candidate ports, perhaps these can be connected?
                candidates = []

                # Add the candidate ports (UP, RIGHT, DOWN, LEFT, if in grid of course)
                candidates.append( (self.ports[ max(0, i - 1) ][j], direction.WEST) )
                candidates.append( (self.ports[ min( len(self.ports ) - 1, i + 1 ) ][j], direction.EAST) )
                candidates.append( (self.ports[i][ max(0, j - 1) ], direction.NORTH) )
                candidates.append( (self.ports[i][ min( len(self.ports[0] ) - 1, j + 1 ) ], direction.SOUTH) )

                # Try to connect
                for candidate in candidates:

                    # Natural none case
                    if(candidate[0] == None):
                        continue
                    # Here we check connectability and that the port is not connecting to itself straigthly
                    elif( port.connectable() and candidate[0].connector() and port != candidate[0]):
                        port.connect(candidate)

        return


    # Destroys one column (the furthest down), gates also
    def destroy_column(self):
        """Removes the last column of the grid (and reconnects
        afterwards), unless the grid is already only one column wide -
        the grid can never shrink to zero width. Returns True if a
        column was actually removed, False if refused."""
        if( len(self.ports) > 1):
            self.ports.pop(-1)
            self.connect()
            return(True)
        return(False)


    # Destroys row (the furthest right), gates also
    def destroy_row(self):
        """Removes the last row of the grid (and reconnects afterwards),
        unless the grid is already only one row tall. Returns True/False
        the same way destroy_column() does."""
        if(len(self.ports[0]) > 1):
            for i in self.ports:
                i.pop(-1)
            self.connect()
            return(True)
        return(False)


    # Erases everything, no need to connect then
    # We return to staring empty grid
    def erase(self):
        """Resets the circuit back to the standard empty starting grid
        by simply re-loading the STANDARD_GRID save file (see
        open_file())."""

        self.open_file("STANDARD_GRID")
        return


    # Read from file called filename
    def open_file(self, filename):
        """Loads a circuit layout from a save file, replacing the
        current grid entirely.

        File format (see save_file() for the writer side, and the
        `demos/` folder for example files):

            line 0: grid width
            line 1: grid height
            line 2: starting simulation time
            line 3+: one component per line, formatted as
                     "<TYPE>:<x>:<y>:<DIRECTION>:<name>"
                     e.g. "AND:2:1:NORTH:10"

        Blank lines after the header are skipped. Unrecognised
        component types are silently ignored (the `port` variable stays
        None and gets written into the grid as an empty tile) rather
        than raising an error.

        Returns True on success, False if the filename was empty or the
        file couldn't be opened/read - callers should check this before
        assuming the circuit changed."""

        # guard
        if(filename == ""):
            return(False)

        # First, delete everything from grid
        for i in range( len(self.ports) ):
            for j in range( len(self.ports[0]) ):
                self.ports[i][j] = None

        # Open and read lines and close, if not okay, return False -> failure
        try:
            file = open(filename, 'r')
            lines = file.readlines()
            file.close()
        except:
            return(False)

        # Three first lines are constant places, always having ind 0: width
        # ind 1: height
        # ind 2: height
        width = int( lines[0] )
        height = int( lines[1] )
        time = int( lines[2] )

        # Adjust grid size in these two loops, time after these
        while( len(self.ports) != width ):
            if( len(self.ports) < width ):
                self.add_column()
            else:
                self.destroy_column()

        while( len(self.ports[0]) != height ):
            if( len(self.ports[0]) < height ):
                self.add_row()
            else:
                self.destroy_row()

        self.time = time

        # Go through information lines -> add ports according to protocol
        # Pass empty lines, others split and then handle
        for i in range( 3, len(lines) ):

            if( lines[i].strip() == "" ):
                continue

            parts = lines[i].split(":")

            type = parts[0]
            x = int(parts[1])
            y = int(parts[2])
            dir = parts[3]
            name = parts[4]

            # Convert from txt-form into object form (both dir and type)
            if(dir == "NORTH"):
                dir = direction.NORTH
            elif(dir == "SOUTH"):
                dir = direction.SOUTH
            elif(dir == "EAST"):
                dir = direction.EAST
            elif(dir == "WEST"):
                dir = direction.WEST

            port = None

            if(type == "AND"):
                port = and_.And(name, dir)
            elif(type == "BULB"):
                port = bulb.Bulb(name, dir)
            elif(type == "CONST_OFF"):
                port = const_off.Const_off(name, dir)
            elif(type == "CONST_ON"):
                port = const_on.Const_on(name, dir)
            elif(type == "NAND"):
                port = nand_.Nand(name, dir)
            elif(type == "NOR"):
                port = nor_.Nor(name, dir)
            elif(type == "NOT"):
                port = not_.Not(name, dir)
            elif(type == "NXOR"):
                port = nxor_.Nxor(name, dir)
            elif(type == "OR"):
                port = or_.Or(name, dir)
            elif(type == "SWITCHABLE_SWITCH"):
                port = switchable_switch.Switchable_switch(name, dir)
            elif(type == "WIRE1"):
                port = wire1.Wire_1(name, dir)
            elif(type == "WIRE2"):
                port = wire2.Wire_2(name, dir)
            elif(type == "WIRE3"):
                port = wire3.Wire_3(name, dir)
            elif(type == "WIRE4"):
                port = wire4.Wire_4(name, dir)
            elif(type == "XOR"):
                port = xor_.Xor(name, dir)
            elif(type == "YES"):
                port = yes_.Yes(name, dir)

            self.ports[x][y] = port

            self.connect()

        return(True)


    # Saves file into given filename, erasing everything if exists already with that name
    # Note, the states are not saved as these can be recovered ( I forgot to implement and now it late)
    def save_file(self, savename):
        """Writes the current grid to `savename`, in the format
        documented in open_file(). Overwrites the file if it already
        exists.

        As the original author's own comment below notes: component
        *state*/*output* values are intentionally not saved, only their
        type/position/direction/name - reloading a save file always
        starts every component from its class's default initial state
        (see each component class's __init__) rather than resuming
        exactly where the circuit left off. Returns False only if
        `savename` is empty; any other write failure (e.g. permissions)
        is not currently caught here."""

        # guard
        if(savename == ""):
            return(False)

        file = open(savename, 'w')

        # Three first lines are reserved for ind0: width
        # ind1: height
        # ind2: time
        x = len(self.ports)
        y = len(self.ports[0])

        file.write( "{}\n".format(x) )
        file.write( "{}\n".format(y) )
        file.write( "{}\n".format(self.time))

        # Go through all ports
        for i in range(x):
            for j in range(y):
                port = self.ports[i][j]

                if(port == None):
                    continue

                name = port.get_name().strip()
                dir = ""

                # Convert dir into txt form, then ports into types
                if(port.get_direction() == direction.NORTH):
                    dir = "NORTH"
                elif(port.get_direction() == direction.SOUTH):
                    dir = "SOUTH"
                elif(port.get_direction() == direction.EAST):
                    dir = "EAST"
                elif(port.get_direction() == direction.WEST):
                    dir = "WEST"

                if( isinstance(port, and_.And) ):
                    file.write( "AND:{}:{}:{}:{}\n".format(i, j, dir, name) )
                elif( isinstance(port, bulb.Bulb) ):
                    file.write( "BULB:{}:{}:{}:{}\n".format(i, j, dir, name) )
                elif( isinstance(port, const_off.Const_off) ):
                    file.write( "CONST_OFF:{}:{}:{}:{}\n".format(i, j, dir, name) )
                elif( isinstance(port, const_on.Const_on) ):
                    file.write( "CONST_ON:{}:{}:{}:{}\n".format(i, j, dir, name) )
                elif( isinstance(port, nand_.Nand) ):
                    file.write( "NAND:{}:{}:{}:{}\n".format(i, j, dir, name) )
                elif( isinstance(port, nor_.Nor) ):
                    file.write( "NOR:{}:{}:{}:{}\n".format(i, j, dir, name) )
                elif( isinstance(port, not_.Not) ):
                    file.write( "NOT:{}:{}:{}:{}\n".format(i, j, dir, name) )
                elif( isinstance(port, nxor_.Nxor) ):
                    file.write( "NXOR:{}:{}:{}:{}\n".format(i, j, dir, name) )
                elif( isinstance(port, or_.Or) ):
                    file.write( "OR:{}:{}:{}:{}\n".format(i, j, dir, name) )
                elif( isinstance(port, switchable_switch.Switchable_switch) ):
                    file.write( "SWITCHABLE_SWITCH:{}:{}:{}:{}\n".format(i, j, dir, name) )
                elif( isinstance(port, wire1.Wire_1) ):
                    file.write( "WIRE1:{}:{}:{}:{}\n".format(i, j, dir, name) )
                elif( isinstance(port, wire2.Wire_2) ):
                    file.write( "WIRE2:{}:{}:{}:{}\n".format(i, j, dir, name) )
                elif( isinstance(port, wire3.Wire_3) ):
                    file.write( "WIRE3:{}:{}:{}:{}\n".format(i, j, dir, name) )
                elif( isinstance(port, wire4.Wire_4) ):
                    file.write( "WIRE4:{}:{}:{}:{}\n".format(i, j, dir, name) )
                elif(   isinstance(port, xor_.Xor) ):
                    file.write( "XOR:{}:{}:{}:{}\n".format(i, j, dir, name) )
                elif( isinstance(port, yes_.Yes) ):
                    file.write( "YES:{}:{}:{}:{}\n".format(i, j, dir, name) )

        return(True)


    # Sets time
    def set_time(self, t):

        self.time = t
        return


    # Prints circuit's status
    def status(self):
        """Prints a line for every occupied tile: its class name,
        display name, grid coordinates, and current state. Used by the
        CLI's STATUS/CLOCK/CLOCK_OUTCOME commands to show the result of
        a simulation step (the GUI shows this visually instead, via
        Window.draw_circuit())."""

        print( " => STATUS AT TIME = {}".format(self.time) )

        for i in range( len( self.ports ) ):
            for j in range( len( self.ports[0] ) ):

                port = self.ports[i][j]

                if(port == None):
                    continue

                type = port.__class__.__name__
                state = port.get_state()
                output = port.get_output()
                print(" => TYPE: {}, NAME: {}, X: {}, Y: {}, STATE: {}"\
                .format(type, port.get_name().strip()   , i, j, state))


    ### FUNCTIONS END ###

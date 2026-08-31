"""Command-line interface for driving the circuit simulator.

Commands are typed as colon-separated strings, e.g.:

    ADD_PORT:AND:2:1:NORTH:MyGate
    CONNECT
    CLOCK
    STATUS

Full command reference (also documented inline above each `elif`
branch in CLI.start() below):

    ADD_COLUMN                          widen the grid by one column
    ADD_ROW                             heighten the grid by one row
    ADD_PORT:<TYPE>:<X>:<Y>:<DIR>:<name>  place a component
    CONNECT                             manually reconnect all ports
    CLOCK                               advance one tick, print status
    CLOCK_CONTINUOUSLY                  auto-clock every second until
                                         you press Enter again
    CLOCK_OUTCOME                       run clock_outcome(), print status
                                         (only meaningful without feedback
                                         loops - see Circuit.clock_outcome())
    CLOCK_RANGE:<X>:<Y>                 clock silently up to X, then
                                         clock+print from X to Y
    DESTROY_COLUMN / DESTROY_ROW        shrink the grid
    ERASE                               reset to the empty starting grid
    GUI                                 switch to the GUI
    LOAD:<filename>                     load a saved circuit
    SAVE:<filename>                     save the current circuit
    STATUS                              print current component states
    SWITCH:<X>:<Y>                      toggle a Switchable_switch
    OUTCOMES                            print the circuit's settled state
                                         for every on/off combination of
                                         its Switchable_switch inputs
    QUIT                                exit the whole program

Any unrecognised command, or a well-formed command that raises an
exception partway through (e.g. a malformed number), is caught by the
blanket except in start() and reported simply as "BAD INPUT" - there's
no more detailed error reporting than that.
"""

from functools import partial
import threading
import time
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


# Class for CLI -controlling the circuit/simulation
class CLI:


    ### INIT ###


    # id -> name for cli (pretty useless)
    # circuit -> this is the circuit object where interesting happens
    def __init__(self, id, circuit):

        self.id = id
        self.circuit = circuit
        return


    ### INIT END ###
    ### GETTERS ###
    # Natural


    def get_id(self):
        return(self.id)


    def get_circuit(self):
        return(self.circuit)


    ### GETTERS END ###
    ### FUNCTIONS


    # Action loop, takes input form user
    # many of these use functions from circuit -> read there more
    def start(self):
        """Runs the CLI's own input loop until the user quits or asks to
        switch to the GUI.

        Return value tells main.py what to do next: 0 means quit the
        whole program (see the QUIT command below), 1 means switch to
        the GUI (see the GUI command below). There's no path back to the
        caller other than one of those two commands - this function
        does not return None/fall through on its own."""

        # This infinitely until we break it
        while(True):

            # Here we init try-except: if input not ok -> no problem and
            # loop starts again
            try:
                # the input from user
                inpt = input(" => INSERT COMMAND: ")
                # split it in parts from ":" marks
                parts = inpt.split(":")

                # Check and execute action, the actions here alphabetically
                # Also guide to input

                # Adds column into circuit
                # Help: ADD_COLUMN
                #
                # NOTE: "self.ciruit" below is a typo for "self.circuit".
                # Since CLI has no attribute named "ciruit", this raises
                # an AttributeError every time - which the blanket
                # `except` at the bottom of this loop catches and reports
                # simply as "BAD INPUT". In other words: ADD_COLUMN
                # currently does not work via the CLI (use the GUI's
                # Width > Widen menu item instead, or ADD_ROW/ADD_COLUMN
                # via a save file's dimensions).
                if(parts[0] == "ADD_COLUMN"):
                    self.ciruit.add_column()
                    print(" => WIDEN")

                # Adds port into circuit according to input
                # Help: ADD_PORT:<TYPE>:<X>:<Y>:<DIR>:<n>
                elif(parts[0] == "ADD_PORT"):

                    # After command these follow in order
                    # From these the neccesary information is
                    # got from input
                    type = parts[1]
                    x = int(parts[2])
                    y = int(parts[3])
                    dir = parts[4]
                    name = parts[5]

                    # Check whether the x and y in range
                    if(x < 0 or x >= len(self.circuit.get_ports())):
                        print(" => BAD INPUT")
                        continue
                    elif(y < 0 or y >= len(self.circuit.get_ports()[0])):
                        print(" => BAD INPUT")
                        continue

                    # Translate direction
                    if(dir == "NORTH"):
                        dir = direction.NORTH
                    elif(dir == "SOUTH"):
                        dir = direction.SOUTH
                    elif(dir == "EAST"):
                        dir = direction.EAST
                    elif(dir == "WEST"):
                        dir = direction.WEST

                    port = None

                    # Translate port type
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
                    else:
                        print(" => BAD INPUT")

                    # Add port
                    self.circuit.add_port(port, x, y)

                    print(" => PORT ADDED")

                # Adds row into circuit
                # Help: ADD_ROW
                elif(parts[0] == "ADD_ROW"):
                    self.circuit.add_row()
                    print(" => HEIGHTEN")

                # Clocks circuit one tick
                # gives status also
                # Help: CLOCK
                elif(parts[0] == "CLOCK"):
                    print(" => CLOCKING")
                    self.circuit.clock()
                    self.circuit.status()

                # COnnects manually ports in circuit, use this if seems PORTS
                # not connected
                # Help: CONNECT
                elif(parts[0] == "CONNECT"):
                    print(" => CONNECTING PORTS")
                    self.circuit.connect()

                # Starts continuous clocking, gives status everytime
                # Help: CLOCK_CONTINUOUSLY
                elif(parts[0] == "CLOCK_CONTINUOUSLY"):

                    #Warning
                    print(" => STARTING, GIVE INPUT TO STOP")
                    time.sleep(2)

                    self.cntn = False
                    self.thread = None

                    # Helper functions

                    # Clokcs until cntn variable set to off again
                    def clock_continuously2():

                        while(self.cntn):
                            self.circuit.status()
                            self.circuit.clock()
                            time.sleep(1)
                        return

                    # Starts or stops thread where clock_continuously2 is running
                    def clock_continuously3():

                        if(not self.cntn):
                            self.cntn = True
                            self.thread = threading.Thread(target = clock_continuously2)
                            self.thread.start()
                        else:
                            self.cntn = False
                            self.thread.join()
                            self.thread = None

                        return

                    # Calls clock_continuously3 to start thread
                    clock_continuously3()
                    # Waits for input to stop the thread
                    inpt = input()
                    clock_continuously3()

                # CLocks outcome that is the "final stage" in systems without
                # FEEDBACK, gives status then
                # Help: CLOCK_OUTCOME
                elif(parts[0] == "CLOCK_OUTCOME"):

                    print(" => CLOCKING OUTCOME")
                    self.circuit.clock_outcome()
                    self.circuit.status()

                # Clocks the given range and feeds information
                # Note starting from x and ends with y, should not
                # clock past times, only futures as we cannot go past
                # Help: CLOCK_RANEG:<X>:<Y>
                elif(parts[0] == "CLOCK_RANGE"):

                    x = int(parts[1])
                    y = int(parts[2])

                    if(x > y or x < self.circuit.get_time() or y < self.circuit.get_time()):
                        print(" => NOT OKAY RANGE")
                        continue

                    print(" => CLOCKING RANGE {} TO {}".format(x,y))

                    # These we clock without information (not in range)
                    while(self.circuit.get_time() < x - 1):

                        self.circuit.clock()

                    while(self.circuit.get_time() < y):

                        self.circuit.clock()
                        self.circuit.status()

                # Destroys the rightmost column (gates also naturally)
                # Help: DESTROY_COLUMN
                elif(parts[0] == "DESTROY_COLUMN"):
                    if(self.circuit.destroy_column()):
                        print(" => DESTROYD COLUMN")
                    else:
                        print("CANNOT DESTROY COLUMN")

                # Destroys the downmost row ( gates also naturally)
                # Help: DESTROY_ROW
                elif(parts[0] == "DESTROY_ROW"):
                    if(self.circuit.destroy_row()):
                        print(" => DESTROYD ROW")
                    else:
                        print(" => CANNOT DESTROY ROW")

                # Erases everything, returning everything into starting empty grid
                # Help: ERASE
                elif(parts[0] == "ERASE"):
                    print(" => ERASING")
                    self.circuit.erase()

                # SWITCHES TO GUI
                # Help: GUI
                elif(parts[0] == "GUI"):
                    print(" => MOVING TO GUI")
                    return(1)

                # Loads file from given filename
                # Help: LOAD:<FILENAME>
                elif(parts[0] == "LOAD"):

                    filename = parts[1]
                    if(self.circuit.open_file(filename)):
                        print(" => LOADED")
                    else:
                        print(" => CANNOT LOAD, TERMINATE LOAD")


                # Prints all possible outcomes from free switches, that are switchable_switches
                # Help: OUTCOMES
                elif(parts[0] == "OUTCOMES"):

                    # Connect for safety
                    self.circuit.connect()
                    # Save current into file
                    self.circuit.save_file("HOLDER")

                    # Find free inputs that are switchable_switches,
                    # Switch them off also
                    for i in range( len(self.circuit.get_ports()) ):
                        for j in range( len(self.circuit.get_ports()[0]) ):

                            port = self.circuit.get_ports()[i][j]
                            if(isinstance(port, switchable_switch.Switchable_switch)):
                                if(port.get_state()):
                                    port.switch()

                    # Save also this middle_result
                    self.circuit.save_file("HOLDER2")

                    # This holds all the coords of these switches
                    free_inputs = []

                    # add the coords intp free_inputs
                    for i in range( len(self.circuit.get_ports()) ):
                        for j in range( len(self.circuit.get_ports()[0]) ):

                            port = self.circuit.get_ports()[i][j]

                            if(isinstance(port, switchable_switch.Switchable_switch)):
                                free_inputs.append( (i,j) )

                    # here are all the possible combinations of non-empty switch coords
                    sublists = []

                    # collect the combinations
                    for i in range(1, 1 + len(free_inputs)):
                        tuples = list( itertools.combinations(free_inputs, i) )
                        sublists.append(tuples)

                    # Here we check the final state when no input on, print status,
                    # then load middle result ,connect again
                    self.circuit.clock_outcome()
                    self.circuit.status()
                    self.circuit.open_file("HOLDER2")
                    self.circuit.connect()

                    # in this loop we do the previous for all combinations
                    for lista in sublists:
                        for lista2 in lista:
                            for coords in lista2:
                                self.circuit.get_ports()[coords[0]][coords[1]].switch()
                            self.circuit.clock_outcome()
                            self.circuit.status()
                            self.circuit.open_file("HOLDER2")
                            self.circuit.connect()

                    # load the original state
                    self.circuit.open_file("HOLDER")
                    self.circuit.connect()

                # Saves the current configuration, note the states are not saved, into
                # given file
                # Help: SAVE:<SAVEFILE>
                elif(parts[0] == "SAVE"):

                    filename = parts[1]
                    if(self.circuit.save_file(filename)):
                        print(" => SAVED")
                    else:
                        print(" => CANNOT SAVE, TERMINATE SAVE")

                # Prints the status of circuit
                # Help: STATUS
                elif(parts[0] == "STATUS"):
                    self.circuit.status()

                # Switches the switchable_switches on or off, given that
                # there is one on given ccordaintes
                # Help: SWITCH:<X>:<Y>
                elif(parts[0] == "SWITCH"):

                    x = int(parts[1])
                    y = int(parts[2])
                    port = self.circuit.get_ports()[x][y]
                    if(isinstance(port, switchable_switch.Switchable_switch)):
                        port.switch()
                        print(" => SWITCH!")
                    else:
                        print(" => NO SWITCH IN GIVEN COORDINATES")

                # Quits that is the end of whole program
                # Help: QUIT
                elif(parts[0] == "QUIT"):
                    return(0)

                # Standard putput if no matching input, happens also if error occurs or
                # elsewhy something occurs that can be understtod as bad inout etc.
                else:
                    print(" => BAD INPUT")


            except:
                print(" => BAD INPUT")


    ### FUNCTIONS END ###

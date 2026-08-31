"""Tkinter GUI front-end for the circuit simulator.

Window owns a tkinter root window, a menu bar, and a canvas the whole
grid is redrawn onto after every change (see draw_circuit()) - there's
no incremental/partial redraw, the entire canvas is cleared and rebuilt
from the Circuit's current state each time. Component artwork comes
from the .gif files alongside this module (named e.g. "AND_ON.gif" /
"AND_OFF.gif"), loaded by bare filename relative to the current working
directory - see the note in main.py about running this from the right
directory.

Most of this module is straightforward tkinter widget wiring (labels,
buttons, frames); the more interesting logic is concentrated in a
handful of places:
  - rotate_img(): tkinter has no built-in image rotation, so this
    manually rebuilds a rotated copy pixel-by-pixel.
  - draw_circuit(): translates each component's type + on/off state
    into the right .gif file, rotates it to match the component's
    facing direction, and paints it onto the canvas.
  - clock_continuosly() / clock_range() / outcomes(): use background
    threads so the GUI can keep redrawing between simulated ticks
    instead of blocking on time.sleep().
"""

import tkinter
from tkinter import messagebox
from functools import partial
import threading
import itertools
import time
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


### HELPERFUNCTION ###


# Tkinter sluggish, needed to create this to rotate images
def rotate_img(img):
    """Returns a new PhotoImage that is `img` rotated 90 degrees
    clockwise, built by copying every pixel to its rotated coordinate.
    Used repeatedly (see draw_circuit()) to derive EAST/SOUTH/WEST
    facing artwork from the base NORTH-facing .gif files, since only one
    orientation of each component image exists on disk."""

    # new image object
    newimg = tkinter.PhotoImage(width=img.width(), height=img.height())
    # manioulate pixels to achieve rotation effect
    for x in range( img.width() ):
        for y in range( img.height() ):
            rgb = "#%02x%02x%02x" % img.get(x, y)
            newimg.put(rgb, (img.height() - y, x))
    return(newimg)


### HELPERFUNCTION END ###


# Luokka graafiselle käyttöliittymälle
# (Finnish: "Class for the graphical user interface")
class Window:


    ### INIT ###

    # id -> name
    # circuit -> circuit
    # SZ -> square size, this from constants
    # window: main window
    # menu: main menu, on top of screen
    # width_menu: inner menu in main menu, width options
    # height_menu: inner menu in main menu, height options
    # clock_menu: inner menu in main menu, clock options
    # canvas -> everything is drawn here
    # time_label -> time (clocks) displayed here
    # add_type: the type of port when adding port
    # addd_direction: dir for port
    # add_name: name for port
    # add_x, add_y -> indicator coords, also for added ports used
    # load_name, save_name -> loaded/saved name of file
    # to_cli: information, does one go to cli or end the whole program
    # thread: simultanious drives happen here
    # continuous: in clocking functions helps to end threading
    def __init__(self, id, circuit):

        self.SZ = constants.SQUARE_SIZE
        self.circuit = circuit

        self.window = tkinter.Tk()

        self.menu = tkinter.Menu(self.window)

        # See more information from menues -> look command pointed functions
        self.menu.add_command(label = "Move", command = self.move_window)
        self.menu.add_command(label = "Add", command = self.add_port_window)
        self.menu.add_command(label = "Connect", command = self.connect)
        self.menu.add_command(label = "Switch", command = self.switch)

        self.width_menu = tkinter.Menu(self.menu, tearoff = 0)
        self.width_menu.add_command(label = "Widen", command = self.add_column_circuit)
        self.width_menu.add_command(label = "Tighten", command = self.destroy_column_circuit)
        self.menu.add_cascade(label = "Width", menu = self.width_menu)

        self.height_menu = tkinter.Menu(self.menu, tearoff = 0)
        self.height_menu.add_command(label = "Heighten", command = self.add_row_circuit)
        self.height_menu.add_command(label = "Flatten", command = self.destroy_row_circuit)
        self.menu.add_cascade(label = "Height", menu = self.height_menu)

        self.clock_menu = tkinter.Menu(self.menu, tearoff = 0)
        self.clock_menu.add_command(label = "Clock once", command = self.clock )
        self.clock_menu.add_command(label = "Clock continuously", command = self.clock_continuosly )
        self.clock_menu.add_command(label = "Clock range", command = self.clock_range)
        self.clock_menu.add_command(label = "Clock outcome", command = self.clock_outcome)
        self.clock_menu.add_command(label = "Possible outcomes", command = self.outcomes)
        self.menu.add_cascade(label = "Clock", menu = self.clock_menu)

        self.menu.add_command(label = "Load", command = self.load)
        self.menu.add_command(label = "Save", command = self.save)
        self.menu.add_command(label = "Erase", command = self.erase)
        self.menu.add_command(label = "CLI", command = self.to_cli)
        self.menu.add_command(label = "Quit", command = self.quit)

        self.window.config(menu = self.menu)

        self.canvas = tkinter.Canvas(self.window, bg = "black")
        self.canvas.pack(side = tkinter.TOP)

        self.time_label = tkinter.Label(self.window, text = "Time = {}".format(self.circuit.get_time()))
        self.time_label.pack(side = tkinter.BOTTOM)

        self.add_type = tkinter.StringVar()
        self.add_type.set("AND")
        self.add_direction = tkinter.StringVar()
        self.add_direction.set("NORTH")
        self.add_name = tkinter.StringVar()
        self.add_name.set("Name")

        self.add_x = tkinter.IntVar()
        self.add_x.set(0)
        self.add_y = tkinter.IntVar()
        self.add_y.set(0)

        self.load_name = tkinter.StringVar()
        self.save_name = tkinter.StringVar()

        # NOTE: this line creates an *instance attribute* called
        # `to_cli`, which has the same name as the `to_cli()` *method*
        # defined further down this class. This works out safely only
        # because of when things happen: the "CLI" menu button above
        # was already wired up with `command = self.to_cli` while
        # `self.to_cli` still resolved to the class's method (no
        # instance attribute existed yet) - Python evaluates and stores
        # that bound method object once, at add_command() time. From
        # this line onward, `self.to_cli` as an *attribute lookup*
        # shadows the method and instead means the boolean flag "should
        # main.py switch to CLI mode after this window closes" (read by
        # start(), set by quit()/to_cli()). If this line were moved
        # earlier, above the add_command() call, the CLI button would
        # try to call `False()` and crash.
        self.to_cli = False

        self.thread = None
        self.continuous = False

        # We hide the window until we want to display it again
        self.window.withdraw()

        return


    ### INIT END ###
    ### GETTERS ###
    # Basic things, init-order


    def get_SZ(self):
        return(self.SZ)


    def get_circuit(self):
        return(self.circuit)


    def get_add_type(self):
        return(self.add_type)


    def get_add_direction(self):
        return(self.add_direction)


    def get_add_name(self):
        return(self.add_name)


    def get_cli(self):
        return(self.to_cli)


    def get_thread(self):
        return(self.get_thread)


    def get_continuous(self):
        return(self.continuous)


    ### GETTERS END ###
    ### FUNCTIONS ###


    # Hopefully in alphabetical order
    # self.time_label.config(text = "Time = {}".format(self.circuit.get_time())) used in
    # many functions to update time


    # Add new rightmost row
    def add_column_circuit(self):

        self.circuit.add_column()
        self.draw_circuit()
        return


    # Adds port into circuit (none destroys)
    # Add_port_window fixes the parameters, this simply adds
    def add_port(self):
        """Reads the pending type/direction/name/x/y selections (set by
        the "Add" dialog - see add_port_window()) from their tkinter
        variables, builds the corresponding component, and adds it to
        the circuit at the chosen coordinates. Choosing type "NONE"
        deliberately places an empty tile (port stays None), which is
        how you erase a single tile via the Add dialog."""

        # Check the dir -> translate
        if(self.add_direction.get() == "NORTH"):
            dir = direction.NORTH
        elif(self.add_direction.get() == "EAST"):
            dir = direction.EAST
        elif(self.add_direction.get() == "SOUTH"):
            dir = direction.SOUTH
        elif(self.add_direction.get() == "WEST"):
            dir = direction.WEST


        # Check type -> translate
        if(self.add_type.get() == "AND"):
            port = and_.And(self.add_name.get(), direction = dir)
        elif(self.add_type.get() == "NOT"):
            port = not_.Not(self.add_name.get(), direction = dir)
        elif(self.add_type.get() == "OR"):
            port = or_.Or(self.add_name.get(), direction = dir)
        elif(self.add_type.get() == "NOR"):
            port = nor_.Nor(self.add_name.get(), direction = dir)
        elif(self.add_type.get() == "NAND"):
            port = nand_.Nand(self.add_name.get(), direction = dir)
        elif(self.add_type.get() == "YES"):
            port = yes_.Yes(self.add_name.get(), direction = dir)
        elif(self.add_type.get() == "XOR"):
            port = xor_.Xor(self.add_name.get(), direction = dir)
        elif(self.add_type.get() == "NXOR"):
            port = nxor_.Nxor(self.add_name.get(), direction = dir)
        elif(self.add_type.get() == "WIRE1"):
            port = wire1.Wire_1(self.add_name.get(), direction = dir)
        elif(self.add_type.get() == "WIRE2"):
            port = wire2.Wire_2(self.add_name.get(), direction = dir)
        elif(self.add_type.get() == "WIRE3"):
            port = wire3.Wire_3(self.add_name.get(), direction = dir)
        elif(self.add_type.get() == "WIRE4"):
            port = wire4.Wire_4(self.add_name.get(), direction = dir)
        elif(self.add_type.get() == "CONST_ON"):
            port = const_on.Const_on(self.add_name.get(), direction = dir)
        elif(self.add_type.get() == "CONST_OFF"):
            port = const_off.Const_off(self.add_name.get(), direction = dir)
        elif(self.add_type.get() == "SWITCH"):
            port = switchable_switch.Switchable_switch(self.add_name.get(), direction = dir)
        elif(self.add_type.get() == "BULB"):
            port = bulb.Bulb(self.add_name.get(), direction = dir)
        elif(self.add_type.get() == "NONE"):
            port = None

        # Simply add
        self.circuit.add_port(port, self.add_x.get(),\
        self.add_y.get())

        # And draw circuit
        self.draw_circuit()

        return


    # Creates window where we fix parameters to addable port, here we also ask
    # function to create the port (the add_port function)
    def add_port_window(self):
        """Opens the "Add" dialog: a pop-up with sliders for X/Y,
        radio buttons for direction and component type, a name field,
        and an "Add" button that calls add_port() with whatever is
        currently selected. Moving the X/Y sliders also redraws the main
        canvas each time (see draw_help()) so the white position marker
        (added at the end of draw_circuit()) tracks the slider live."""

        # Helper for drawing
        def draw_help(int):
            self.draw_circuit()
            return

        ### INIT ###

        #Init new window
        self.add_window = tkinter.Toplevel(self.window)

        ### COORDINATES ###

        #The coordinates are asked in this frame
        coordinate_frame = tkinter.Frame(self.add_window)
        coordinate_frame.pack(side = tkinter.TOP)

        #Ask x
        frame_x = tkinter.Frame(coordinate_frame)
        frame_x.pack(side = tkinter.LEFT)
        x_label = tkinter.Label(frame_x, text = "X: ")
        x_scale = tkinter.Scale(frame_x, variable = self.add_x,\
        from_ = 0, to = len(self.circuit.get_ports()) - 1 , command = draw_help)
        x_label.pack(side = tkinter.LEFT)
        x_scale.pack(side = tkinter.RIGHT)

        #Ask y
        frame_y = tkinter.Frame(coordinate_frame)
        frame_y.pack(side = tkinter.RIGHT)
        y_label = tkinter.Label(frame_y, text = "Y: ")
        y_scale = tkinter.Scale(frame_y, variable = self.add_y,\
        from_ = 0, to = len(self.circuit.get_ports()[0]) - 1 , command = draw_help)
        y_label.pack(side = tkinter.LEFT)
        y_scale.pack(side = tkinter.RIGHT)

        ### DIRECTION ###

        #The direction is asked in this frame
        frame_direction = tkinter.Frame(self.add_window)
        frame_direction.pack(side = tkinter.TOP)

        #Ask direction
        direction_label = tkinter.Label(frame_direction, text = "Direction: ")
        button_north = tkinter.Radiobutton(frame_direction, text = "NORTH",\
        value = "NORTH", variable = self.add_direction)
        button_east = tkinter.Radiobutton(frame_direction, text = "EAST",\
        value = "EAST", variable = self.add_direction)
        button_south = tkinter.Radiobutton(frame_direction, text = "SOUTH",\
        value = "SOUTH", variable = self.add_direction)
        button_west = tkinter.Radiobutton(frame_direction, text = "WEST",\
        value = "WEST", variable = self.add_direction)
        button_north.select() # NORTH PRIMARY CHOICE
        direction_label.pack(side = tkinter.TOP)
        button_north.pack(side = tkinter.TOP)
        button_east.pack(side = tkinter.TOP)
        button_south.pack(side = tkinter.TOP)
        button_west.pack(side = tkinter.TOP)

        ### NAME ###

        #The name is asked in this frame
        frame_name = tkinter.Frame(self.add_window)
        frame_name.pack(side = tkinter.TOP)

        #Ask name
        label_name = tkinter.Label(frame_name, text = "Name: ")
        entry_name = tkinter.Entry(frame_name, textvariable = self.add_name)
        label_name.pack(side = tkinter.LEFT)
        entry_name.pack(side = tkinter.RIGHT)


        ### TYPE ###

        #The type is asked in this frame
        frame_type = tkinter.Frame(self.add_window)
        frame_type.pack(side = tkinter.TOP)

        #Ask type
        label_type = tkinter.Label(frame_type, text = "Type: ")
        button_and = tkinter.Radiobutton(frame_type, text = "AND", value = "AND",\
         variable = self.add_type)
        button_not = tkinter.Radiobutton(frame_type, text = "NOT", value = "NOT",\
         variable = self.add_type)
        button_or = tkinter.Radiobutton(frame_type, text= "OR", value = "OR",\
         variable = self.add_type)
        button_yes = tkinter.Radiobutton(frame_type, text= "YES", value = "YES",\
         variable = self.add_type)
        button_xor = tkinter.Radiobutton(frame_type, text= "XOR", value = "XOR",\
         variable = self.add_type)
        button_nand = tkinter.Radiobutton(frame_type, text= "NAND", value = "NAND",\
         variable = self.add_type)
        button_nxor = tkinter.Radiobutton(frame_type, text= "NXOR", value = "NXOR",\
         variable = self.add_type)
        button_nor = tkinter.Radiobutton(frame_type, text= "NOR", value = "NOR",\
         variable = self.add_type)
        button_wire1 = tkinter.Radiobutton(frame_type, text= "WIRE1", value = "WIRE1",\
         variable = self.add_type)
        button_wire2 = tkinter.Radiobutton(frame_type, text= "WIRE2", value = "WIRE2",\
         variable = self.add_type)
        button_wire3 = tkinter.Radiobutton(frame_type, text= "WIRE3", value = "WIRE3",\
         variable = self.add_type)
        button_wire4 = tkinter.Radiobutton(frame_type, text= "WIRE4", value = "WIRE4",\
         variable = self.add_type)
        button_swicth = tkinter.Radiobutton(frame_type, text= "SWITCH", value = "SWITCH",\
         variable = self.add_type)
        button_const_on = tkinter.Radiobutton(frame_type, text= "CONST_ON", value = "CONST_ON",\
         variable = self.add_type)
        button_const_off = tkinter.Radiobutton(frame_type, text= "CONST_OFF", value = "CONST_OFF",\
         variable = self.add_type)
        button_bulb = tkinter.Radiobutton(frame_type, text= "BULB", value = "BULB",\
         variable = self.add_type)
        button_none = tkinter.Radiobutton(frame_type, text= "NONE", value = "NONE",\
         variable = self.add_type)
        button_and.select() #AND IS PRIMARY CHOICE
        label_type.pack(side = tkinter.TOP)
        button_and.pack(side = tkinter.TOP)
        button_not.pack(side = tkinter.TOP)
        button_or.pack(side = tkinter.TOP)
        button_yes.pack(side = tkinter.TOP)
        button_xor.pack(side = tkinter.TOP)
        button_nand.pack(side = tkinter.TOP)
        button_nxor.pack(side = tkinter.TOP)
        button_nor.pack(side = tkinter.TOP)
        button_wire1.pack(side = tkinter.TOP)
        button_wire2.pack(side = tkinter.TOP)
        button_wire3.pack(side = tkinter.TOP)
        button_wire4.pack(side = tkinter.TOP)
        button_swicth.pack(side = tkinter.TOP)
        button_const_on.pack(side = tkinter.TOP)
        button_const_off.pack(side = tkinter.TOP)
        button_bulb.pack(side = tkinter.TOP)
        button_none.pack(side = tkinter.TOP)

        ### APPLY/INFO ###

        #The apply/info buttons are in this frame
        frame_apply = tkinter.Frame(self.add_window)
        frame_apply.pack(side = tkinter.TOP)

        #The info + apply button
        label_apply = tkinter.Label(frame_apply, text = "Adding: ")
        label_apply_x = tkinter.Label(frame_apply, textvariable = self.add_x)
        label_apply_y = tkinter.Label(frame_apply, textvariable = self.add_y)
        label_apply_direction = tkinter.Label(frame_apply, textvariable = self.add_direction)
        label_apply_type = tkinter.Label(frame_apply, textvariable = self.add_type)
        label_apply_name = tkinter.Label(frame_apply, textvariable = self.add_name)
        button_apply = tkinter.Button(frame_apply, text = "Add",\
        command = self.add_port )
        label_apply.pack(side = tkinter.TOP)
        label_apply_x.pack(side = tkinter.TOP)
        label_apply_y.pack(side = tkinter.TOP)
        label_apply_direction.pack(side = tkinter.TOP)
        label_apply_type.pack(side = tkinter.TOP)
        label_apply_name.pack(side = tkinter.TOP)
        button_apply.pack(side = tkinter.TOP)

        ### END ###

        return


    # Adds row
    def add_row_circuit(self):

        self.circuit.add_row()
        self.draw_circuit()
        return


    # Clocks circuit one step
    def clock(self):

        self.circuit.clock()
        self.time_label.config(text = "Time = {}".format(self.circuit.get_time()))
        self.draw_circuit()
        return


    # Starts to clock and show each step
    def clock_continuosly(self):
        """Toggles continuous auto-clocking on/off (one Clock menu item
        doubles as both start and stop). While running, a background
        daemon thread calls self.clock() once a second so the canvas
        keeps updating; stopping waits briefly (time.sleep(2)) to let the
        in-flight clock() finish before the thread reference is dropped,
        then forces one final redraw."""

        # this is thread helper
        def clock_continuosly2():
            while(self.continuous):
                self.clock()
                time.sleep(1)
            return

        # When function called, thread on or off
        if(self.thread == None):
            self.thread = threading.Thread(target = clock_continuosly2)
            self.thread.daemon = True
            self.continuous = True
            self.thread.start()
        else:
            self.continuous = False
            time.sleep(2)
            self.thread = None
            self.draw_circuit()

        return


    # Clocks outcome on nonfeedback circuit
    def clock_outcome(self):

        self.circuit.clock_outcome()
        self.time_label.config(text = "Time = {}".format(self.circuit.get_time()))
        self.draw_circuit()
        return


    # Clocks from x to y (including y), note times should be in future as past
    # we cannot go
    def clock_range(self):
        """Opens a small dialog asking for a start/end time, then (on
        pressing "Go", via a background thread so the GUI stays
        responsive) clocks silently up to the start time and then clocks
        + redraws + pauses one second per tick from there to the end
        time, so you can watch that specific window of ticks play out."""

        # Window for asking limits
        self.clock_window = tkinter.Toplevel(self.window)

        clock_frame = tkinter.Frame(self.clock_window)
        clock_frame.pack(side = tkinter.TOP)

        clock_x_label = tkinter.Label(clock_frame, text = 'X')
        clock_y_label = tkinter.Label(clock_frame, text = 'Y')

        x = tkinter.IntVar()
        y = tkinter.IntVar()

        # Helper function to do clocking
        def clock_range2():

            x2 = x.get()
            y2 = y.get()

            if(x2 > y2 or x2 < self.circuit.get_time() or y2 < self.circuit.get_time()):
                messagebox.showinfo("Info", "Not okay range")
                return

            # Here clocks without visual effect as these are not in range
            while(self.circuit.get_time() < x2 - 1):
                self.circuit.clock()

            # HEre visuals next by next
            while(self.circuit.get_time() < y2):
                self.clock()
                time.sleep(1)

            return

        clock_x_entry = tkinter.Entry(clock_frame, textvariable = x)
        clock_y_entry = tkinter.Entry(clock_frame, textvariable = y)

        # thread so that visuals can be seen
        self.thread = threading.Thread(target = clock_range2)
        self.thread.daemon = True

        # this button activates
        clock_button = tkinter.Button(clock_frame, text = "Go", command = self.thread.start)

        clock_x_label.pack(side = tkinter.TOP)
        clock_x_entry.pack(side = tkinter.TOP)
        clock_y_label.pack(side = tkinter.TOP)
        clock_y_entry.pack(side = tkinter.TOP)
        clock_button.pack(side = tkinter.TOP)

        return


    # Connects manually all ports
    def connect(self):

        self.circuit.connect()
        messagebox.showinfo("Info", "Connecing ports")
        return


    # Destroys the rightmost column, plus gates
    def destroy_column_circuit(self):

        if(self.circuit.destroy_column()):
            self.draw_circuit()
        else:
            messagebox.showinfo("Info", "Cannot destroy column")
        return


    # Destroys the downmost row , gates also
    def destroy_row_circuit(self):

        if(self.circuit.destroy_row()):
            self.draw_circuit()
        else:
            messagebox.showinfo("Info", "Cannot destroy row")
        return


    # Draws the circuit
    def draw_circuit(self):
        """Redraws the entire canvas from scratch based on the circuit's
        current component grid.

        For each occupied tile: pick the .gif matching that component's
        class and on/off state (a long if-chain, since there's one image
        pair - "_ON"/"_OFF" - per component type), rotate it with
        rotate_img() to match the component's facing direction, and
        paint it at its grid position. A small white rectangle is then
        drawn on top at (add_x, add_y) to show where the next Add/Move
        action would apply.

        Note: `self.images` is reset and repopulated every call and kept
        as an instance attribute purely so Python doesn't garbage-collect
        the PhotoImage objects out from under the canvas - tkinter's
        canvas only keeps a weak reference to the image it's told to
        draw, so without holding a real reference somewhere the images
        would vanish (render as blank) almost immediately after being
        drawn."""

        # Clear
        self.canvas.delete("all")
        # We need to keep the reference of each -> otherwise losts them
        self.images = []

        # Size
        x = len( self.circuit.get_ports()) *self.SZ
        y = len( self.circuit.get_ports()[0] )*self.SZ

        # Set size
        self.canvas.config(width = x, height = y)

        # Get the ports
        ports = self.circuit.get_ports()

        # Start drawing
        for i in range( len(ports) ):
            for j in range( len(ports[0]) ):

                # The port under checking
                port = ports[i][j]

                # None case
                if( port == None ):
                    continue

                # Here we save the image
                image = 0


                # Determine image (file), from its class and state
                if( isinstance(port, and_.And) ):
                    if( port.get_state() ):
                        image = tkinter.PhotoImage(file = "AND_ON.gif").zoom(constants.SCALE_FACTOR)
                    else:
                        image = tkinter.PhotoImage(file = "AND_OFF.gif").zoom(constants.SCALE_FACTOR)
                if( isinstance(port, not_.Not) ):
                    if( port.get_state() ):
                        image = tkinter.PhotoImage(file = "NO_OFF.gif").zoom(constants.SCALE_FACTOR)
                    else:
                        image = tkinter.PhotoImage(file = "NO_ON.gif").zoom(constants.SCALE_FACTOR)
                if( isinstance(port, yes_.Yes) ):
                    if( port.get_state() ):
                        image = tkinter.PhotoImage(file = "YES_ON.gif").zoom(constants.SCALE_FACTOR)
                    else:
                        image = tkinter.PhotoImage(file = "YES_OFF.gif").zoom(constants.SCALE_FACTOR)
                if( isinstance(port, or_.Or) ):
                    if( port.get_state() ):
                        image = image = tkinter.PhotoImage(file = "OR_ON.gif").zoom(constants.SCALE_FACTOR)
                    else:
                        image = tkinter.PhotoImage(file = "OR_OFF.gif").zoom(constants.SCALE_FACTOR)
                if( isinstance(port, nor_.Nor) ):
                    if( port.get_state() ):
                        image = tkinter.PhotoImage(file = "NOR_ON.gif").zoom(constants.SCALE_FACTOR)
                    else:
                        image = tkinter.PhotoImage(file = "NOR_OFF.gif").zoom(constants.SCALE_FACTOR)
                if( isinstance(port, xor_.Xor) ):
                    if( port.get_state() ):
                        image = tkinter.PhotoImage(file = "XOR_ON.gif").zoom(constants.SCALE_FACTOR)
                    else:
                        image = tkinter.PhotoImage(file = "XOR_OFF.gif").zoom(constants.SCALE_FACTOR)
                if( isinstance(port, nxor_.Nxor) ):
                    if( port.get_state() ):
                        image = tkinter.PhotoImage(file = "NXOR_ON.gif").zoom(constants.SCALE_FACTOR)
                    else:
                        image = tkinter.PhotoImage(file = "NXOR_OFF.gif").zoom(constants.SCALE_FACTOR)
                if( isinstance(port, nand_.Nand) ):
                    if( port.get_state() ):
                        image = tkinter.PhotoImage(file = "NAND_ON.gif").zoom(constants.SCALE_FACTOR)
                    else:
                        image = tkinter.PhotoImage(file = "NAND_OFF.gif").zoom(constants.SCALE_FACTOR)
                if( isinstance(port, wire1.Wire_1) ):
                    if( port.get_state() ):
                        image = tkinter.PhotoImage(file = "WIRE1_ON.gif").zoom(constants.SCALE_FACTOR)
                    else:
                        image = tkinter.PhotoImage(file = "WIRE1_OFF.gif").zoom(constants.SCALE_FACTOR)
                if( isinstance(port, wire2.Wire_2) ):
                    if( port.get_state() ):
                        image = tkinter.PhotoImage(file = "WIRE2_ON.gif").zoom(constants.SCALE_FACTOR)
                    else:
                        image = tkinter.PhotoImage(file = "WIRE2_OFF.gif").zoom(constants.SCALE_FACTOR)
                if( isinstance(port, wire3.Wire_3) ):
                    if( port.get_state() ):
                        image = tkinter.PhotoImage(file = "WIRE3_ON.gif").zoom(constants.SCALE_FACTOR)
                    else:
                        image = tkinter.PhotoImage(file = "WIRE3_OFF.gif").zoom(constants.SCALE_FACTOR)
                if( isinstance(port, wire4.Wire_4) ):
                    if( port.get_state() ):
                        image = tkinter.PhotoImage(file = "WIRE4_ON.gif").zoom(constants.SCALE_FACTOR)
                    else:
                        image = tkinter.PhotoImage(file = "WIRE4_OFF.gif").zoom(constants.SCALE_FACTOR)
                if( isinstance(port, switchable_switch.Switchable_switch) ):
                    if( port.get_state() ):
                        image = tkinter.PhotoImage(file = "SWITCH_ON.gif").zoom(constants.SCALE_FACTOR)
                    else:
                        image = tkinter.PhotoImage(file = "SWITCH_OFF.gif").zoom(constants.SCALE_FACTOR)
                if( isinstance(port, bulb.Bulb) ):
                    if( port.get_state() ):
                        image = tkinter.PhotoImage(file = "BULB_ON.gif").zoom(constants.SCALE_FACTOR)
                    else:
                        image = tkinter.PhotoImage(file = "BULB_OFF.gif").zoom(constants.SCALE_FACTOR)
                if( isinstance(port, const_on.Const_on) ):
                    image = tkinter.PhotoImage(file = "CONST_ON.gif").zoom(constants.SCALE_FACTOR)
                if( isinstance(port, const_off.Const_off) ):
                    image = tkinter.PhotoImage(file = "CONST_OFF.gif").zoom(constants.SCALE_FACTOR)
                ### END ###

                # Turn image into right direction using helper function
                if( port.get_direction() == direction.EAST ):
                    image = rotate_img(image)
                elif( port.get_direction() == direction.SOUTH ):
                    image = rotate_img(rotate_img(image))
                elif( port.get_direction() == direction.WEST ):
                    image = rotate_img(rotate_img(rotate_img(image)))

                # Add port into reference list -> otherwise lost
                self.images.append(image)
                # Create image on canvas
                self.canvas.create_image( i*self.SZ, j*self.SZ, image = image, anchor = tkinter.NW )

        # Here we add white little marker into picture as well and add it
        rectangle = self.canvas.create_rectangle(self.add_x.get()*self.SZ, self.add_y.get()*self.SZ, (self.add_x.get() + 1/4)*self.SZ,\
        (self.add_y.get() + 1/4)*self.SZ, fill = "white")
        self.images.append(rectangle)

        return


    # Erases everything and return everything into beginning position
    def erase(self):

        self.circuit.erase()
        self.draw_circuit()
        messagebox.showinfo("Info", "Erased everything")
        return


    # Creates window, here asks for name where load the circuit
    def load(self):
        """Opens a small dialog asking for a filename, and on "OK"
        loads it via Circuit.open_file(), redrawing and reporting
        success/failure via a message box."""

        # Helper function, open file and draws circuit, shows also success
        def open2():
            if(self.circuit.open_file(self.load_name.get())):
                self.time_label.config(text = "Time = {}".format(self.circuit.get_time()))
                self.draw_circuit()
                messagebox.showinfo("Info", "Loaded")
            else:
                messagebox.showinfo("Info", "Cannot load, terminate load")
            return

        ### INIT ###

        #Init new window
        self.load_window = tkinter.Toplevel(self.window)

        #The loadfile is asked in this frame
        load_frame = tkinter.Frame(self.load_window)
        load_frame.pack(side = tkinter.TOP)

        # Ask name
        file_label = tkinter.Label(load_frame, text = "Filename")
        file_entry = tkinter.Entry(load_frame, textvariable = self.load_name)
        file_button = tkinter.Button(load_frame, text = "OK", command = open2 )

        # Pack
        file_label.pack(side = tkinter.TOP)
        file_entry.pack(side = tkinter.TOP)
        file_button.pack(side = tkinter.TOP)

        return


    # This pops a window where one can move marker
    def move_window(self):
        """Opens a small dialog with X/Y sliders for repositioning the
        white position marker (the same add_x/add_y used by the Add
        dialog) - lets you move the marker around independently of
        opening the full Add dialog, e.g. just to line up SWITCH/Add
        coordinates by eye."""

        #  Helper for drawing
        def draw_help(int):
            self.draw_circuit()
            return

        # help window
        self.move_window = tkinter.Toplevel(self.window)

        move_frame = tkinter.Frame(self.move_window)
        move_frame.pack(side = tkinter.TOP)

        #Ask x / here everything needed for that
        move_x = tkinter.Frame(move_frame)
        move_x.pack(side = tkinter.LEFT)
        x_label = tkinter.Label(move_frame, text = "X: ")
        x_scale = tkinter.Scale(move_frame, variable = self.add_x,\
        from_ = 0, to = len(self.circuit.get_ports()) - 1 , command = draw_help)
        x_label.pack(side = tkinter.LEFT)
        x_scale.pack(side = tkinter.LEFT)

        #Ask y
        move_y = tkinter.Frame(move_frame)
        move_y.pack(side = tkinter.RIGHT)
        y_label = tkinter.Label(move_frame, text = "Y: ")
        y_scale = tkinter.Scale(move_frame, variable = self.add_y,\
        from_ = 0, to = len(self.circuit.get_ports()[0]) - 1 , command = draw_help)
        y_scale.pack(side = tkinter.RIGHT)
        y_label.pack(side = tkinter.RIGHT)

        return


    # Similar to CLI version, see all possible outcomes on free inputs that are
    # switchable_switches
    def outcomes(self):
        """GUI equivalent of CLI's OUTCOMES command: in a background
        thread (so the redraws are actually visible one at a time rather
        than flashing past), saves the current circuit, turns off every
        Switchable_switch, then replays clock_outcome() + a 2-second
        pause once for the all-off case and once for every non-empty
        combination of switches turned on - showing the settled result
        of each possible input combination - before restoring the
        original circuit and redrawing it."""

        # Helper function does all hard work, used in thread to achieve visual update
        # from steps
        def outcomes2():

            # save into HOLDER current state
            self.circuit.connect()
            self.circuit.save_file("HOLDER")

            # find switches
            for i in range( len(self.circuit.get_ports()) ):
                for j in range( len(self.circuit.get_ports()[0]) ):

                    # reset them
                    port = self.circuit.get_ports()[i][j]
                    if(isinstance(port, switchable_switch.Switchable_switch)):
                        if(port.get_state()):
                            port.switch()

            # same grid when switches off
            self.circuit.save_file("HOLDER2")

            # take coordiantes from switches
            free_inputs = []

            for i in range( len(self.circuit.get_ports()) ):
                for j in range( len(self.circuit.get_ports()[0]) ):

                    port = self.circuit.get_ports()[i][j]

                    if(isinstance(port, switchable_switch.Switchable_switch)):
                        free_inputs.append( (i,j) )

            # Create all non-empty combinations from these coordiantes
            sublists = []

            for i in range(1, 1 + len(free_inputs)):
                tuples = list( itertools.combinations(free_inputs, i) )
                sublists.append(tuples)

            # start from empty case and then go through sublists cases:
            # the coordinates are switched on on these COORDINATES
            # we show the info one case by one, always loading the HOLDER2
            self.circuit.connect()
            self.circuit.clock_outcome()
            self.draw_circuit()
            time.sleep(2)
            self.circuit.open_file("HOLDER2")
            self.circuit.connect()
            for lista in sublists:
                for lista2 in lista:
                    for coords in lista2:
                        self.circuit.get_ports()[coords[0]][coords[1]].switch()
                    self.circuit.clock_outcome()
                    self.draw_circuit()
                    time.sleep(2)
                    self.circuit.open_file("HOLDER2")
                    self.circuit.connect()

            # In the end return the original grid
            self.circuit.open_file("HOLDER")
            self.circuit.connect()
            self.draw_circuit()

            return

        # jusr start thread here
        self.thread = threading.Thread(target = outcomes2)
        self.thread.daemon = True
        self.thread.start()
        return


    # Creates save window to save into file
    def save(self):
        """Opens a small dialog asking for a filename, and on "OK"
        saves the current circuit via Circuit.save_file(), reporting
        success/failure via a message box."""

        # Helper function, this actually does saving, shows also success
        def save2():
            if(self.circuit.save_file(self.save_name.get())):
                messagebox.showinfo("Info", "Saved")
            else:
                messagebox.showinfo("Info", "Cannot save, terminate save")
            return

        #Init new window
        self.save_window = tkinter.Toplevel(self.window)

        #The loadfile is asked in this frame
        save_frame = tkinter.Frame(self.save_window)
        save_frame.pack(side = tkinter.TOP)

        # Ask name
        save_label = tkinter.Label(save_frame, text = "Savename")
        save_entry = tkinter.Entry(save_frame, textvariable = self.save_name)
        save_button = tkinter.Button(save_frame, text = "OK", command = save2 )

        # Pack
        save_label.pack(side = tkinter.TOP)
        save_entry.pack(side = tkinter.TOP)
        save_button.pack(side = tkinter.TOP)


    # Sets new circuit
    def set_circuit(self, circuit):

        self.circuit = circuit
        return


    # Starts mainloop of mainwindow > return value indicaring whether to cli or
    # quit totally
    def start(self):
        """Un-hides the window and runs tkinter's blocking mainloop().
        Execution only continues past mainloop() once the window has
        been closed one way or another (Quit or CLI menu item - see
        quit()/to_cli() below), at which point the `to_cli` flag set by
        whichever of those was used tells main.py whether to switch to
        the CLI (2) or end the whole program (0)."""

        self.window.update()
        self.window.deiconify()
        self.time_label.config(text = "Time = {}".format(self.circuit.get_time()))
        self.draw_circuit()
        self.window.mainloop()

        # When quits the mainloop, see to_cli to determine where to go

        if(self.to_cli):
            return(2)
        else:
            return(0)


    # Switches switchable_switch if add_x, add_y on suitable port
    # otherwise says not okay
    def switch(self):

        x = self.add_x.get()
        y = self.add_y.get()

        port = self.circuit.get_ports()[x][y]

        if( isinstance(port, switchable_switch.Switchable_switch)):
            port.switch()
        else:
            messagebox.showinfo("Info", "Not a Switchable_switch")

        # draws changes
        self.draw_circuit()
        return


    # Quit -> destroy window and to_cli false to end this for good
    def quit(self):

        self.window.destroy()
        self.to_cli = False
        return


    # to_cli only withdraws window to wait fotit to re emerge if from cli
    # we decide to return
    def to_cli(self):
        """Leaves the GUI mainloop (via window.quit(), which just stops
        mainloop() without destroying the window - unlike quit() above)
        so start() can return control to main.py with to_cli = True,
        telling it to switch to the CLI. The window itself is only
        hidden (withdraw()), not destroyed, so switching back to the GUI
        later can simply deiconify() and resume rather than rebuilding
        everything from scratch."""

        if(self.continuous):
            self.clock_continuosly()
        messagebox.showinfo("Info", "To command line interface")
        self.window.withdraw()
        self.window.quit()
        self.to_cli = True
        return


    ### FUNCTIONS END ###

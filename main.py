"""Entry point for the digital circuit simulator.

Run with:  python3 main.py

This must be run with all the .py files, .gif images, and the
STANDARD_GRID file in the same working directory - the GUI and Circuit
code load images and save files by bare filename (e.g. "AND_ON.gif",
"STANDARD_GRID"), resolved relative to the current working directory
rather than to this script's location.

At startup you're asked to choose GUI or CLI mode; from either mode you
can switch to the other (GUI's "CLI" menu item / CLI's "GUI" command)
or quit outright, without restarting the whole process - both share the
same underlying Circuit instance, so switching modes preserves whatever
you've built so far.

Note: the Window object is created unconditionally below, before the
mode prompt even appears, since `kehys`/`cli` both need to exist so
either can be switched to later. In practice this means a Tk root
window is created (see window.py's Window.__init__, which immediately
hides it again) even if you only ever choose CLI mode - so a display
(or a virtual one, e.g. Xvfb, for headless/CI use) is required either
way.
"""

import circuit
import constants
import CLI
import window


# The main "outer frame" for process


# The starter function
def main():


    # piiri -> circuit, main compnent
    # kehys -> window, GUI
    # cli -> terminal, CLI
    piiri = circuit.Circuit("Circuit")
    piiri.open_file("STANDARD_GRID") # STANDARD_GRID is the standard "map"

    kehys = window.Window("Window", piiri)
    cli = CLI.CLI("Cli", piiri)

    # The "safety loop" in case of errors, we should not be able to get
    # another loop here. Just good programming style I guess
    # Pretty sad that python does not have goto statement though
    while(True):

        # mode keeps record whether we quit or not
        mode = -1
        # Here we ask for the mode first time
        while(True):

            print(" => STARTING...")
            print(" => CHOOSE MODE:")
            print(" => 1 - GUI, 2 - CLI, 0 - QUIT") # mode works like these
            inpt = input(" => INSERT COMMAND: ")

            if(inpt != '1' and inpt != '2' and inpt != '0'):
                print(" => BAD INPUT")
            else:
                mode = int(inpt)
                break

        # This is the main loop, the loop gets mode updates from kehys.start()
        # and cli.start() loops that then indicate whether to quit or switch mode
        while(True):

            try:
                if( mode == 0 ):
                    print(" => ENDING...")
                    return
                elif( mode == 1 ):
                    mode = kehys.start()
                elif( mode == 2 ):
                    print(" => ENTERING CLI")
                    mode = cli.start()

            except:
                print(" => ERROR OCCURED, THIS IS NOT NORMAL BEHAVIOUR, RESTARTING NOW")
                break


# Guard
if(__name__ == "__main__"):
    main()

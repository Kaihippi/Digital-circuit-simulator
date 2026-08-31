# Digital Circuit Simulator

A logic-gate/circuit simulator built in Python, originally submitted as
a personal project for Aalto University's CS-A1121 course. You place
components (logic gates, wires, switches, a lightbulb) on a grid, wire
them together, and step the simulation forward tick by tick to watch
signals propagate. Both a Tkinter GUI and a text-based CLI are included
and can be freely switched between at runtime.

## Requirements

- Python 3 with Tkinter (usually included; on Debian/Ubuntu:
  `sudo apt install python3-tk` if it's missing)
- No third-party packages - everything else is Python standard library.

## Running it

All the `.py` files, the `.gif` component artwork, and `STANDARD_GRID`
must stay in the same folder (the code loads them by bare filename,
resolved relative to wherever you run the command from) - that's why
they're kept flat at the repository root rather than split into
subfolders.

```bash
python3 main.py
```

You'll be asked to choose a mode:

```
1 - GUI, 2 - CLI, 0 - QUIT
```

From either mode you can switch to the other without restarting
(GUI: "CLI" menu item · CLI: `GUI` command) - both operate on the same
underlying circuit, so nothing you've built is lost when switching.

**Note:** because of how the two modes are wired up in `main.py`, a
Tkinter window is created at startup regardless of which mode you pick
- so even CLI-only use needs a display available (a virtual one, e.g.
`Xvfb`, works fine for headless/CI use).

## GUI overview

The GUI window opens with a menu bar offering:

- **Add** - opens a dialog to place a component at a chosen (X, Y),
  facing a chosen direction, with a chosen name.
- **Move** - repositions the on-canvas white marker (used by Add and
  Switch to indicate which tile you're targeting).
- **Connect** - manually re-runs the connection logic (useful if
  something looks unconnected after several edits).
- **Switch** - toggles the switch under the marker, if there is one.
- **Width / Height** - grow or shrink the grid.
- **Clock** - step the simulation once, continuously, over a chosen
  time range, to its settled outcome, or show every possible outcome
  across all switch combinations (see below).
- **Load / Save** - read/write a circuit to a text file.
- **Erase** - reset to an empty grid.
- **CLI** - switch to the command-line interface.

## CLI overview

Commands are colon-separated strings, typed at the `INSERT COMMAND`
prompt. The full list (see the docstring at the top of `CLI.py` for
more detail on each):

```
ADD_ROW / ADD_COLUMN
ADD_PORT:<TYPE>:<X>:<Y>:<DIRECTION>:<NAME>
CONNECT
CLOCK
CLOCK_CONTINUOUSLY
CLOCK_OUTCOME
CLOCK_RANGE:<X>:<Y>
DESTROY_ROW / DESTROY_COLUMN
ERASE
GUI
LOAD:<FILENAME>
SAVE:<FILENAME>
STATUS
SWITCH:<X>:<Y>
OUTCOMES
QUIT
```

Component `<TYPE>` values: `AND`, `NAND`, `OR`, `NOR`, `XOR`, `NXOR`,
`NOT`, `YES`, `WIRE1`, `WIRE2`, `WIRE3`, `WIRE4`, `SWITCHABLE_SWITCH`,
`CONST_ON`, `CONST_OFF`, `BULB`. `<DIRECTION>` is one of `NORTH`,
`SOUTH`, `EAST`, `WEST`.

Example session - a switch driving a NOT gate driving a bulb:

```
ADD_PORT:CONST_ON:0:0:NORTH:src
ADD_PORT:NOT:1:0:NORTH:notgate
ADD_PORT:BULB:2:0:NORTH:bulb
CONNECT
CLOCK
STATUS
```

## Component reference

- **Logic gates** (2-input: AND, NAND, OR, NOR, XOR, NXOR; 1-input:
  NOT, YES) - take input(s) from the side(s) their type dictates and
  compute a new state each tick.
- **Wires** - pass current through unchanged. WIRE1 goes straight,
  WIRE2/WIRE3 turn right/left, WIRE4 splits one input into two outputs.
- **Switches** - CONST_ON and CONST_OFF are fixed; SWITCHABLE_SWITCH
  can be toggled by the user (via the SWITCH command/menu item) and
  is what the OUTCOMES feature enumerates over.
- **Bulb** - the visual "sink"; lights up when it receives current, has
  no output of its own.

A component's *direction* controls both which way its artwork is drawn
and which neighbouring tile(s) it accepts input from / sends output
to - see the docstring in `direction.py` for the details.

## Save file format

Circuits are saved as small text files, e.g. `demos/ASSARI_1.txt`:

```
<width>
<height>
<starting time>
<TYPE>:<x>:<y>:<DIRECTION>:<name>
<TYPE>:<x>:<y>:<DIRECTION>:<name>
...
```

Component states are *not* saved - only type, position, direction, and
name - so reloading a save always starts every component from its
default initial state rather than resuming exactly where you left off.
See `circuit.py`'s `open_file()`/`save_file()` docstrings for the full
details.

Two example circuits are included in `demos/`, load either with e.g.
`LOAD:demos/ASSARI_1.txt` (CLI) or the Load dialog (GUI).

## Project layout

```
main.py              Entry point; mode selection loop
circuit.py            Circuit grid: connection logic, clocking, save/load
CLI.py                Text-based interface
window.py             Tkinter GUI
component.py           Base class for everything placeable on the grid
logicport.py           Base class for logic gates
One_in_one_port.py      Base class for 1-input gates
Two_in_one_port.py      Base class for 2-input gates
and_.py, or_.py, ...    Individual gate implementations
wire.py                 Base class for wires
One_in_one_out_wire.py  Base class for non-splitting wires
wire1.py..wire4.py      Individual wire implementations
switch.py               Base class for switches
const_on.py/const_off.py  Fixed-value switches
switchable_switch.py    User-toggleable switch
bulb.py                 Output/sink component
direction.py            Direction (facing) helper functions
constants.py            Shared drawing constants
*.gif                   Component artwork (one ON/OFF pair per type)
STANDARD_GRID           Default empty grid loaded at startup
demos/                  Example circuit save files
docs/                   Original planning & final project documentation (PDF, Finnish)
```

## Known quirks

A few things worth knowing if you extend this code (documented in more
detail as comments at the relevant lines):

- `CLI.py`'s `ADD_COLUMN` command has a typo (`self.ciruit` instead of
  `self.circuit`) and currently always fails silently with "BAD INPUT".
  Use the GUI's Width > Widen menu item instead, or resize via a save
  file's header dimensions.
- The `switch.py` base class is named `Swicth` (a typo) - left as-is
  since several other files subclass it by that exact name.
- `Window.__init__` sets an instance attribute `self.to_cli` (a bool
  flag) with the same name as the `to_cli()` method defined later in
  the same class; this only works safely because of the order things
  happen in `__init__` - see the comment at that line in `window.py`.
- Save files don't preserve component on/off state, only their
  type/position/direction/name (noted by the original author as an
  intentional simplification, not an oversight).

## Documentation

`docs/` contains the three PDF documents (in Finnish) written
alongside this project for the course: an initial general plan
(`Yleissuunnitelma.pdf`), a technical plan (`Tekninen_suunnitelma.pdf`),
and the final project report (`Y2_projekti_dokumentti.pdf`).

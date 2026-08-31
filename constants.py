"""Shared drawing constants used by the GUI (see window.py).

All port artwork (the .gif files alongside this module) was drawn at
18x18 pixels. SQUARE_SIZE is the on-screen size each tile is actually
drawn at, and SCALE_FACTOR is how much the original images need to be
zoomed to reach that size (tkinter's PhotoImage.zoom() only accepts
integer factors, which is why SQUARE_SIZE is chosen as a whole multiple
of ORIGINAL_IMAGE_SIZE).
"""

# IMAGES USED TO CREATE PORTS ARE 18x18
ORIGINAL_IMAGE_SIZE = 18
SQUARE_SIZE = ORIGINAL_IMAGE_SIZE*3
SCALE_FACTOR = int(SQUARE_SIZE/ORIGINAL_IMAGE_SIZE) # Tämän laskun suluissa täytyy
                                                    # olla kokonaisluku, muuten hukka perii
                                                    # eli ei toimi
                                                    # (translation: the value inside these
                                                    # parentheses must be a whole number,
                                                    # otherwise things quietly stop working)

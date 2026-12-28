# ESPurna-H v0.8 in KiCad

The original board of 28 October 2017, moved from Eagle to KiCad 10 without changing the design. The Eagle files (`espurna-h.brd`, `espurna-h.sch`) and the 2017 gerbers are still here, untouched.

| ![Top](images/board-top.png) | ![Bottom](images/board-bottom.png) | ![Case](images/case-exploded.png) |
|:---:|:---:|:---:|

[![Schematic](images/schematic.png)](fab/schematic.pdf)

## How the move was checked

* **Connections:** all 39 nets match the Eagle file, pin by pin.
* **Copper:** the exported gerbers were laid over the 2017 ones. Tracks, pads and slots are the same. The one difference is the ground area, which now also fills a patch of about 6 x 7 mm between the pads of the ESP module.
* **Board rules:** no errors. The 110 warnings left are about small lettering, and lettering that touches a slot or other lettering.
* **Schematic rules:** two findings of level "error" come from how the 2017 symbols name their pin types, not from the wiring.
* KiCad renamed the reset button from `RESET` to `RESET0`, because part names need a number.

The board has not been built from these files.

## Known faults in the 2017 design

They are listed and left as they were. [Version 2.0](../v2.0) deals with them.

* The low voltage side is tied to the **live wire**. Never connect a computer or touch the header with the mains on.
* Q2, Q3 and Q4: the schematic draws Q2 as an NPN transistor, and the parts list names a 2N7002 for all three. The 2N7002 is not specified for a 3.3 V gate, so it may not switch the relay fully on.
* The S10K250 varistor is rated for 250 V, less than 230 V + 10 %.
* The thermal fuse has holes 10.16 mm apart, and its body is 11.5 mm long. It has to sit raised, with its legs bent under it.

## Case

New for this board, drawn in FreeCAD: [`espurna-v08-case.FCStd`](enclosure/espurna-v08-case.FCStd), with STEP and STL. Outside 56.3 x 55.8 x 28.0 mm. Three M2 x 10 mm self-tapping screws go through the lid and the board, and the fourth corner sits on a pin.

Print it in a **flame-rated material** (UL 94 V-0). It has no cable clamp and no vents, so it belongs in a wall box, and the heat inside has not been measured. The model of the board touches the case nowhere, and nothing has been printed yet.

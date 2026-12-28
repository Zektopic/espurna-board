# ESPurna-H v2.0

A smaller version of the [ESPurna-H v0.8](../v0.8) wall switch, drawn in KiCad 10. It measures current with an ACS712 instead of the HLW8012, measures mains voltage through two safety capacitors, and takes **either an ESP-12F (ESP8266) or an ESP32-C3 SuperMini**.

> **This board has never been built.** Every check described here was done by software. It switches 230 V, so read [Before it goes near the mains](#before-it-goes-near-the-mains) first.

| ![With the ESP8266](images/esp8266-3d.png) | ![With the ESP32-C3](images/esp32c3-3d.png) |
|:---:|:---:|
| [With the ESP8266](#build-1-esp8266-esp-12f) | [With the ESP32-C3](#build-2-esp32-c3-supermini) |

Both builds use the same bare board and the same case. They differ in the controller and ten small parts, so each has its own circuit and pictures below.

## What changed from v0.8

| | v0.8 | v2.0 |
|---|---|---|
| Board | 50.2 x 50.2 mm | **50.0 x 43.2 mm**, 14 % less area |
| Case, outside | 56.3 x 55.8 x 28.0 mm | 56.4 x 48.8 x 28.0 mm |
| Controller | ESP-12F | ESP-12F **or** ESP32-C3 SuperMini |
| Supply | HLK-PM01, then AMS1117-3.3 | The same two parts |
| Current | HLW8012 with a 1 mΩ shunt | ACS712-20A, isolated |
| Voltage | HLW8012 with a resistor chain | Two 100 pF Y2 capacitors and an op amp |
| Low voltage side | Tied to the live wire | Not tied to the mains, though only basic insulated |
| Relay driver | 2N7002, not specified at 3.3 V | AO3400A, fully on at 2.5 V |
| Supply fuse | 5 x 20 mm glass, 500 mA | Surface mount, 1 A time lag |
| Varistor | S10K250, below 230 V + 10 % | S10K300 |

By estimate, 2 to 3 mm of the width is there for the ESP32-C3 option and its row of pads.

## Choosing the controller

![Bare board with the marks](images/board-bottom-bare.png)

Fit one controller, never both. Parts that only the ESP8266 needs have a **white dot** in the middle of their place, and beside it where there was room. The legend on the board says the same.

| | ESP-12F | ESP32-C3 SuperMini |
|---|---|---|
| Controller | U4 | U5 |
| Leave off | U5 | **U4, U6, C16, C17, SW1, R11, R12, R13, R14, R15** |
| Strapping resistors | R13 (GPIO0), R14 (GPIO2), R15 (GPIO15) | None. Its own start pins (GPIO2, 8, 9) are left open |
| Voltage and current | Take turns on A0, through U6 | Read directly on GPIO3 and GPIO4 |
| Programming | J2, serial 3.3 V | Its own USB socket |

[The assembly drawing](fab/assembly.pdf) shows the parts to leave off in red. The [parts list](fab/bom.csv) has a "Fit with" column. The KiCad project holds both builds on one sheet ([PDF](fab/schematic.pdf)).

![Assembly drawing](images/assembly.png)

## Build 1: ESP8266 (ESP-12F)

### Circuit

[![ESP8266 circuit](images/esp8266-circuit.png)](fab/schematic-esp8266.pdf)

[Open as PDF](fab/schematic-esp8266.pdf)

### Board

| ![Top](images/esp8266-top.png) | ![Bottom](images/esp8266-bottom.png) |
|:---:|:---:|
| Top | Bottom |

3D file: [`espurna-v2-esp8266.step`](fab/espurna-v2-esp8266.step)

### Why a CD4066B

The ESP8266 has one analog pin. U6 is a set of analog switches that connects either the voltage signal or the current signal to it. That is simpler than adding a converter chip, and gives rougher readings. The CD4066B is specified from 3 V, so 3.3 V is at the low end of its range. A **74HC4066** in the same SO-14 case has the same pins and is the better choice at 3.3 V.

## Build 2: ESP32-C3 SuperMini

### Circuit

[![ESP32-C3 circuit](images/esp32c3-circuit.png)](fab/schematic-esp32c3.pdf)

[Open as PDF](fab/schematic-esp32c3.pdf)

The ESP32-C3 has several analog pins, so it needs no analog switch and none of the strapping resistors.

### Board

| ![Top](images/esp32c3-top.png) | ![Bottom](images/esp32c3-bottom.png) |
|:---:|:---:|
| Top | Bottom |

3D file: [`espurna-v2-esp32c3.step`](fab/espurna-v2-esp32c3.step)

### Fitting the module

1. Cover the bare ESP-12F pads and the space between them with **polyimide tape**. Leave the twelve U5 pads free. The legs of the USB socket stick out about 0.2 mm under the module and would otherwise touch the ESP-12F pads, one of which is the LED signal.
2. Lay the module flat, component side up, with the USB socket towards the "USB here" arrow.
3. Solder it through its own holes, without pin headers. Pins 0, 1, 20 and 21 have no pads and stay free.

The board feeds the module's 3V3 pin. Its 5V pin has a pad but no connection, so USB can't power the relay side.

The 3D model is the ESP32-C3 from [esp32-unified-supermini-kicad](https://github.com/Zektopic/esp32-unified-supermini-kicad). Its pins match this footprint. SuperMini boards from different sellers vary a little, so hold yours against the pads before soldering.

## How the mains voltage is measured

C1 and C2 are 100 pF safety capacitors, class Y2 or better, one on each mains wire. The tiny current they pass goes into U7, an op amp with 27 nF feedback, so the output is the mains voltage divided by the ratio of the capacitors. It does not matter which wire is live or whether the low voltage side floats.

This was simulated in ngspice, tolerances included ([script](docs/voltage-sense-sim.py)):

| Case | Mains to V_SENSE | Phase | Range at the pin |
|---|---|---|---|
| 230 V, 50 Hz | 1 / 918.5 | +0.16° | 0.13 to 0.84 V |
| 300 V | 1 / 918.5 | | 0.02 to 0.95 V |
| 60 Hz | 1 / 918.5 | -0.33° | |
| C1 5 % high and C2 5 % low | 1 / 916 | | |
| The same, with the low side earthed on the bench | 1 / 875 | | |
| 2500 V surge | recovers | | 0.14 to 0.89 V afterwards |

The usual hobby values found online for this kind of sensor were tried first. These did not work:

* **2.2 MΩ across each 100 pF capacitor.** At 50 Hz the capacitor is 32 MΩ, so the resistor carries 14 times more current, clips the signal (44 % distortion) and bridges the safety part. 100 pF needs no bleed resistor.
* **A bias of 1.65 V.** The analog pin of a bare ESP-12F takes 0 to 1.0 V. Here the signal rests at 0.485 V.
* **Schottky clamp diodes.** Their leakage through megohm bias resistors shifts the reading and gave 34 % distortion. D2 is a low leakage BAV199.
* **Clamping to 3.3 V.** That does not protect a 1 V pin. Here U7 runs from 3.3 V and a divider follows it, so the pin can't pass 1.0 V.
* **The version without a second capacitor** ties neutral to the circuit's ground.

## What the firmware needs

No firmware is included, and stock ESPurna has no definition for this board. These are the numbers for one.

| Signal | ESP-12F | ESP32-C3 | Notes |
|---|---|---|---|
| Relay | GPIO12 | GPIO10 | High switches on. R17 keeps it off during start |
| Button | GPIO4 | GPIO6 | Low when pressed. External 10 k pull-up |
| LED | GPIO2 | GPIO7 | High lights it. On J2 "LED", up to about 10 mA |
| V_SENSE | A0 with GPIO14 high | GPIO3 (ADC1) | |
| I_SENSE | A0 with GPIO13 high | GPIO4 (ADC1) | |

* **ESP8266:** never set GPIO13 and GPIO14 high together. After switching, wait about 1 ms and throw the first samples away.
* **ESP32-C3:** use 2.5 dB attenuation (0 to 1.05 V) and the calibrated reading.
* **Voltage:** `V = (V_SENSE - mean) x 918.5`, mean about 0.485 V.
* **Current:** `I = -(I_SENSE - mean) / 0.0189`, mean about 0.47 V. The minus sign is there because the load current enters the sensor at IP-. The ACS712 alone has about 0.1 A of noise, so loads under roughly 25 W will read poorly.
* Take the mean over whole mains cycles, and the RMS from what is left after removing it. With the ESP8266 the two readings are taken in turns, so work out real power from alternating samples or accept an estimate.
* **Calibrate each board** against a known meter. The capacitors are 5 % parts.

J2 has the same order as on v0.8: 1 IO0, 2 GND, 3 TX, 4 LED, 5 RX, 6 button, 7 GND, 8 3V3, 9 5V, 10 GND. TX, RX and IO0 reach the ESP-12F only.

## Wiring

| Terminal | Connect |
|---|---|
| N, N | Neutral in, and neutral to the load |
| NO | Load, on when the relay is on |
| L | Live in |
| NC | Load, on when the relay is off |

The two fuses protect the board's own supply only. The load runs through the terminal, U2 and the relay, so the circuit needs a breaker of **10 A or less**. The terminal takes wire up to 1.5 mm².

## Before it goes near the mains

Parts of this board are at 230 V. If you are not trained to work on mains, have someone who is check it.

* The relay and the ACS712 give **basic** insulation only. Treat the whole low voltage side as live: use an insulated button and LED, and never connect a computer while mains is connected. This holds for the ESP32-C3's USB socket too.
* Load firmware on the bench with the mains terminal empty. Later updates go over Wi-Fi.
* Switch off at the breaker before opening the case.

Do these in order on the first board:

1. Look for solder bridges, above all around U2, C1, C2 and the slots. Wash off the flux.
2. Feed 5 V into J2 with the mains terminal empty. Check 3.3 V, the relay, the button and the voltages at rest (0.485 V and 0.47 V).
3. Have the insulation between the mains terminal and J2 tested with a proper insulation tester.
4. First mains power: through an RCD, a series lamp or an isolating transformer, in the closed case.
5. Compare voltage and current with a known meter, then calibrate.
6. Run it at full load for an hour in its final place and measure the heat. F1 must stay **below 58 °C** in normal use, or it can open by itself. For more than about 6 A, order the board with 2 oz copper.
7. Try the Wi-Fi range with the case in its final place.

## Case

| ![Closed](images/case-closed.png) | ![Apart](images/case-exploded.png) |
|:---:|:---:|
| Closed | Apart |
| ![ESP8266 build beside its case](images/case-esp8266.png) | ![ESP32-C3 build beside its case](images/case-esp32c3.png) |
| ESP8266 build, turned over beside the base | ESP32-C3 build, turned over beside the base |

The FreeCAD file [`espurna-v2-case.FCStd`](enclosure/espurna-v2-case.FCStd) is the design file. STEP and STL are exported from it. The same case fits both controllers.

* Outside 56.4 x 48.8 x 28.0 mm, walls 2.2 mm.
* Two M2 x 10 mm self-tapping screws hold the lid and the board. Their heads sit about 15 mm down in 4.2 mm holes, out of reach of a finger. Two hooks hold the terminal side.
* **Closing it:** put the board in, wire it, lower the lid about 1 mm towards the screw side, slide it back to the hooks, then fit the screws.
* The USB socket can't be reached with the case closed. That is on purpose.
* Print it in a **flame-rated material** (UL 94 V-0), base as it stands, lid upside down, no supports. Ordinary PLA is not suitable.
* It has no cable clamp. It is meant for a wall box or another place that holds the cables.
* There are no vents. The heat inside has not been measured.

## What was checked

| Check | Result |
|---|---|
| Schematic rules in KiCad | 0 errors, 0 warnings |
| Board rules in KiCad, board compared with schematic | 0 errors, 0 warnings, nothing unconnected |
| Circuit of each build compared with the full project | Same parts and connections, minus the parts left off |
| Pin tables typed from the data sheets against the board | 118 pins, 0 differences |
| Separate connection check on the finished copper | 38 nets, each in one piece |
| Mains to low voltage, through air | 3.3 mm or more |
| Mains to low voltage, over the surface | 4.0 mm or more, with slots under C1, C2, U2 and the relay |
| Between mains conductors of different polarity | 2.5 mm or more |
| ESP32-C3 module to the nearest part or solder pad outside it | 0.4 mm or more beside it. Under it, tape is needed |
| Case against both board models | Nothing touches |

These distances suit basic insulation at 230 V. They are not a certificate, and the board has not been assessed against any standard.

Three part numbers deserve a look before ordering: **C1 and C2** must be class Y2 or better in size 1808, whichever maker you choose, **C8 and C9** must be C0G, and the **ACS712** must be the 20 A version.

## Files

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 10 project, with its own symbols, footprints and 3D parts |
| `fab/` | Gerbers, parts list, positions, schematics (both builds together and one each), assembly drawing, STEP for both controllers |
| `enclosure/` | FreeCAD design, STEP and STL |
| `docs/` | The voltage sensor simulation |

Board to order: 2 layers, 1.6 mm, smallest track and gap 0.2 mm, smallest hole 0.3 mm, milled slots 1 mm.

## Credit and licence

Based on the ESPurna-H by Xose Pérez ([tinkerman.cat](https://tinkerman.cat)). Licensed like the original, [CC BY-SA 3.0](http://creativecommons.org/licenses/by-sa/3.0/). The ESP32-C3 3D model is under the MIT licence, [included beside it](kicad/libs/3d/ESP32-C3-SuperMini.LICENSE.txt). See the [main README](../../README.md) for the licence and the disclaimer, which apply here too.

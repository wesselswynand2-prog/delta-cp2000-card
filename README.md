# Delta CP2000 VFD Card

A Home Assistant dashboard card for **Delta CP2000** variable frequency drives — by **Hamlet Elektries**.

![preview](preview.png)

*Left: speed mode. Right: pressure (PID) pump screen.*

**What it looks like**

The card copies the drive's keypad: a backlit LCD with the **F / H / A** lines, F1–F4 soft keys, ERR / COM / RUN lights, and the same key layout:

| | | |
|---|---|---|
| ESC | ▲ | MENU |
| ◀ | ENTER | ▶ |
| HAND | ▼ | AUTO |
| RUN | FWD/REV | STOP/RESET |

**What the keys do**

| Key | Function |
|---|---|
| ▲ / ▼ | Change the speed — **F** blinks on the LCD |
| ENTER | Send the new speed to the drive |
| ESC | Cancel the speed change and go back to the start page |
| ◀ / ▶ | Previous / next LCD page (Main, Power, Motor, Info, All values) |
| RUN | Start (tap twice to confirm) |
| STOP/RESET | Stop when running, reset a trip when faulted (stop never asks) |
| FWD/REV | Change direction (only if `allow_reverse: true`) |
| **F1–F4, MENU, HAND, AUTO** | **Your choice** — see *Assignable keys* below |

The drive's faults show on the LCD in plain words (e.g. `uC — Under-current (possible dry run)`), and "NO COMMS" shows when the RS-485 link drops. Tap a value on the LCD to open its history.

---

## Two ways to connect: RS-485 or HA entities

Pick **Control mode** at the top of the card editor. The editor only shows the fields for that mode.

### Mode 1 — RS-485 Modbus (`mode: modbus`)
The card talks to the drive directly over Home Assistant's Modbus integration, using the package in `examples/`. It reads the drive's raw status and fault words and decodes them itself, and RUN/STOP/RESET/speed write straight to the drive.

### Mode 2 — Home Assistant entities (`mode: entities`)
Use sensors, switches and scripts you **already have** in Home Assistant, e.g. from ESPHome, a PLC, Node-RED or another integration. No Modbus package is needed.

| Card field | Use any… | Meaning |
|---|---|---|
| `entities.output_frequency` | sensor | Actual Hz (required) |
| `entities.running` | binary_sensor / switch / sensor | on (or > 0) = running |
| `entities.fault` | binary_sensor **or** sensor | on = fault; a number = fault code (decoded); text = shown as-is |
| `entities.reverse` | binary_sensor / switch | on = reverse |
| `entities.remote` | binary_sensor | on = remote/AUTO (shown on the LCD) |
| other readings (A, V, kW, rpm, pressure, kWh…) | sensor | as in Modbus mode |
| `control.run_entity` | **switch** / button / script | START — a switch is turned **on** |
| `control.stop_entity` | **switch** / button / script | STOP — a switch is turned **on** (and START off). Empty = STOP turns the START switch off |
| `control.app_control_entity` | switch / input_boolean | Middle **APP CONTROL** key toggles it. While it is **off**, RUN / speed / reset from the card are blocked (STOP always works) |
| `control.pulse_seconds` | number | `0` = switches stay on. e.g. `1` = START/STOP switches are switched off again after 1 s (push-button pulse to the drive's DI terminals) |
| `control.reset_entity` | button / script | STOP/RESET when faulted |
| `control.setpoint_entity` | number / input_number | Speed (Hz) set with ▲ ▼ ENTER and preset keys |
| `control.direction_entity` | switch / input_boolean | on = REV |

```yaml
type: custom:delta-cp2000-card
mode: entities
name: Borehole Pump
entities:
  running: binary_sensor.borehole_running
  fault: binary_sensor.borehole_trip
  output_frequency: sensor.borehole_hz
  output_current: sensor.borehole_amps
  pid_feedback: sensor.borehole_pressure
control:
  run_entity: switch.borehole_start
  stop_entity: switch.borehole_stop
  app_control_entity: switch.borehole_app_control
  setpoint_entity: number.borehole_speed
```

In entities mode the bottom row is **RUN · APP CONTROL · STOP/RESET** (in Modbus mode the middle key is FWD/REV).

Anything left empty shows "—"; a key with nothing assigned tells you so when tapped.

## 1. Install the card (HACS)

1. HACS → ⋮ → **Custom repositories**
2. Repository: `https://github.com/wesselswynand2-prog/delta-cp2000-card` — Type: **Dashboard**
3. Find **Delta CP2000 VFD Card** → **Download** → reload the browser

Updates you push to GitHub (as a new release) show up in every client's HACS.

## 2. Connect the drive (Modbus mode only)

Copy [`examples/cp2000_modbus_package.yaml`](examples/cp2000_modbus_package.yaml) to `/config/packages/cp2000_vfd.yaml`, change the port (or gateway IP) and restart Home Assistant.

### Drive parameters

| Parameter | Set to | Why |
|---|---|---|
| 09-00 | 1 | Modbus address (= `slave`) |
| 09-01 | 9.6 | Baud rate (= `baudrate: 9600`) |
| 09-04 | 12 | 8,N,1 RTU |
| 09-03 | 0.0 (or 5.0) | Comm time-out; set >0 if the drive must trip on lost comms |
| 00-20 | 1 = RS-485 | Only if HA sets the speed |
| 00-21 | 2 = RS-485 | Only if HA starts/stops the drive |

**Monitor only?** Leave 00-20 / 00-21 on terminals/keypad and set `show_controls: false`.

### Wiring

RS-485 on the CP2000 control terminals **SG+ / SG-** → USB-RS485 adapter on the HA box (or an RS-485/Ethernet gateway). Twisted pair, 120 Ω termination at both ends of the bus.

## 3. Add the card

Add card → search **Delta CP2000** (visual editor works), or YAML:

```yaml
type: custom:delta-cp2000-card
name: Borehole Pump
max_frequency: 50
entities:
  status: sensor.vfd_status_word
  fault: sensor.vfd_fault_code
  frequency_command: sensor.vfd_frequency_command
  output_frequency: sensor.vfd_output_frequency
  output_current: sensor.vfd_output_current
  output_voltage: sensor.vfd_output_voltage
  dc_bus_voltage: sensor.vfd_dc_bus_voltage
  output_power: sensor.vfd_output_power
  motor_speed: sensor.vfd_motor_speed
  igbt_temperature: sensor.vfd_igbt_temperature
control:
  hub: vfd
  slave: 1
```

### Options

| Option | Default | Description |
|---|---|---|
| `mode` | `modbus` | `modbus` (RS-485 direct) or `entities` (existing HA entities) |
| `name` | `VFD` | Card title |
| `logo` | Hamlet Elektries logo (built in) | Another image URL, e.g. `/local/client-logo.png`, or `none` to hide |
| `brand` | – | Text shown instead when `logo: none` |
| `min_frequency` / `max_frequency` | 0 / 50 | Speed bar range and setpoint limits (Hz) |
| `step` | 0.5 | Hz per − / + tap |
| `entities.*` | – | Sensors (only `output_frequency` is required; `status` strongly recommended) |
| `control.hub` / `control.slave` | – / 1 | Modbus hub name and drive address — enables control buttons |
| `control.run_entity` / `stop_entity` / `reset_entity` | – | Use your own button/script instead of writing Modbus directly |
| `control.setpoint_entity` | – | Use a `number` / `input_number` for the setpoint instead |
| `show_controls` | `true` | Show buttons |
| `allow_reverse` | `false` | Show FWD/REV button |
| `confirm_actions` | `true` | Tap twice for RUN / RESET / direction |
| `default_page` | `main` | LCD page shown first: main, power, motor, info, all |
| `layout` | `standard` | Main screen in speed mode: `standard` (F / H / A lines) or `solar` (see *Solar pump screen*) |
| `keys` | see below | What F1–F4, MENU, HAND and AUTO do |
| `text_zoom_fix` | auto | Phones with a large font size: the card shrinks its text back automatically. Set a number (e.g. `0.7`) to force a text size, or `off` to disable |

Accent colour follows the theme variable `--hamlet-accent` (default blue).

## Solar pump screen (`layout: solar`)

For solar pumps running straight from the DC bus, with no pressure transducer. Pick **Main screen layout → Solar pump** in the card editor, or add `layout: solar`. The main page then shows:

| Left | Right |
|---|---|
| **Output Hz** (big) | **SOLAR DC** volts (big, from `dc_bus_voltage`) |
| **Amps** | Box 1 — **POWER** kW (default) |
| Frequency command (Hz) | Box 2 — **ENERGY** kWh (default) |

The two boxes can show anything else, set under *Pump screen: boxes on the right* (same as the pressure screen). The other LCD pages (◀ / ▶) stay as they are.

**LOCAL / APP control without a PLC** (e.g. the Hamlet pump controller, firmware 1.0.2+): point `entities.app_mode` at a 0/1 number (0 = LOCAL, 1 = APP) and name the two modes:

```yaml
entities:
  app_mode: number.borehole_pump_xxxx_control_mode
plc:
  app_mode_names: [LOCAL, APP]
```

The middle key then shows **LOCAL CONTROL** / **APP CONTROL** and switches between them (tap twice). In LOCAL, RUN / speed / reset from the card are blocked.

**Settings menu through the Hamlet pump controller** (firmware 1.0.4+, Photon program): the MENU key shows the program's settings (setpoints, volts, motor, delays …) like the drive's HMI, read and written over MQTT — no Modbus hub needed:

```yaml
program: photon
menu_mqtt: hamlet_pump/pump_xxxxxx              # the controller's base topic
menu_entity: sensor.borehole_pump_xxxx_plc_settings
```

## Pressure (PID) mode — irrigation / constant pressure

Set **"What do ▲ / ▼ / ENTER set?"** to **Pressure (PID)** in the card editor. Then:

- The LCD main page shows **SP** (set pressure), **Pr** (actual pressure, big) and **H** (drive Hz), with a bar for actual pressure vs set pressure
- ▲ / ▼ change the set pressure in steps (`p_step`), **ENTER** sends it
- Preset keys (F1–F4) send a set **pressure** instead of Hz, e.g. `f3: { label: 3BAR, function: preset, value: 3 }`

| Option | Default | |
|---|---|---|
| `setpoint_type` | `speed` | `speed` or `pressure` |
| `p_unit` | `bar` | bar / kPa / psi / m / % |
| `p_min` / `p_max` / `p_step` | 0 / 10 / 0.1 | Limits and step for the set pressure |
| `p_sensor_max` | 10 | **Modbus mode:** transducer full scale (e.g. 0–10 bar → 10) |
| `p_fmax` | = Max Hz | **Modbus mode:** drive parameter 01-00 (max output Hz) |
| `control.pressure_setpoint_entity` | – | **Entities mode:** number / input_number that holds the set pressure |
| `entities.pid_feedback` | – | Actual pressure. A `%` sensor (Modbus 220AH) is converted with `p_sensor_max` |

**Boxes on the pump screen:** the two boxes on the right (under PRESENT VALUE) can show anything — flow, tank level, a valve, a second pressure… Set them in the editor under *Pump screen: boxes on the right*:

```yaml
boxes:
  box1: { entity: sensor.irrigation_flow, label: FLOW, decimals: 1 }
  box2: { entity: switch.zone_1_valve, label: ZONE 1, tap: toggle }
```

Numbers are shown with their unit, on/off entities show ON/OFF (box goes dark when on), text sensors show their text. `tap`: `more_info` (default), `toggle` or `none`. If no boxes are set, Box 1 shows kW.

**Modbus mode — drive settings for PID from the card:** the CP2000 takes its PID target from the frequency command, where 01-00 (max Hz) = 100 % = transducer full scale. So the card writes `set pressure ÷ p_sensor_max × 01-00` to 2001H.
Set **08-00** to your PID feedback input (e.g. ACI/AVI), **08-65 = 0** (PID target from the frequency command), **00-20 = 1** (RS-485). Check these against your drive manual on first install, and compare the card's pressure with the keypad.

## Hamlet "Single Pump V9" PLC program

For CP2000 drives running the Hamlet *Single Pump V9.0.1* PLC program (built-in PLC + keypad screens), the pump values live in **PLC registers**, not the drive's own registers. Use:

- `examples/cp2000_pump_plc_package.yaml` → `/config/packages/` (Waveshare Modbus TCP-to-RTU; drive = slave 1, PLC = slave 2 / parameter 09-35)
- `examples/card_pump_plc.yaml` → the card config

| Card | PLC register |
|---|---|
| PRESENT VALUE | D62 (0.00 bar) |
| SETPOINT | shown from D296, written to D304 (0.00 bar) |
| SLEEP / BOOSTING / NO LOAD / FAULT (pump screen + status pill + ERR light) | M303 / M50 / M321 / M352 |
| APP CONTROL key (cycles PANEL → APP AUTO → APP MAN, tap twice) | D394 |
| RUN / STOP / RESET (in App mode) | D395 = 1 / 0 / 2 (`plc: run_register: 4491`) |
| INFO page: kW, kWh, runtime hours/min | D362, D366, D398/D397 |

While the program is in **PANEL** mode (D394 = 0) the card blocks RUN / setpoint / reset; STOP always works.
Register meanings were read from the keypad screen file — verify on the first install against the drive's keypad.

### Two pumps in one pump house

Both drives on one RS-485 line / one Waveshare, every address different:

| | Drive (09-00) | PLC (09-35) | Entities |
|---|---|---|---|
| Pump 1 | 1 | 2 | `sensor.pump_*`, `sensor.vfd_*` |
| Pump 2 | 3 | 4 | `sensor.pump2_*`, `sensor.vfd2_*` |

Use `examples/cp2000_two_pumps_package.yaml` (instead of the single-pump file) and `examples/card_pump2_plc.yaml` for the second card. The second card's `plc:` has `entity_prefix: pump2` and `drive_prefix: vfd2` so its MENU reads Pump 2's settings.

### Pump house master / slave (assist) controller

`examples/pump_house_controller.yaml` (→ `/config/packages/`) + card `custom:hamlet-pump-house-card` (`examples/card_pump_house.yaml`). Needs Home Assistant 2024.10 or newer.

| Mode | What happens |
|---|---|
| **Each on its own** | Both pumps run independently — the controller does nothing |
| **Pump 1 master** | Pump 1 leads. When it runs above *start Hz* for *start delay*, Pump 2 is put in APP AUTO and started; when Pump 1 drops below *stop Hz* for *stop delay*, Pump 2 is stopped. Pump 2 always gets Pump 1's setpoint. |
| **Pump 2 master** | The same, roles swapped |

Runs in Home Assistant (an automation), so it works with the dashboard closed. No wiring between the drives is needed — everything goes over RS-485.

**How the slave helps** (buttons on the Pump House card):
- *Own pressure*: slave in APP AUTO on the master's setpoint (its own PID; it can go to sleep when the pressure is near the setpoint).
- *Full speed* ("base + trim"): the slave gets **master setpoint + boost** (default 1.0 bar), so its own PID runs it flat out while the master trims to hold the setpoint. The program puts the slave to sleep by itself above 110 % of that setpoint (Sleep %), which also guards against over-pressure. When the slave stops it gets the master's setpoint back. Swap the pumps with *Pump 1 master* / *Pump 2 master*; the card labels them **TRIM** and **FULL**.

**Min speed, both pumps**: written to both pumps' program minimum speed (D272) when changed; 0 = leave the pumps' own setting. Keep *drops below* above it, otherwise the slave never stops (the card warns).

While the slave's start or stop delay is running, the Pump House card shows a countdown (e.g. *⏱ Pump 1 starts in 1:22*) with a progress bar. It reads `binary_sensor.pump_house_assist_start` / `binary_sensor.pump_house_assist_stop` from the controller file (v1.15.0 or newer of `pump_house_controller.yaml`).

## Pump alerts (push notifications)

[`examples/pump_alerts.yaml`](examples/pump_alerts.yaml) sends a message to your phones (Home Assistant app) when

- a pump **trips** — with the fault in words, e.g. *"⚠️ Pump 1 TRIPPED — oL Drive overload. Pressure 0.4 bar, 14:32"*,
- the pressure stays **below a set value for a set time** (by default only while a pump runs, so a night stop does not alarm),
- the pumps **stop answering** on RS-485 for 5 minutes,

and an *"all OK again"* message when each clears. One file for one or two pumps.

Install: put the file in `/config/packages/` and restart — by default the messages go to **every phone / tablet with the Home Assistant app** on that site
(to send to some only, fill the `targets:` list in `script.pump_alert_send`). Then set
*Pump alert – low pressure below* (bar, 0 = off) and *… for* (minutes). *Pump alerts – mute* silences everything, e.g. during maintenance.
On Android the alarms use the notification channel **Pump alarms** — give it a loud sound in the phone's app settings.

## History card

`custom:hamlet-history-card` — several pump values over 6 h / 1 d / 3 d / 7 d in one chart, **each line on its own scale** (the left axis belongs to the first visible line). Hover or touch to read every value at that moment; tap a legend item to hide / show its line. The legend shows the value now and the highest / lowest over the period.

```yaml
type: custom:hamlet-history-card
title: Pump 1 history
pump: 1            # 1 = vfd_ / pump_ sensors, 2 = vfd2_ / pump2_
hours: 24          # 6, 24, 72 or 168
# entities:        # optional — your own list
#   - entity: sensor.pump_pressure
#     name: Pressure
#     color: "#3b8beb"
#     group: bar     # lines with the same group share one scale
#   - entity: sensor.pump_setpoint
#     name: Setpoint
#     group: bar
#     dashed: true
```

Uses Home Assistant's recorder history (kept 10 days by default).

## Pump timer (TIMER key)

Lets the client set **start / stop times per weekday** on the card: up to 3 run periods per day, and a period may run past midnight (e.g. 22:00 – 02:00).

1. Install ONE timer package next to the Modbus package (not both):
   - one pump: [`examples/pump_timer.yaml`](examples/pump_timer.yaml)
   - two pumps: [`examples/pump_timers_two_pumps.yaml`](examples/pump_timers_two_pumps.yaml)

   ```bash
   curl -fsSL https://raw.githubusercontent.com/wesselswynand2-prog/delta-cp2000-card/main/examples/pump_timer.yaml > /config/packages/pump_timer.yaml && ha core check && ha core restart
   ```
   Different PLC address than 2 (or 4)? Change the `slave:` numbers in the file.
2. The **AUTO** key on the card becomes **TIMER** (any key can be set to the `timer` function). It opens the timer panel: pick a day, type START – STOP, *Copy to Mon–Fri* / *Copy to all days*, **SAVE**. Switching the timer ON / OFF and saving ask for the card PIN.
3. The INFO page shows the next start (`Tm`).

How it runs: at a start time the pump is started (D395 = 1); a pump in PANEL mode is first switched to APP AUTO (D394 = 1). At a stop time it is stopped (D395 = 0). Switching the timer ON applies the schedule straight away. A manual RUN / STOP from the card still works; the timer acts again at the next start or stop time. With the Pump House controller in a master mode, the slave pump ignores its own timer and follows the master.

Entities (per pump; `pump2_…` for pump 2): `input_text.pump_timer` (the schedule), `input_boolean.pump_timer` (ON / OFF), `binary_sensor.pump_timer_on`. Other names: set them under *Pump timer* in the card editor (`timer: { schedule:, enable: }`).

## Settings menu (MENU key)

**MENU** opens a settings menu on the LCD, like the drive's own keypad:

- **Pump program** (Single Pump V9): multi-setpoints SP1–15, transducer, sleep & wake, PID, motor setup, over-current stall, boost, dry run / auto restart, no flow, burst pipe, prime & fill, auto acc/dec, manual speed, slave mode, backflush, DX control, VFD functions
- **Drive parameters**: speed & ramps (01-00, 01-10..01-13), motor (05-01..05-04, 06-14), PID (08-00..08-05, 08-65), control & comms (00-20, 00-21, 09-00, 09-01, 09-04, 09-35 — comms are read-only so you can't cut yourself off)

Keys in the menu: **▲▼** choose / change · **ENTER** open / save · **ESC** back · **◀▶** next group, or change the step (×10 / ÷10) while editing. You can also tap a line, or type the value on a phone keyboard.

Saving asks for the **`pin`** from the card config (then stays unlocked for 10 min). Anyone who can edit the dashboard can see the PIN, so it protects against clients, not against admins.

The values come from the "MENU SETTINGS" sensors in `examples/cp2000_pump_plc_package.yaml` (read every 2 min, refreshed right after a change). Decimals, ranges and register numbers were taken from the keypad screen file — check each one against the keypad before relying on it.

## Assignable keys (F1–F4, MENU, HAND, AUTO)

Set them in the card editor under **Keys**, or in YAML. The label is what shows on the LCD above the key (keep it to 5 letters).

| `function` | What it does | Needs |
|---|---|---|
| `page_main` / `page_power` / `page_motor` / `page_info` / `page_all` | Show that LCD page | – |
| `preset` | Send a fixed speed | `value` (Hz) |
| `run` / `stop` / `reset` / `fwd` / `rev` | Drive command | Modbus hub |
| `toggle` / `turn_on` / `turn_off` | Switch an entity (pump mode, valve, light…) | `entity` |
| `press` | Press a button or run a script (tap twice) | `entity` |
| `more_info` | Open the entity's details | `entity` |
| `action` | Any Home Assistant action | `tap_action` |
| `none` | Nothing | – |

The label goes dark (selected) when that page is showing, when the preset speed is active, or when the entity is on.

```yaml
keys:
  f1: { label: MAIN, function: page_main }
  f2: { label: 35Hz, function: preset, value: 35 }
  f3: { label: 48Hz, function: preset, value: 48 }
  f4: { label: PRES, function: toggle, entity: input_boolean.pressure_mode }
  menu: { function: page_all }
  hand:
    function: action
    tap_action:
      action: perform-action
      perform_action: script.turn_on
      target: { entity_id: script.pump_hand_mode }
  auto: { function: press, entity: script.pump_auto_mode }
```

Defaults: F1 Main, F2 Power, F3 Motor, F4 Info, MENU = settings menu, HAND = nothing, AUTO = pump timer (TIMER).

## Registers used

| Address | Dec | R/W | Meaning |
|---|---|---|---|
| 2000H | 8192 | W | Command: 1 = STOP, 2 = RUN, 0x10 = FWD, 0x20 = REV |
| 2001H | 8193 | W | Frequency command (Hz × 100) |
| 2002H | 8194 | W | 2 = fault reset |
| 2100H | 8448 | R | Fault code (low byte), warning (high byte) |
| 2101H | 8449 | R | Status word (bits 0-1 run state, 3-4 direction, 8-10 command source) |
| 2102H–2106H | 8450–8454 | R | F cmd, output Hz, current, DC bus, output V |
| 2206H–220EH | 8710–8718 | R | kW, rpm, PID feedback, IGBT temp |

> Check the output current and power scaling against the keypad on first install — on larger frames Delta changes the decimal places.

## Safety

Starting a pump/motor remotely can be dangerous. Make sure site isolation, dry-run protection and local stop are in place before enabling remote control.

MIT licence © Hamlet Elektries


## Fault log (F3)

**F3 (FLTS)** opens a FAULT LOG panel under the keypad:

- **Trips recorded by Home Assistant**: date and time of each trip, the
  fault, how long until it was reset, and the Hz / A / DC bus V just before
  the trip. Choose 24 h, 7 days or 30 days. This comes from Home Assistant's
  history of the fault code sensor, which keeps 10 days by default; raise
  `recorder: purge_keep_days` to keep more.
- **Drive memory**: the drive's own last 6 faults (parameters 06-17 … 06-22),
  newest first. The drive keeps these through power cuts but stores no time
  with them. Add the six sensors from
  [`examples/cp2000_fault_records.yaml`](examples/cp2000_fault_records.yaml)
  under your existing Modbus hub.

On existing cards F3 keeps its old function: set **F3 → "Fault log"** in the card editor.

## Solar VFD card (CP2000 + Photon solar program)

`custom:hamlet-solar-card` is for a Delta CP2000 running the **"CP2000 Photon V2.08.01" solar
pump program** (with its Delta TP text-panel HMI). It uses the same keypad, PIN, alerts (F1),
fault log (F3), timer and history as the CP2000 card, with solar defaults and the Photon menu:

- **LCD:** setpoint, present pressure, Hz, amps, **SOLAR DC volts** and **power**.
- **Status:** RUNNING / SLEEP / **NO FLOW** / **LOW VOLT** / **UNDERLOAD** / **SENSOR FAULT** / trip.
- **MENU** (with the PIN): Setpoints SP-0 … SP-5, Solar / AC, Basic motor & pump,
  Advanced volts / PID / pressures / transducer / min flow / time delays / amp delays,
  ACC / DEC, Cooling fan, Prime pump, Master / slave, Control (LOCAL / APP).
- **APP CONTROL** key switches D37 between LOCAL and APP.
- **Setpoint** (▲▼ ENTER on the main screen) writes **SP-0 (D210)**.

### Install
1. Modbus package: [`examples/solar_photon_package.yaml`](examples/solar_photon_package.yaml)
   → `/config/packages/solar_photon.yaml`. Set `host` / `port` to the gateway.
   Drive = slave 1 (09-00), PLC = slave 2 (09-35).
   *Already have a Modbus hub on the same gateway?* Copy its `sensors:` and `binary_sensors:`
   into that hub instead (Home Assistant won't load two hubs on one host/port).
2. Alerts (optional): [`examples/solar_alerts.yaml`](examples/solar_alerts.yaml) → `/config/packages/`
   (instead of `pump_alerts.yaml`, not both).
3. Restart Home Assistant, then add the card:

```yaml
type: custom:hamlet-solar-card
name: Solar Pump
```

Everything else has defaults (`sensor.solar_*`). For a second solar drive use `prefix: solar2`
and a copy of the package with `solar_` → `solar2_` and other slave numbers.

History chart for the solar pump:

```yaml
type: custom:hamlet-history-card
title: Solar pump history
entities:
  - { entity: sensor.solar_pressure, name: Pressure, group: bar }
  - { entity: sensor.solar_setpoint, name: Setpoint, group: bar, dashed: true, color: "#9fd0ff" }
  - { entity: sensor.solar_dc_bus_voltage, name: PV volts }
  - { entity: sensor.solar_output_frequency, name: Hz }
  - { entity: sensor.solar_power, name: Power }
```

### Good to know
- The register map comes from the Photon **HMI project**. The PLC program file is packed, so a
  few live values are best guesses: sensors named `Solar D134 / D86 / D91 / D240 / D158 count /
  D159 count` and bits `Solar M22 / M40–M42`. Compare them with the drive's HMI on site.
- The Photon HMI has **no start/stop button**, so the program's run register is unknown. Until
  it's known, RUN / STOP on the card use the drive's standard RS-485 command (2000H), which only
  works when 00-21 is set to RS-485.
- The menu table and the package are generated from one table in
  [`tools/gen_photon.py`](tools/gen_photon.py). Change it there and run the script.


## WhatsApp alerts

Both alert packages (`pump_alerts.yaml`, `solar_alerts.yaml`) can also send every alert by
WhatsApp, using your own `rest_command.whatsapp_send` (data: `message`, optional `number`).

1. Make sure `rest_command.whatsapp_send` works (Developer tools → Actions).
2. Install or update the alert package and restart Home Assistant.
3. Switch **WhatsApp ON** in the card's **ALRT (F1)** panel, or turn on
   `input_boolean.pump_alert_whatsapp`. Then press **SEND TEST MESSAGE**.

Messages look like: `*⚠️ Pump 1 TRIPPED* (Vredelust) – ocA Over-current during acceleration. Pressure 0.4 bar, 14:32.`
The site name comes from Home Assistant's location name (Settings → System → General).
**Numbers:** type them in the ALRT panel under **WhatsApp numbers** (with the PIN), separated
by commas, e.g. `082 600 9580, 083 123 4567`. A leading 0 is changed to 27, and spaces, dashes
and + are ignored. They're kept in `input_text.pump_alert_whatsapp_numbers` (also under
Settings → Helpers), so updating the alerts file doesn't lose them. Empty = the
rest_command's own default number.

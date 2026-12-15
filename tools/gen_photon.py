#!/usr/bin/env python3
"""Generate the CP2000 Photon (solar) settings menu for the card and the Home Assistant
Modbus package from ONE table, so the two always match.

Register map decoded from the Photon V2.08.01 HMI project (Delta TP text panel).
PLC (drive's built-in PLC, station 2):  D<n> = 4096 + n,  M<n> = 2048 + n.

Run:  python3 tools/gen_photon.py
  -> writes dist/photon_menu.json (pasted into the card as MENU_PHOTON)
  -> writes examples/solar_photon_package.yaml
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- settings menu: (register, label, decimals, min, max, unit, options) -------------
# decimals / limits come from the HMI's own number formats.
MENU = [
    ("SETPOINTS", [
        ("D210", "SP-0", 1, 0, 60, "bar"), ("D211", "SP-1", 1, 0, 60, "bar"),
        ("D212", "SP-2", 1, 0, 60, "bar"), ("D213", "SP-3", 1, 0, 60, "bar"),
        ("D214", "SP-4", 1, 0, 60, "bar"), ("D215", "SP-5", 1, 0, 60, "bar"),
    ]),
    ("SOLAR / AC", [
        ("D14", "Solar volts", 0, 0, 999, "V"),
        ("D168", "AC manual speed", 2, 0, 60, "Hz"),
    ]),
    ("BASIC: MOTOR", [
        ("D0", "Max speed", 2, 0, 60, "Hz"), ("D1", "Min speed", 2, 0, 60, "Hz"),
        ("D74", "Rated amps", 2, 0, 655.35, "A"),
        ("D9", "No load amps", 2, 0, 655.35, "A"), ("D10", "No load delay", 0, 0, 360, "s"),
    ]),
    ("BASIC: PUMP", [
        ("D12", "No-flow delay (DI)", 0, 0, 65535, "s"),
    ]),
    ("ADV: VOLTS", [
        ("D70", "Start volts", 0, 0, 900, "V"), ("D6", "Critical low volts", 0, 0, 900, "V"),
        ("D189", "CV upper", 0, 0, 900, "V"), ("D190", "CV lower", 0, 0, 900, "V"),
    ]),
    ("ADV: PID", [
        ("D15", "P (default 1.00)", 2, 0, 100, ""), ("D16", "I (default 1.00)", 2, 0, 100, ""),
        ("D17", "D (default 0.00)", 2, 0, 1, ""),
    ]),
    ("ADV: PRESSURES", [
        ("D110", "Sleep level", 2, 0, 200, ""), ("D111", "Wake level", 2, 0, 200, ""),
    ]),
    ("ADV: TRANSDUCER", [
        ("D123", "Transducer max", 1, 0, 60, "bar"),
        ("D75", "Feedback detect time", 1, 0, 3600, "s"),
    ]),
    ("ADV: MIN FLOW", [
        ("D157", "Minimum flow speed", 2, 0, 60, "Hz"),
        ("D158", "Min flow timeout", 0, 0, 32000, "s"),
    ]),
    ("ADV: TIME DELAYS", [
        ("D8", "Restart time", 0, 0, 32000, "s"), ("D172", "AC on delay", 0, 0, 32000, "s"),
        ("D169", "AC LV reset time", 1, 0, 999.9, "s"), ("D170", "BH reset time", 1, 0, 999.9, "s"),
    ]),
    ("ADV: AMP DELAYS", [
        ("D175", "Sleep amps", 1, 0, 3200, "A"), ("D176", "Sleep delay", 1, 0, 999.9, "s"),
        ("D198", "FOCSP amps", 2, 0, 320, "A"), ("D200", "Float delay", 1, 0, 999.9, "s"),
    ]),
    ("ACC / DEC", [
        ("D2", "DC acc 1", 2, 0, 655.35, "s"), ("D3", "DC acc 2", 2, 0, 655.35, "s"),
        ("D4", "Changeover", 2, 0, 655.35, ""), ("D5", "DC dec", 2, 0, 655.35, "s"),
        ("D80", "AC acc", 2, 0, 655.35, "s"), ("D82", "AC / trip dec", 2, 0, 655.35, "s"),
    ]),
    ("COOLING FAN", [
        ("D250", "Fan run delay", 0, 0, 10000, "s"), ("D255", "IGBT setpoint", 1, 0, 110, "°C"),
    ]),
    ("PRIME PUMP", [
        ("D270", "Priming time", 0, 0, 10000, "s"),
        ("D280", "Prime stay on", 0, 0, 1, "", ["NO", "YES"]),
    ]),
    ("MASTER / SLAVE", [
        ("D274", "Start hertz", 2, 0, 60, "Hz"), ("D275", "Start time", 1, 0, 6553.5, "s"),
        ("D276", "Stop hertz", 2, 0, 60, "Hz"), ("D277", "Stop time", 1, 0, 6553.5, "s"),
    ]),
    ("CONTROL / INFO", [
        ("D37", "Control", 0, 0, 1, "", ["LOCAL", "APP"]),
        ("D83", "Pressure format", 0, 0, 1, ""),
    ]),
]

# ---- live values from the PLC (name, unique id suffix, D, decimals, unit, device_class, scan) ----
LIVE = [
    ("Solar Pressure", "pressure", 133, 1, "bar", "pressure", 5),
    ("Solar Setpoint", "setpoint", 222, 1, "bar", "pressure", 5),
    ("Solar Power", "power", 85, 1, "kW", "power", 10),
    ("Solar PV Volts", "pv_volts", 167, 1, "V", "voltage", 10),
    ("Solar Restart Countdown", "restart_countdown", 100, 1, "s", None, 5),
    ("Solar App Control Mode", "app_control_mode", 37, 0, None, None, 10),
    ("Solar Program Version", "version", 76, 2, None, None, 3600),
    ("Solar D134", "d134", 134, 1, None, None, 10),
    ("Solar D86", "d86", 86, 1, None, None, 60),
    ("Solar D91", "d91", 91, 1, None, None, 60),
    ("Solar D240", "d240", 240, 1, None, None, 10),
    ("Solar D158 count", "d158_count", 158, 0, None, None, 10),
    ("Solar D159 count", "d159_count", 159, 0, None, None, 10),
]

# ---- status bits (HMI messages) ------------------------------------------------------
BITS = [
    ("Solar Under Load", "under_load", 0, "problem"),
    ("Solar Low Volt", "low_volt", 10, "problem"),
    ("Solar No Flow", "no_flow", 11, "problem"),
    ("Solar Sensor Fault", "sensor_fault", 13, "problem"),
    ("Solar Sleep", "sleep", 60, None),
    ("Solar Prime", "prime", 62, None),
    ("Solar Drive Fault Flag", "program_fault", 1005, "problem"),
    ("Solar M22", "m22", 22, None),
    ("Solar M40", "m40", 40, None),
    ("Solar M41", "m41", 41, None),
    ("Solar M42", "m42", 42, None),
]

# ---- drive (slave 1) — same registers as the pump package ----------------------------
DRIVE = [
    ("Solar Fault Code", "fault_code", 8448, "2100H", None, None, None, None, 5),
    ("Solar Status Word", "status_word", 8449, "2101H", None, None, None, None, 5),
    ("Solar Output Frequency", "output_frequency", 8451, "2103H", 0.01, 2, "Hz", "frequency", 5),
    ("Solar Output Current", "output_current", 8452, "2104H — compare with keypad; big drives use 0.1", 0.01, 1, "A", "current", 5),
    ("Solar Output Voltage", "output_voltage", 8454, "2106H", 0.1, 1, "V", "voltage", 10),
    ("Solar DC Bus Voltage", "dc_bus_voltage", 8453, "2105H (= solar DC volts)", 0.1, 0, "V", "voltage", 5),
    ("Solar IGBT Temperature", "igbt_temperature", 8718, "220EH", 0.1, 1, "°C", "temperature", 30),
]


def menu_json():
    out = []
    for title, items in MENU:
        g = {"t": title, "i": []}
        for it in items:
            r, l, d, lo, hi, u = it[:6]
            e = {"r": r, "l": l, "d": d, "min": lo, "max": hi}
            if u:
                e["u"] = u
            if len(it) > 6:
                e["opts"] = it[6]
            g["i"].append(e)
        out.append(g)
    return out


def package():
    L = []
    a = L.append
    a("""# ---------------------------------------------------------------------------
# Delta CP2000 + "CP2000 Photon V2.08.01" SOLAR PLC program — Home Assistant Modbus package
# Hamlet Elektries  (generated by tools/gen_photon.py — edit the table there, not here)
#
# Put this file in /config/packages/solar_photon.yaml and restart Home Assistant.
#
# Connection: Waveshare / Hamlet 485 Gateway, Modbus TCP -> RTU.  Change host / port below.
#   slave 1 = the drive itself            (parameter 09-00)
#   slave 2 = the drive's built-in PLC    (parameter 09-35, the Photon HMI uses station 2)
#
# If this HA already has a Modbus hub on the same host/port (e.g. a pump package),
# DON'T add a second hub: copy everything under `sensors:` / `binary_sensors:` into the
# existing hub instead (HA refuses a duplicate hub).
#
# Register map decoded from the Photon HMI project. Lines marked (?) are best guesses —
# check them against the drive's own HMI after installing.
# PLC register map (Delta): D<n> = 4096 + n,  M<n> = 2048 + n
# ---------------------------------------------------------------------------

modbus:
  - name: vfd                       # the card's "Modbus hub name"
    type: tcp
    host: 192.168.10.254
    port: 502
    timeout: 2
    delay: 1

    sensors:
      # ================= DRIVE (slave 1) =================""")
    for name, uid, addr, note, scale, prec, unit, dc, scan in DRIVE:
        a(f"""      - name: {name}
        unique_id: solar_{uid}
        slave: 1
        address: {addr}               # {note}
        input_type: holding
        data_type: uint16""")
        if scale:
            a(f"        scale: {scale}\n        precision: {prec}")
        if unit:
            a(f'        unit_of_measurement: "{unit}"')
        if dc:
            a(f"        device_class: {dc}\n        state_class: measurement")
        a(f"        scan_interval: {scan}\n")
    a("      # ---- drive fault memory 06-17 … 06-22 (card F3 fault log) ----")
    for n in range(1, 7):
        a(f"""      - name: Solar fault record {n}
        unique_id: solar_fault_record_{n}
        slave: 1
        address: {1552 + n}               # 06-{16 + n}
        input_type: holding
        data_type: uint16
        scan_interval: 300
""")
    a("      # ================= PHOTON PROGRAM (PLC, slave 2) =================")
    for name, uid, d, dec, unit, dc, scan in LIVE:
        a(f"""      - name: {name}
        unique_id: solar_{uid}
        slave: 2
        address: {4096 + d}               # D{d}
        input_type: holding
        data_type: int16""")
        if dec:
            a(f"        scale: {10 ** -dec:g}\n        precision: {dec}")
        if unit:
            a(f'        unit_of_measurement: "{unit}"')
        if dc:
            a(f"        device_class: {dc}")
            if dc != "pressure" or uid == "pressure":
                a("        state_class: measurement")
        a(f"        scan_interval: {scan}\n")
    a("      # ================= MENU SETTINGS (raw — the card applies the decimals) =================")
    seen = set()
    for title, items in MENU:
        for it in items:
            r, l = it[0], it[1]
            if r in seen:
                continue
            seen.add(r)
            n = int(r[1:])
            a(f"""      - name: Solar D{n}
        unique_id: solar_d{n}
        slave: 2
        address: {4096 + n}               # D{n} {title}: {l}
        input_type: holding
        data_type: uint16
        scan_interval: 600
""")
    a("    binary_sensors:")
    for name, uid, m, dc in BITS:
        a(f"""      - name: {name}
        unique_id: solar_{uid}
        slave: 2
        address: {2048 + m}               # M{m}
        input_type: coil""" + (f"\n        device_class: {dc}" if dc else "") + "\n        scan_interval: 5\n")
    return "\n".join(L).rstrip() + "\n"


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
    with open(os.path.join(ROOT, "tools", "photon_menu.json"), "w") as f:
        json.dump(menu_json(), f, ensure_ascii=False, separators=(", ", ": "))
    with open(os.path.join(ROOT, "examples", "solar_photon_package.yaml"), "w") as f:
        f.write(package())
    print("ok")

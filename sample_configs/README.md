# NetAssure Sample Configurations

This directory contains raw, real-world network configurations used for testing, parsing validation, and live demonstrations.

## Subdirectories

- **`cisco/`**: Sample configurations for Cisco IOS and IOS-XE devices.
- **`fortinet/`**: Sample configurations for Fortinet FortiOS firewalls.
- **`juniper/`**: Sample configurations for Juniper Junos OS devices.
- **`unknown/`**: Unrecognized or generic network firmware used to test the parser fallback and generic detection logic.
- **`demo/`**: Specifically curated configuration files utilized by the automated `seed_demo.py` script. These files contain known security flaws (e.g., weak passwords, telnet enabled) and trigger exact compliance scenarios required for the SIH presentation.

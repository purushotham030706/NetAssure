import os
import sqlite3
import shutil

DB_PATH = "backend/netassure.db"
DEMO_DIR = "sample_configs/demo"

CISCO_CONFIG = """! NetAssure Cisco IOS-XE Demo Configuration
! Represents a standard border router with mixed compliance posture.
hostname border-rtr-01

! UNKNOWN SYNTAX DEMO
! This statement activates AAA but is intentionally unmapped in the built-in pack.
! Phase 6 Unknown Syntax Gate will detect it using heuristics.
aaa new-model
aaa authentication login default local

! PASS DEMO
service password-encryption
ip ssh version 2
no ip domain lookup

! FAIL DEMO
! cleartext HTTP server is enabled
ip http server
ip http secure-server

! FAIL DEMO
! Static SNMP community string configured
snmp-server community public RO

! FAIL DEMO
! Telnet is allowed on VTY lines
line vty 0 15
 transport input telnet ssh
 login local
"""

FORTIOS_CONFIG = """# NetAssure FortiOS Demo Configuration
config system global
    set hostname "fw-edge-01"
    set admin-sport 443
    set admin-ssh-port 22
end

config system interface
    edit "port1"
        set ip 10.0.1.1 255.255.255.0
        # FAIL: telnet and http enabled
        set allowaccess ping https ssh http telnet
    next
    edit "port2"
        set ip 10.0.2.1 255.255.255.0
        # PASS: only secure protocols
        set allowaccess ping https ssh
    next
end
"""

JUNOS_CONFIG = """# NetAssure Junos Demo Configuration
system {
    host-name core-sw-01;
    services {
        ssh {
            protocol-version v2;
        }
        # FAIL: Telnet enabled
        telnet;
        netconf {
            ssh;
        }
    }
    syslog {
        user * {
            any emergency;
        }
        # PASS: Remote syslog enabled
        host 10.10.10.100 {
            any any;
        }
    }
    ntp {
        # PASS: NTP enabled
        server 10.10.10.50;
    }
}
"""

import sys
import argparse

def reset_and_seed(reset_learned: bool = False):
    """Clear database, recreate schema, and generate demo files."""
    print("Cleaning database (synthetic state only)...")
    if os.path.exists(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        tables = ["audit_runs", "configurations", "devices", "mapping_proposals"]
        for t in tables:
            try:
                cursor.execute(f"DELETE FROM {t}")
            except sqlite3.OperationalError:
                pass
        conn.commit()
        conn.close()

    learned_dir = "backend/app/packs/learned"
    if reset_learned:
        print("WARNING: Destructive full demo reset activated. Cleaning learned packs...")
        if os.path.exists(learned_dir):
            shutil.rmtree(learned_dir)
        os.makedirs(learned_dir, exist_ok=True)
    else:
        print("SAFE DEMO RESET: Preserving user-approved learned mapping packs.")
        print("Run with --reset-learned-demo-data if you genuinely wish to destroy learned packs.")

    print("Creating demo configuration files...")
    os.makedirs(DEMO_DIR, exist_ok=True)
    
    with open(os.path.join(DEMO_DIR, "cisco_demo.cfg"), "w", encoding="utf-8") as f:
        f.write(CISCO_CONFIG)
    
    with open(os.path.join(DEMO_DIR, "fortigate_demo.conf"), "w", encoding="utf-8") as f:
        f.write(FORTIOS_CONFIG)
        
    with open(os.path.join(DEMO_DIR, "juniper_demo.conf"), "w", encoding="utf-8") as f:
        f.write(JUNOS_CONFIG)

    print("Demo environment reset successfully.")
    print("You may now upload these synthetic configs through the UI.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="NetAssure Demo Seeder")
    parser.add_argument(
        "--reset-learned-demo-data",
        action="store_true",
        help="DESTRUCTIVE: Silently delete all user-approved learned mapping packs"
    )
    args = parser.parse_args()
    
    reset_and_seed(reset_learned=args.reset_learned_demo_data)

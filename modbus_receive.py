#!/usr/bin/env python3
"""
Simple Modbus receiver.

Reads a single holding register from the PLC and prints when a new value is received.
"""

import socket
import time

from pymodbus.client import ModbusTcpClient


# -----------------------------------------------------------------------------
# Hardcoded settings
# -----------------------------------------------------------------------------
# LOCAL_HOST = "192.168.1.21"  # Optional static local IP override
PLC_HOST = "127.0.0.1" #"192.168.1.10"
PLC_PORT = 5020 #502
PLC_UNIT_ID = 1

RECEIVE_REGISTER = 100
POLL_S = 0.1




def get_local_ip_for_target(target_ip: str, target_port: int) -> str:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect((target_ip, target_port))
        return sock.getsockname()[0]
    finally:
        sock.close()


def read_single_value(client: ModbusTcpClient) -> int | None:
    rr = client.read_holding_registers(RECEIVE_REGISTER, count=1, device_id=PLC_UNIT_ID)
    if rr.isError():
        return None
    return int(rr.registers[0])


def main() -> None:
    local_host = get_local_ip_for_target(PLC_HOST, PLC_PORT)
    client = ModbusTcpClient(host=PLC_HOST, port=PLC_PORT, source_address=(local_host, 0))

    if not client.connect():
        raise RuntimeError(f"Cannot connect to PLC at {PLC_HOST}:{PLC_PORT}")

    print(
        f"[INFO] Connected PLC {PLC_HOST}:{PLC_PORT} from {local_host}, "
        f"unit_id={PLC_UNIT_ID}"
    )
    print(f"[INFO] Listening holding register {RECEIVE_REGISTER}...")

    last_value = None

    try:
        while True:
            value = read_single_value(client)
            if value is not None and value != last_value:
                print(f"[OK] Received from PLC: {value}")
                last_value = value
            time.sleep(POLL_S)
    except KeyboardInterrupt:
        print("\n[INFO] Stopped by user")
    finally:
        client.close()
        print("[INFO] PLC connection closed")


if __name__ == "__main__":
    main()

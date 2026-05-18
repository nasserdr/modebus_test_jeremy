#!/usr/bin/env python3
"""
Dummy Modbus PLC test sender.

Hardcoded config only (no YAML).
Toggle modes by changing SEND_MODE below.
"""

import random
import socket
from typing import List, Tuple



from pymodbus.client import ModbusTcpClient


# -----------------------------------------------------------------------------
# HARD-CODED CONNECTION CONFIG 
# -----------------------------------------------------------------------------
# LOCAL_HOST = "192.168.1.21"  # Optional static local IP override
PLC_HOST = "192.168.1.10"
PLC_PORT = 502
PLC_UNIT_ID = 1

# Base register where data will be written
# Example map used here:
#   base+0: detection count
#   base+1: max confidence * 1000
#   base+2..: box payload (optional)
#             for each box: x1, y1, x2, y2, score*1000
BASE_REGISTER = 100


# -----------------------------------------------------------------------------
# MODE TO TEST (change this)
# -----------------------------------------------------------------------------
# Options: "SINGLE_NUMBER" or "RANDOM_BOXES"
SEND_MODE = "RANDOM_BOXES"

# SINGLE_NUMBER mode value
SINGLE_NUMBER_VALUE = 55

# RANDOM_BOXES mode params
NUM_RANDOM_BOXES = 3
IMAGE_WIDTH = 8000
IMAGE_HEIGHT = 2048


def get_local_ip_for_target(target_ip: str, target_port: int) -> str:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect((target_ip, target_port))
        return sock.getsockname()[0]
    finally:
        sock.close()


def generate_random_boxes(n: int) -> List[Tuple[int, int, int, int, float]]:
    boxes = []
    for _ in range(n):
        x1 = random.randint(0, IMAGE_WIDTH - 2)
        y1 = random.randint(0, IMAGE_HEIGHT - 2)
        x2 = random.randint(x1 + 1, IMAGE_WIDTH - 1)
        y2 = random.randint(y1 + 1, IMAGE_HEIGHT - 1)
        score = random.uniform(0.2, 0.99)
        boxes.append((x1, y1, x2, y2, score))
    return boxes


def send_single_number(client: ModbusTcpClient) -> None:
    value = int(random.randint(0,1000))
    rr = client.write_register(BASE_REGISTER, value, device_id=PLC_UNIT_ID)
    if rr.isError():
        raise RuntimeError(f"Write single register failed: {rr}")
    print(f"[OK] Wrote SINGLE_NUMBER {value} -> register {BASE_REGISTER}")


def send_random_boxes(client: ModbusTcpClient) -> None:
    boxes = generate_random_boxes(NUM_RANDOM_BOXES)

    # Header
    det_count = len(boxes)
    max_score = max(int(s * 1000.0) for (_, _, _, _, s) in boxes) if boxes else 0

    rr = client.write_register(BASE_REGISTER + 0, det_count, device_id=PLC_UNIT_ID)
    if rr.isError():
        raise RuntimeError(f"Write det_count failed: {rr}")

    rr = client.write_register(BASE_REGISTER + 1, max_score, device_id=PLC_UNIT_ID)
    if rr.isError():
        raise RuntimeError(f"Write max_score failed: {rr}")

    # Payload registers for boxes
    # each box => [x1, y1, x2, y2, score*1000]
    payload: List[int] = []
    for (x1, y1, x2, y2, score) in boxes:
        payload.extend(
            [
                x1,
                y1,
                x2,
                y2,
                int(score * 1000.0),
            ]
        )
    print(payload)
    if payload:
        rr = client.write_registers(BASE_REGISTER + 2, payload, device_id=PLC_UNIT_ID)
        if rr.isError():
            raise RuntimeError(f"Write boxes payload failed: {rr}")

    print(f"[OK] Wrote RANDOM_BOXES count={det_count} max_score={max_score} base={BASE_REGISTER}")
    for i, (x1, y1, x2, y2, score) in enumerate(boxes):
        print(f"  box{i}: ({x1},{y1})-({x2},{y2}) score={score:.3f}")


def main() -> None:
    local_host = get_local_ip_for_target(PLC_HOST, PLC_PORT)
    print(local_host)
    client = ModbusTcpClient(host=PLC_HOST, port=PLC_PORT, source_address=(local_host, 0))
    print(client)
    while True:
        try:
            if not client.connect():
                raise RuntimeError(f"Cannot connect to PLC at {PLC_HOST}:{PLC_PORT}")
            print(
                f"[OK] Connected to PLC {PLC_HOST}:{PLC_PORT} from {local_host}, "
                f"unit_id={PLC_UNIT_ID}"
            )

            if SEND_MODE == "SINGLE_NUMBER":
                send_single_number(client)
            elif SEND_MODE == "RANDOM_BOXES":
                send_random_boxes(client)
            else:
                raise ValueError(f"Unsupported SEND_MODE: {SEND_MODE}")

        finally:
            client.close()
            print("[INFO] Connection closed")


if __name__ == "__main__":
    main()

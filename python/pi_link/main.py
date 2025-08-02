# File: pi_link/main.py

import bluetooth
import logging
import json
import time

from pn532_uart import PN532UART
from emv_stack import EMVHandler

logging.basicConfig(level=logging.INFO)

# === INIT PN532 ===
pn532 = PN532UART(port="/dev/serial0", baudrate=115200)
pn532.initialize()

# === INIT Bluetooth Classic Socket ===
server_sock = bluetooth.BluetoothSocket(bluetooth.RFCOMM)
server_sock.bind(("", bluetooth.PORT_ANY))
server_sock.listen(1)

port = server_sock.getsockname()[1]
bluetooth.advertise_service(
    server_sock,
    "EMVPwnrPiService",
    service_id="00001101-0000-1000-8000-00805F9B34FB",
    service_classes=["00001101-0000-1000-8000-00805F9B34FB", bluetooth.SERIAL_PORT_CLASS],
    profiles=[bluetooth.SERIAL_PORT_PROFILE]
)

logging.info(f"[Pi] Waiting for Android connection on RFCOMM port {port}...")
client_sock, client_info = server_sock.accept()
logging.info(f"[Pi] Connected to Android: {client_info}")

handler = EMVHandler(pn532)

try:
    while True:
        data = client_sock.recv(1024).decode().strip()
        if not data:
            continue

        logging.info(f"[Pi] Command received: {data}")

        if data == "READ_EMV":
            session_json = handler.read_card()
            client_sock.send((session_json + "\n").encode())

        elif data == "START_HCE":
            client_sock.send("HCE not supported on Pi.\n".encode())

        else:
            client_sock.send(f"Unrecognized command: {data}\n".encode())

except Exception as e:
    logging.error(f"[Pi] Error: {str(e)}")

finally:
    client_sock.close()
    server_sock.close()
    logging.info("[Pi] Connection closed.")

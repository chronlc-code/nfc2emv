# File: pi_link/pn532_uart.py

import serial
import time
import logging

class PN532UART:
    PREAMBLE = b'\x00\x00\xFF'
    POSTAMBLE = b'\x00'
    HOST_TO_PN532 = 0xD4
    PN532_TO_HOST = 0xD5

    def __init__(self, port="/dev/serial0", baudrate=115200):
        self.ser = serial.Serial(port, baudrate, timeout=1)
        logging.info("[PN532] UART opened on %s", port)

    def initialize(self):
        logging.info("[PN532] Sending wakeup sequence...")
        self._wakeup()
        self._send_command(b'\x02')  # GetFirmwareVersion
        time.sleep(0.5)
        response = self._read_response()
        logging.info("[PN532] Firmware: %s", response.hex())

    def _wakeup(self):
        self.ser.write(b'\x55' * 20)
        time.sleep(0.1)

    def _checksum(self, data):
        return (~sum(data) + 1) & 0xFF

    def _send_command(self, data):
        length = len(data) + 1
        lcs = self._checksum([length])
        frame = self.PREAMBLE + bytes([length, lcs])
        body = bytes([self.HOST_TO_PN532]) + data
        dcs = self._checksum(body)
        frame += body + bytes([dcs]) + self.POSTAMBLE
        logging.debug("[PN532] TX: %s", frame.hex())
        self.ser.write(frame)

    def _read_response(self):
        header = self.ser.read(6)
        if header[:3] != self.PREAMBLE:
            raise IOError("Bad preamble from PN532")

        length = header[3]
        lcs = header[4]
        if (length + lcs) & 0xFF != 0:
            raise IOError("Length checksum mismatch")

        direction = self.ser.read(1)
        if direction != bytes([self.PN532_TO_HOST]):
            raise IOError("Bad direction byte")

        payload = self.ser.read(length - 1)
        dcs = self.ser.read(1)
        post = self.ser.read(1)
        logging.debug("[PN532] RX: %s", payload.hex())
        return payload

    def in_list_passive_target(self):
        self._send_command(b'\x4A\x01\x00')
        time.sleep(0.3)
        resp = self._read_response()
        if not resp or resp[0] != 0x01:
            logging.warning("[PN532] No passive target found.")
            return False
        logging.info("[PN532] Target detected.")
        return True

    def send_apdu(self, apdu_bytes):
        cmd = b'\x40' + apdu_bytes
        self._send_command(cmd)
        time.sleep(0.2)
        resp = self._read_response()
        if not resp or resp[0] != 0x00:
            raise IOError("APDU exchange failed")
        return resp[1:]

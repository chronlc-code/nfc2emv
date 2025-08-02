# File: pi_link/emv_util.py

import random
from datetime import datetime
from Crypto.Cipher import DES3

def parse_tlv(data):
    """Parse TLV into a dict {tag: hexstring}."""
    pos = 0
    tlv = {}
    while pos < len(data):
        tag = data[pos]
        pos += 1
        if tag & 0x1F == 0x1F:
            tag = (tag << 8) | data[pos]
            pos += 1
        length = data[pos]
        pos += 1
        value = data[pos:pos+length]
        pos += length
        tlv[f"{tag:02X}"] = value.hex().upper()
    return tlv

def parse_pdol(parsed):
    pdol_raw = parsed.get("9F38", "")
    if not pdol_raw:
        return []
    data = bytes.fromhex(pdol_raw)
    pdol = []
    i = 0
    while i < len(data):
        tag = data[i]
        i += 1
        if tag & 0x1F == 0x1F:
            tag = (tag << 8) | data[i]
            i += 1
        length = data[i]
        i += 1
        pdol.append((f"{tag:02X}", length))
    return pdol

def fill_pdol_data(pdol_def):
    buf = b''
    for tag, length in pdol_def:
        if tag == "9F02":  # Amount
            buf += b'\x00' * length
        elif tag == "9F1A":  # Terminal country
            buf += b'\x02\x50'
        elif tag == "9A":  # Date
            buf += datetime.utcnow().strftime('%y%m%d').encode()
        elif tag == "9F37":  # Unpredictable number
            buf += random.randbytes(length)
        else:
            buf += b'\x00' * length
    return buf

def parse_cdol(hexstr):
    return bytes.fromhex(hexstr) if hexstr else b'\x00' * 20

def generate_ac_apdu(cdol_data):
    return b'\x80\xAE\x00\x00' + bytes([len(cdol_data)]) + cdol_data + b'\x00'

def derive_session_key(ac_tags, gpo_tags):
    atc_hex = gpo_tags.get("9F36", "0000")
    atc = bytes.fromhex(atc_hex.zfill(4))
    k = b'\x01\x02\x03\x04\x05\x06\x07\x08' * 2  # test MKAC
    f1 = atc + b'\xF0' + b'\x00'*5
    f2 = atc + b'\x0F' + b'\x00'*5
    c1 = DES3.new(k, DES3.MODE_ECB).encrypt(f1)
    c2 = DES3.new(k, DES3.MODE_ECB).encrypt(f2)
    return (c1 + c2).hex().upper()

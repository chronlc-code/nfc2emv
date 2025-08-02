# File: pi_link/emv_stack.py

import json
import logging
from datetime import datetime

from emv_util import parse_tlv, parse_pdol, fill_pdol_data, parse_cdol, generate_ac_apdu, derive_session_key

class EMVHandler:
    def __init__(self, pn532):
        self.pn532 = pn532
        self.apdu_log = []

    def read_card(self):
        logging.info("[EMV] Starting card read workflow...")

        if not self.pn532.in_list_passive_target():
            return json.dumps({"error": "no card detected"})

        session = {
            "timestamp": datetime.utcnow().isoformat(),
            "aid_sessions": [],
            "apdu_log": [],
        }

        # 1. SELECT PPSE
        ppse_apdu = bytes.fromhex("00A404000E325041592E5359532E444446303100")
        ppse_resp = self.send_apdu(ppse_apdu, "SELECT PPSE")
        ppse_tags = parse_tlv(ppse_resp)

        aids = self.extract_aids(ppse_tags)
        logging.info(f"[EMV] AIDs found: {aids}")

        for aid_hex in aids:
            aid_obj = self.handle_aid(aid_hex)
            session["aid_sessions"].append(aid_obj)

        session["apdu_log"] = self.apdu_log
        session["card_id"] = self.build_card_id(aids[0]) if aids else "unknown"

        return json.dumps(session, indent=2)

    def handle_aid(self, aid_hex):
        logging.info(f"[EMV] Handling AID: {aid_hex}")
        session = {
            "aid": aid_hex,
            "pdol": [],
            "cdol1": "",
            "cdol2": "",
            "ac": "",
            "arqc": "",
            "arpc": "",
            "raw_tags": {}
        }

        # 2. SELECT AID
        aid_len = len(aid_hex) // 2
        select_apdu = bytes.fromhex(f"00A40400{aid_len:02X}" + aid_hex)
        select_resp = self.send_apdu(select_apdu, f"SELECT AID {aid_hex}")
        select_tags = parse_tlv(select_resp)
        session["raw_tags"]["select"] = select_tags

        # 3. Extract and build PDOL → GPO
        pdol_def = parse_pdol(select_tags)
        pdol_data = fill_pdol_data(pdol_def)
        gpo_apdu = self.build_gpo_apdu(pdol_data)
        gpo_resp = self.send_apdu(gpo_apdu, "GPO (Get Processing Options)")
        gpo_tags = parse_tlv(gpo_resp)
        session["pdol"] = pdol_def
        session["raw_tags"]["gpo"] = gpo_tags

        # 4. Extract CDOL1
        cdol_hex = gpo_tags.get("8C", "")
        cdol_bytes = bytes.fromhex(cdol_hex) if cdol_hex else b'\x00'*20
        session["cdol1"] = cdol_hex

        # 5. Generate AC
        ac_apdu = generate_ac_apdu(cdol_bytes)
        ac_resp = self.send_apdu(ac_apdu, "GENERATE AC")
        ac_tags = parse_tlv(ac_resp)
        session["raw_tags"]["ac"] = ac_tags

        session["ac"] = ac_tags.get("9F26", "")
        session["arqc"] = ac_tags.get("9F26", "")
        session["arpc"] = self.build_arpc(session["arqc"], ac_tags.get("9F10", ""))
        session["session_key"] = derive_session_key(ac_tags, gpo_tags)

        return session

    def send_apdu(self, apdu_bytes, label="APDU"):
        resp = self.pn532.send_apdu(apdu_bytes)
        record = {
            "sent": apdu_bytes.hex().upper(),
            "received": resp.hex().upper(),
            "label": label
        }
        self.apdu_log.append(record)
        logging.info(f"[APDU] {label}: {record['sent']} → {record['received']}")
        return resp

    def build_gpo_apdu(self, pdol_bytes):
        data_len = len(pdol_bytes)
        return bytes.fromhex("80A80000") + bytes([data_len + 2]) + b'\x83' + bytes([data_len]) + pdol_bytes + b'\x00'

    def build_arpc(self, arqc_hex, iad_hex):
        if not arqc_hex:
            return ""
        arqc = bytes.fromhex(arqc_hex)
        arc = b'\x30\x30'  # ARC = "00"
        padded = arc + b'\x00' * 6
        xored = bytes([a ^ b for a, b in zip(arqc, padded)])
        dummy_key = b'\x01\x02\x03\x04\x05\x06\x07\x08'*2
        from Crypto.Cipher import DES3
        cipher = DES3.new(dummy_key, DES3.MODE_ECB)
        return cipher.encrypt(xored).hex().upper()

    def extract_aids(self, parsed):
        aids = []
        for val in parsed.values():
            if val.startswith("A000"):
                aids.append(val)
        return aids

    def build_card_id(self, aid):
        import hashlib
        return hashlib.sha1(aid.encode()).hexdigest()[:10]

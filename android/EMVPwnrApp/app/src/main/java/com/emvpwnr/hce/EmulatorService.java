// File: EMVPwnrApp/app/src/main/java/com/emvpwnr/hce/EmulatorService.java

package com.emvpwnr.hce;

import android.content.Context;
import android.nfc.cardemulation.HostApduService;
import android.os.Bundle;
import android.util.Log;

import java.util.Arrays;
import java.util.HashMap;
import java.util.Map;

/**
 * Android ISO-DEP HCE emulator.
 * Intercepts SELECT and GPO commands and returns spoofed responses.
 */
public class EmulatorService extends HostApduService {

    private static final String TAG = "EmulatorService";

    // Example AID we are pretending to host
    public static final String SELECT_AID = "325041592E5359532E4444463031"; // "2PAY.SYS.DDF01"

    // Spoofed response map (APDU command hex → response hex)
    private static final Map<String, String> SPOOF_RESPONSES = new HashMap<>();

    static {
        SPOOF_RESPONSES.put("00A404000E325041592E5359532E4444463031", "6F21840E325041592E5359532E4444463031A50F500B5649534120435245444954");
        SPOOF_RESPONSES.put("80A8000008830000000000000000", "770A8202000094040801019000"); // Dummy GPO Response
    }

    @Override
    public byte[] processCommandApdu(byte[] apdu, Bundle extras) {
        String hexApdu = bytesToHex(apdu);
        Log.i(TAG, "Received APDU: " + hexApdu);

        String responseHex = SPOOF_RESPONSES.getOrDefault(hexApdu, "6F00"); // fallback: FCI Template not found
        byte[] responseBytes = hexToBytes(responseHex);

        Log.i(TAG, "Responding with: " + responseHex);
        return responseBytes;
    }

    @Override
    public void onDeactivated(int reason) {
        Log.i(TAG, "HCE Deactivated: reason=" + reason);
    }

    public void startEmulation() {
        // Placeholder for programmatic launch (if supported)
        // In Android, HCE starts automatically when tag reader selects service
    }

    // Util: convert hex string to byte array
    private byte[] hexToBytes(String hex) {
        int len = hex.length();
        byte[] data = new byte[len / 2];
        for (int i = 0; i < len; i += 2)
            data[i / 2] = (byte) ((Character.digit(hex.charAt(i), 16) << 4)
                                + Character.digit(hex.charAt(i + 1), 16));
        return data;
    }

    // Util: convert bytes to hex string
    private String bytesToHex(byte[] bytes) {
        StringBuilder sb = new StringBuilder();
        for (byte b : bytes)
            sb.append(String.format("%02X", b));
        return sb.toString();
    }
}

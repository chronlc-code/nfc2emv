// File: EMVPwnrApp/app/src/main/java/com/emvpwnr/bluetooth/BluetoothManager.java

package com.emvpwnr.bluetooth;

import android.app.Activity;
import android.bluetooth.BluetoothAdapter;
import android.bluetooth.BluetoothDevice;
import android.bluetooth.BluetoothSocket;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import android.widget.TextView;

import java.io.IOException;
import java.io.OutputStream;
import java.util.Set;
import java.util.UUID;

public class BluetoothManager {

    private static final UUID BT_UUID = UUID.fromString("00001101-0000-1000-8000-00805F9B34FB");

    private final Activity context;
    private final BluetoothAdapter btAdapter;
    private final TextView statusView;
    private BluetoothSocket socket;
    private OutputStream out;

    public BluetoothManager(Activity context, TextView statusView) {
        this.context = context;
        this.statusView = statusView;
        this.btAdapter = BluetoothAdapter.getDefaultAdapter();
    }

    public void connectToPi() {
        if (btAdapter == null) {
            updateStatus("Bluetooth not supported.");
            return;
        }
        if (!btAdapter.isEnabled()) {
            updateStatus("Bluetooth is disabled.");
            return;
        }

        BluetoothDevice device = findPairedRaspberryPi();
        if (device == null) {
            updateStatus("Raspberry Pi not found.");
            return;
        }

        try {
            socket = device.createRfcommSocketToServiceRecord(BT_UUID);
            socket.connect();
            out = socket.getOutputStream();
            updateStatus("Connected to: " + device.getName());
        } catch (IOException e) {
            updateStatus("Connection failed: " + e.getMessage());
        }
    }

    public boolean isConnected() {
        return socket != null && socket.isConnected();
    }

    public void sendCommand(String command) {
        if (!isConnected() || out == null) {
            updateStatus("Bluetooth not connected.");
            return;
        }
        try {
            out.write((command + "\n").getBytes());
            out.flush();
            updateStatus("Sent command: " + command);
        } catch (IOException e) {
            updateStatus("Send failed: " + e.getMessage());
        }
    }

    private BluetoothDevice findPairedRaspberryPi() {
        Set<BluetoothDevice> devices = btAdapter.getBondedDevices();
        for (BluetoothDevice device : devices) {
            if (device.getName() != null && device.getName().toLowerCase().contains("raspberry")) {
                return device;
            }
        }
        return null;
    }

    private void updateStatus(String msg) {
        new Handler(Looper.getMainLooper()).post(() -> statusView.setText("Status: " + msg));
        Log.d("BluetoothManager", msg);
    }
}

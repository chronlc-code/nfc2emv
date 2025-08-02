// File: EMVPwnrApp/app/src/main/java/com/emvpwnr/MainActivity.java

package com.emvpwnr;

import android.app.Activity;
import android.os.Bundle;
import android.view.View;
import android.widget.Button;
import android.widget.TextView;
import android.widget.Toast;

import com.emvpwnr.bluetooth.BluetoothManager;
import com.emvpwnr.hce.EmulatorService;
import com.emvpwnr.json.SessionManager;

public class MainActivity extends Activity {

    private TextView statusText;
    private Button connectBtn, readCardBtn, emulateBtn, dbBtn, modifyBtn;
    private BluetoothManager btManager;
    private EmulatorService emulatorService;
    private SessionManager sessionManager;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);
        initializeViews();

        btManager = new BluetoothManager(this, statusText);
        emulatorService = new EmulatorService(this);
        sessionManager = new SessionManager(this);

        connectBtn.setOnClickListener(v -> btManager.connectToPi());
        readCardBtn.setOnClickListener(v -> {
            if (!btManager.isConnected()) {
                toast("Not connected to Pi.");
                return;
            }
            btManager.sendCommand("READ_EMV");
        });

        emulateBtn.setOnClickListener(v -> {
            emulatorService.startEmulation();
            toast("HCE Emulation started.");
        });

        dbBtn.setOnClickListener(v -> sessionManager.viewDatabase());
        modifyBtn.setOnClickListener(v -> sessionManager.modifyCardDialog());
    }

    private void initializeViews() {
        statusText = findViewById(R.id.statusText);
        connectBtn = findViewById(R.id.connectBtn);
        readCardBtn = findViewById(R.id.readCardBtn);
        emulateBtn = findViewById(R.id.emulateBtn);
        dbBtn = findViewById(R.id.dbBtn);
        modifyBtn = findViewById(R.id.modifyBtn);
    }

    private void toast(String msg) {
        Toast.makeText(this, msg, Toast.LENGTH_SHORT).show();
    }
}

// File: EMVPwnrApp/app/src/main/java/com/emvpwnr/MainActivity.java

package com.emvpwnr;

import android.app.Activity;
import android.os.Bundle;
import android.widget.Button;
import android.widget.TextView;

public class MainActivity extends Activity {

    private TextView statusText;
    private BluetoothService btService;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        statusText = findViewById(R.id.statusText);
        btService = new BluetoothService(this, statusText);

        Button connectBtn = findViewById(R.id.connectBtn);
        Button readCardBtn = findViewById(R.id.readCardBtn);
        Button emulateBtn = findViewById(R.id.emulateBtn);

        connectBtn.setOnClickListener(v -> btService.startConnection());
        readCardBtn.setOnClickListener(v -> btService.sendCommand("READ_EMV"));
        emulateBtn.setOnClickListener(v -> btService.sendCommand("START_HCE"));
    }
}

// File: EMVPwnrApp/app/src/main/java/com/emvpwnr/json/SessionManager.java

package com.emvpwnr.json;

import android.app.AlertDialog;
import android.content.Context;
import android.os.Environment;
import android.util.Log;
import android.widget.EditText;
import android.widget.ScrollView;
import android.widget.TextView;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.*;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/**
 * Handles local session data: JSON logs, viewing, modification.
 */
public class SessionManager {

    private static final String TAG = "SessionManager";
    private final Context context;

    public SessionManager(Context context) {
        this.context = context;
    }

    public void saveSession(JSONObject jsonData) {
        try {
            String cardId = jsonData.optString("card_id", "unknown");
            String timestamp = new SimpleDateFormat("yyyyMMdd_HHmmss", Locale.US).format(new Date());
            String filename = "emv_" + cardId + "_" + timestamp + ".json";

            File dir = new File(context.getExternalFilesDir(null), "sessions");
            if (!dir.exists()) dir.mkdirs();

            File file = new File(dir, filename);
            try (FileWriter writer = new FileWriter(file)) {
                writer.write(jsonData.toString(4));
            }

            Log.i(TAG, "Saved session to " + file.getAbsolutePath());

        } catch (IOException | JSONException e) {
            Log.e(TAG, "Failed to save session: " + e.getMessage());
        }
    }

    public void viewDatabase() {
        File dir = new File(context.getExternalFilesDir(null), "sessions");
        if (!dir.exists()) {
            Log.w(TAG, "No sessions folder found.");
            return;
        }

        File[] files = dir.listFiles((d, name) -> name.endsWith(".json"));
        if (files == null || files.length == 0) {
            showAlert("Database", "No saved sessions.");
            return;
        }

        StringBuilder dbList = new StringBuilder();
        for (File f : files) {
            dbList.append(f.getName()).append("\n");
        }

        showAlert("Card Database", dbList.toString());
    }

    public void modifyCardDialog() {
        EditText input = new EditText(context);
        input.setHint("Enter spoofed card AID or tag");

        new AlertDialog.Builder(context)
            .setTitle("Modify/Spoof Data")
            .setMessage("You can manually override fields for next emulation session.")
            .setView(input)
            .setPositiveButton("OK", (d, w) -> {
                String newVal = input.getText().toString().trim();
                Log.i(TAG, "Spoof input: " + newVal);
                // In future: apply this override into emulator buffer
            })
            .setNegativeButton("Cancel", null)
            .show();
    }

    private void showAlert(String title, String body) {
        ScrollView scroller = new ScrollView(context);
        TextView txt = new TextView(context);
        txt.setText(body);
        txt.setPadding(20, 20, 20, 20);
        scroller.addView(txt);

        new AlertDialog.Builder(context)
            .setTitle(title)
            .setView(scroller)
            .setPositiveButton("Close", null)
            .show();
    }
}

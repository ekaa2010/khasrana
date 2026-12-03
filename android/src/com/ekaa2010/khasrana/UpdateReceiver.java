package com.ekaa2010.khasrana;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

// After the app is updated (package replaced), try to relaunch straight into
// the new version. Some Android versions block background activity starts —
// where blocked, the system installer's own "Open" button is the fallback.
public class UpdateReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context context, Intent intent) {
        if (Intent.ACTION_MY_PACKAGE_REPLACED.equals(intent.getAction())) {
            try {
                Intent launch = new Intent(context, MainActivity.class);
                launch.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
                context.startActivity(launch);
            } catch (Exception ignored) { }
        }
    }
}

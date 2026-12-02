package com.winlator.cmod;

import android.os.Build;
import java.util.Locale;

/** Device check only; leave the user free to select a compatible driver. */
public final class VexNativeDefaults {
    private VexNativeDefaults() {}
    public static boolean isPoco() {
        String model = Build.MODEL == null ? "" : Build.MODEL.toLowerCase(Locale.ROOT);
        return "duchamp".equalsIgnoreCase(Build.DEVICE) ||
            model.equals("2311drk48g") || model.equals("2311drk48i") ||
            model.equals("2311drk48c") || model.contains("poco x6 pro");
    }
}

package com.winlator.cmod;

import java.util.Locale;

/** Accept both VEX shortcut encodings while keeping other launch commands with Wine. */
public final class VexImportedPath {
    private VexImportedPath() {}

    public static String decode(String exec) {
        if (exec == null || !exec.startsWith("wine ")) return null;
        String encoded = exec.substring(5);
        for (String separator : new String[]{"\\\\\\\\", "\\\\"}) {
            String prefix = "C:" + separator + "VexGames" + separator;
            if (!encoded.regionMatches(true, 0, prefix, 0, prefix.length())) continue;
            String path = encoded.replace(separator, "\\").replace("\\ ", " ");
            if (path.toLowerCase(Locale.ROOT).endsWith(".exe")
                    && path.lastIndexOf('\\') > "C:\\VexGames\\".length()) return path;
        }
        return null;
    }
}

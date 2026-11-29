package com.winlator;

/**
 * One fixed, device-specific performance profile. No multi-profile chooser.
 * Workload-dependent game FPS and thermals still require on-device testing.
 */
public final class VexPocoProfileSpec {
    public static final String ID = "poco-x6-pro-mali-g615-v3-smooth";
    public static final String NAME = "POCO X6 Pro • Mali Performance";
    public static final String SCREEN = "960x540";
    public static final String GRAPHICS = "vortek,gladio";
    public static final String DX_WRAPPER = "dxvk";
    public static final String BOX64 = "INTERMEDIATE";
    // Explicit separator: GraphicsDrivers/DXWrappers use separate Vulkan/secondary configs.
    public static final String DX_CONFIG = "framerate=30|";
    public static final int FPS_CAP = 30;
    public static final String ENV =
        "MESA_SHADER_CACHE_DISABLE=false MESA_SHADER_CACHE_MAX_SIZE=1024MB " +
        "mesa_glthread=true WINEESYNC=1 WINEDEBUG=-all DXVK_LOG_LEVEL=none";
    private VexPocoProfileSpec() {}

    /** Retain game-specific environment variables while removing irrelevant Adreno/Zink flags. */
    public static String mergeEnv(String existing) {
        java.util.LinkedHashMap<String, String> vars = new java.util.LinkedHashMap<>();
        if (existing != null) {
            for (String entry : existing.trim().split("\\s+")) {
                int at = entry.indexOf('=');
                if (at <= 0) continue;
                String key = entry.substring(0, at);
                if (key.equals("TU_DEBUG") || key.startsWith("ZINK_")) continue;
                vars.put(key, entry.substring(at + 1));
            }
        }
        for (String entry : ENV.split(" ")) {
            int at = entry.indexOf('=');
            vars.put(entry.substring(0, at), entry.substring(at + 1));
        }
        StringBuilder out = new StringBuilder();
        for (java.util.Map.Entry<String, String> entry : vars.entrySet()) {
            if (out.length() > 0) out.append(' ');
            out.append(entry.getKey()).append('=').append(entry.getValue());
        }
        return out.toString();
    }

    /** Allow the Android scheduler to distribute Wine, Box64 and graphics
     * threads over ALL online cores. Previously forcing only 4 big cores
     * could starve game/background threads and cause frame-time spikes.
     * This is a single deterministic profile, not a preset selector. */
    public static String cpuAffinity(int cpuCount) {
        if (cpuCount < 1 || cpuCount > 64) return "";
        StringBuilder cores = new StringBuilder();
        for (int i = 0; i < cpuCount; i++) {
            if (i > 0) cores.append(',');
            cores.append(i);
        }
        return cores.toString();
    }
}

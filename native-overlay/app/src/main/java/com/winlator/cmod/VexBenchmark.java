package com.winlator.cmod;

import android.content.Context;
import android.content.SharedPreferences;
import java.util.Locale;

/** One bounded histogram per play session, measured at guest presentation callbacks. */
public final class VexBenchmark {
    private final int[] times = new int[2001];
    private boolean active = true, saved;
    private long totalNs, frames, previousNs;
    private long lateNs, lateFrames;
    private final String name;

    public VexBenchmark(String name) { this.name = name; }

    public synchronized void frame(long now) {
        if (!active || saved) return;
        if (previousNs != 0 && now > previousNs) {
            long dt = now - previousNs;
            totalNs += dt;
            frames++;
            times[(int)Math.min(2000, Math.round(dt / 1e6))]++;
            if (totalNs >= 900_000_000_000L) { lateFrames++; lateNs += dt; }
        }
        previousNs = now;
    }

    public synchronized void foreground(boolean active) { this.active = active; previousNs = 0; }

    public synchronized void save(Context context) {
        if (frames < 2 || saved) return;
        saved = true;
        long rank = (frames * 99 + 99) / 100, seen = 0;
        int p99 = 0;
        for (; p99 < 2000; p99++) {
            seen += times[p99];
            if (seen >= rank) break;
        }
        String late = lateNs > 0 ? String.format(Locale.ROOT, "%.1f FPS", lateFrames * 1e9 / lateNs) : "—";
        String report = String.format(Locale.ROOT, "%s · %d dk %d sn\nOrtalama %.1f FPS · P99 %d ms%s\n15. dakikadan sonra %s",
            name, totalNs / 60000000000L, totalNs / 1000000000L % 60, frames * 1e9 / totalNs, p99,
            p99 == 2000 ? "+" : "", late);
        SharedPreferences prefs = context.getSharedPreferences("vex_benchmark", 0);
        prefs.edit().putString("previous", prefs.getString("latest", "")).putString("latest", report).commit();
    }

    public static void menu(androidx.fragment.app.Fragment fragment, android.view.Menu menu) {
        SharedPreferences prefs = fragment.requireContext().getSharedPreferences("vex_benchmark", 0);
        menu.add("Performans ölçümü").setOnMenuItemClickListener(item -> {
            String history = prefs.getString("latest", "") + "\n\n" + prefs.getString("previous", "");
            boolean enabled = prefs.getBoolean("enabled", false);
            new androidx.appcompat.app.AlertDialog.Builder(fragment.requireContext())
                .setTitle("Oyun performansı")
                .setMessage(history.trim().isEmpty() ? "Ölçümü açıp oyunu başlat. Sonucu görmek için kütüphaneye dön." : history.trim())
                .setPositiveButton(enabled ? "Ölçümü kapat" : "Ölçümü aç",
                    (dialog, which) -> prefs.edit().putBoolean("enabled", !enabled).apply())
                .setNegativeButton(android.R.string.cancel, null).show();
            return true;
        });
    }
}

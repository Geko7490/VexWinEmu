package com.winlator.cmod;

import android.content.Context;
import android.os.Handler;
import android.os.Looper;
import androidx.appcompat.app.AlertDialog;
import androidx.fragment.app.Fragment;
import com.winlator.cmod.container.Container;
import com.winlator.cmod.container.ContainerManager;
import com.winlator.cmod.contents.ContentsManager;
import com.winlator.cmod.core.DefaultVersion;
import com.winlator.cmod.core.FileUtils;
import com.winlator.cmod.core.TarCompressorUtils;
import com.winlator.cmod.core.PreloaderDialog;
import com.winlator.cmod.xenvironment.ImageFs;
import java.io.File;
import java.io.IOException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import org.json.JSONObject;

public final class VexOfflineSetup {
    private static final String WINE = "proton-10-arm64ec";
    private static final ExecutorService worker = Executors.newSingleThreadExecutor();
    private final MainActivity activity;
    private boolean pending;
    private boolean ready;

    public VexOfflineSetup(MainActivity activity) { this.activity = activity; }

    public void start() {
        if (ready || pending || activity.isFinishing() || activity.isDestroyed()) return;
        pending = true;
        PreloaderDialog progress = new PreloaderDialog(activity);
        progress.show("Windows oyun ortamı hazırlanıyor…");
        Context context = activity.getApplicationContext();
        worker.execute(() -> {
            Exception failure = null;
            try { prepare(context); }
            catch (Exception e) {
                android.util.Log.e("VexSetup", "Offline setup failed", e);
                failure = e;
            }
            final Exception result = failure;
            new Handler(Looper.getMainLooper()).post(() -> {
                progress.close();
                if (activity.isFinishing() || activity.isDestroyed()) return;
                if (result != null) {
                    new AlertDialog.Builder(activity).setTitle("Oyun ortamı hazırlanamadı")
                        .setMessage(result.getMessage()).setCancelable(false)
                        .setPositiveButton("Tekrar dene", (d, w) -> { pending = false; start(); })
                        .setNegativeButton("Kapat", (d, w) -> activity.finish()).show();
                    return;
                }
                ready = true;
                pending = false;
                activity.getContainerManager().loadContainers();
                Fragment f = activity.getSupportFragmentManager().findFragmentById(R.id.FLFragmentContainer);
                if (f instanceof ShortcutsFragment && f.getView() != null) ((ShortcutsFragment)f).loadShortcutsList();
            });
        });
    }

    private static boolean installed(File root) {
        return new File(root, "bin/wine").canExecute() && new File(root, "bin/wineserver").canExecute()
            && new File(root, "lib/wine/aarch64-windows/ntdll.dll").isFile()
            && new File(root, "lib/wine/i386-windows/ntdll.dll").isFile();
    }

    private static void prepare(Context context) throws Exception {
        File opt = new File(ImageFs.find(context).getRootDir(), "opt");
        File runtime = new File(opt, WINE);
        if (!installed(runtime)) {
            File stage = new File(opt, ".vex-proton-staging");
            if (stage.exists()) FileUtils.delete(stage);
            if (!stage.mkdirs() || !TarCompressorUtils.extract(TarCompressorUtils.Type.ZSTD, context,
                    WINE + ".tzst", stage) || !installed(stage))
                throw new IOException("Proton dosyaları açılamadı. Telefonun boş alanını kontrol et.");
            if (runtime.exists() && !runtime.renameTo(new File(opt, ".vex-old-proton-" + System.nanoTime())))
                throw new IOException("Mevcut Proton klasörü korunamadı.");
            if (!stage.renameTo(runtime)) throw new IOException("Proton kurulumu tamamlanamadı.");
        }
        ContainerManager manager = new ContainerManager(context);
        for (Container c : manager.getContainers())
            if (new File(c.getRootDir(), ".wine/system.reg").isFile()) return;
        JSONObject settings = new JSONObject();
        settings.put("name", "VEX Windows");
        settings.put("wineVersion", WINE);
        settings.put("emulator", Container.DEFAULT_EMULATOR.toLowerCase(java.util.Locale.ROOT));
        settings.put("box64Version", DefaultVersion.WOWBOX64);
        settings.put("fexcoreVersion", DefaultVersion.FEXCORE);
        settings.put("dxwrapperConfig", Container.DEFAULT_DXWRAPPERCONFIG);
        settings.put("wincomponents", Container.DEFAULT_WINCOMPONENTS);
        Container c = manager.createContainer(settings, new ContentsManager(context));
        if (c == null || !new File(c.getRootDir(), ".wine/system.reg").isFile()
                || !new File(c.getRootDir(), ".wine/drive_c/windows").isDirectory())
            throw new IOException("Windows oyun ortamı açılamadı. Telefonun boş alanını kontrol et.");
    }
}

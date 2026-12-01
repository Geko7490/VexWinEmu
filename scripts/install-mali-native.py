#!/usr/bin/env python3
"""Integrate VEX on the pinned Mali+ source, preserving the native graphics pipeline."""
from pathlib import Path
import shutil
import sys

repo = Path(__file__).resolve().parents[1]
root = Path(sys.argv[1]).resolve()
java = root / "app/src/main/java/com/winlator/cmod"

def replace(path, old, new):
    raw = path.read_bytes()
    newline = "\r\n" if b"\r\n" in raw else "\n"
    text = raw.decode("utf-8").replace("\r\n", "\n")
    if text.count(old) != 1:
        raise RuntimeError(f"Missing or ambiguous patch anchor: {path}: {old[:100]}")
    path.write_bytes(text.replace(old, new, 1).replace("\n", newline).encode("utf-8"))

gradle = root / "app/build.gradle"
replace(gradle, 'versionCode 23', 'versionCode 44')
replace(gradle, 'versionName "1.2.1 Bionic"', 'versionName "0.5.3-offline"')
# Keep the original standard application ID to avoid breaking bundled native paths;
# it is different from the legacy VEX package com.winlator.
replace(gradle, 'standard {\n            dimension "version"\n            applicationId "com.winlator.mali.plus"\n            resValue "string", "app_name", "Winlator Mali+"', 'standard {\n            dimension "version"\n            applicationId "com.vexwinemu.mali.offline"\n            resValue "string", "app_name", "VEX WinEmu Offline"')
replace(gradle, "    implementation 'androidx.appcompat:appcompat:1.4.0'", "    implementation 'androidx.appcompat:appcompat:1.4.0'\n    implementation 'androidx.documentfile:documentfile:1.0.1'")

shortcuts = java / "ShortcutsFragment.java"
replace(shortcuts, "    private static final int REQUEST_CODE_ADD_GAME_EXE = 1003;", """    private static final int REQUEST_CODE_ADD_GAME_EXE = 1003;
    private static final int VEX_FOLDER_REQUEST = 7043;""")
replace(shortcuts, "        super.onActivityResult(requestCode, resultCode, data);", """        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == VEX_FOLDER_REQUEST) {
            if (resultCode == Activity.RESULT_OK && data != null && data.getData() != null && isAdded()) {
                Uri uri = data.getData();
                ArrayList<Container> containers = new ArrayList<>(manager.getContainers());
                if (containers.isEmpty()) {
                    ContentDialog.alert(requireContext(), "Önce bir Wine container oluştur.", null);
                    return;
                }
                String[] names = new String[containers.size()];
                for (int i = 0; i < names.length; i++) names[i] = containers.get(i).getName();
                ContentDialog.showSingleChoiceList(requireContext(), "Oyun container seç", names, index -> {
                    if (isAdded() && getActivity() instanceof MainActivity)
                        VexGameImporter.importFolder((MainActivity)getActivity(), containers.get(index), uri,
                            () -> { if (isAdded() && getView() != null) loadShortcutsList(); });
                });
            }
            return;
        }""")
replace(shortcuts, "    private void browseForGameExecutable() {\n        Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);", """    private void browseForGameExecutable() {
        new androidx.appcompat.app.AlertDialog.Builder(requireContext())
            .setTitle("VEX • Oyun ekle")
            .setItems(new String[]{"Klasör seç (tüm oyun dosyaları)", "Doğrudan EXE seç"}, (dialog, which) -> {
                if (which == 0) {
                    Intent folder = new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE);
                    folder.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);
                    startActivityForResult(folder, VEX_FOLDER_REQUEST);
                } else browseSingleExecutable();
            }).setNegativeButton(android.R.string.cancel, null).show();
    }

    private void browseSingleExecutable() {
        Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);""")

# New containers only: enable FSR, keep frame generation opt-in, use 30 FPS cap.
# Preserve custom graphics settings (PanVK, BCn modes) on existing containers.
manager = java / "container/ContainerManager.java"
replace(manager, "            container.setRootDir(containerDir);\n            container.loadData(data);", """            container.setRootDir(containerDir);
            container.loadData(data);
            if (com.winlator.cmod.VexNativeDefaults.isPoco()) {
                if (!data.has("screenSize")) container.setScreenSize("960x540");
                container.setCPUList(Container.getFallbackCPUList());
                container.setCPUListWoW64(Container.getFallbackCPUList());
                container.setBox64Preset(com.winlator.cmod.box64.Box64Preset.INTERMEDIATE);
                container.setGraphicsDriver(Container.DEFAULT_GRAPHICS_DRIVER);
                container.setGraphicsDriverConfig(Container.DEFAULT_GRAPHICSDRIVERCONFIG);
                container.setDXWrapper(Container.DEFAULT_DXWRAPPER);

                com.winlator.cmod.renderer.PostProcessing post = new com.winlator.cmod.renderer.PostProcessing(container.getExtra(com.winlator.cmod.renderer.PostProcessing.EXTRA_KEY));
                post.upscaler = com.winlator.cmod.renderer.PostProcessing.UPSCALER_FSR;
                if (container.getExtra(com.winlator.cmod.renderer.PostProcessing.EXTRA_KEY).isEmpty()) post.fpsLimit = 30;
                post.frameGen = false;
                post.frameGenTarget = 60;
                container.putExtra(com.winlator.cmod.renderer.PostProcessing.EXTRA_KEY, post.toString());
            }""")

# Decode imported shortcuts before the generic parser searches for a trailing "wine ".
shortcut = java / "container/Shortcut.java"
anchor = 'this.path = execArgs.lastIndexOf("wine ") != -1 ? StringUtils.unescape(execArgs.substring(execArgs.lastIndexOf("wine ") + 4)) : "";'
replace(shortcut, anchor, 'String importedPath = com.winlator.cmod.VexImportedPath.decode(execArgs);\n        ' +
        anchor.replace("this.path = ", "this.path = importedPath != null ? importedPath : "))

hud = java / "widget/WinlatorHUD.java"
replace(hud, "    public void onFrame() {", """    public volatile com.winlator.cmod.VexBenchmark benchmark;
    public void onFrame() {""")
replace(hud, "        lastOnFrameNs = now;", """        lastOnFrameNs = now;
        if (benchmark != null) benchmark.frame(now);""")
display = java / "XServerDisplayActivity.java"
replace(display, "    private boolean usbRumbleClaimed = false;", """    private VexBenchmark vexBenchmark;
    private boolean usbRumbleClaimed = false;""")
replace(display, "        if (container != null && container.isShowFPS()) {\n            hudDataSource", """        if (shortcut != null && getSharedPreferences("vex_benchmark", 0).getBoolean("enabled", false))
            vexBenchmark = new VexBenchmark(shortcut.name);
        if (container != null && (container.isShowFPS() || vexBenchmark != null)) {
            hudDataSource""")
replace(display, "    private void configureHudFrameGenerationStats(WinlatorHUD hud) {", """    private void configureHudFrameGenerationStats(WinlatorHUD hud) {
        hud.benchmark = vexBenchmark;""")
replace(display, "        super.onResume();", """        super.onResume();
        if (vexBenchmark != null) vexBenchmark.foreground(true);""")
replace(display, "        super.onPause();", """        super.onPause();
        if (vexBenchmark != null) vexBenchmark.foreground(false);""")
replace(display, "            com.winlator.cmod.logs.SessionLog.stopAndWait(this);", """            if (vexBenchmark != null) vexBenchmark.save(this);
            com.winlator.cmod.logs.SessionLog.stopAndWait(this);""")
replace(display, "        super.onDestroy();", """        if (vexBenchmark != null) vexBenchmark.save(this);
        super.onDestroy();""")
replace(shortcuts, "        inflater.inflate(R.menu.shortcuts_menu, menu);", """        inflater.inflate(R.menu.shortcuts_menu, menu);
        VexBenchmark.menu(this, menu);""")

res = root / "app/src/main/res"
for name in ("container_detail_fragment", "shortcut_settings_dialog"):
    layout = res / "layout" / (name + ".xml")
    text = layout.read_text()
    label = text.rindex("<TextView", 0, text.index('android:text="@string/screen_size"'))
    marker = text[label:text.index('android:text="@string/screen_size"') + len('android:text="@string/screen_size"')]
    replace(layout, marker, '<include layout="@layout/vex_fps_setting" />\n\n                        ' + marker)
replace(res / "values/arrays.xml", '<item>960x544 (16:9)</item>',
        '<item>960x540 (16:9)</item>\n        <item>960x544 (16:9)</item>')

details = java / "ContainerDetailFragment.java"
old = "loadScreenSizeSpinner(view, isEditMode() ? container.getScreenSize() : Container.DEFAULT_SCREEN_SIZE);"
replace(details, old, """boolean newPoco = !isEditMode() && VexNativeDefaults.isPoco();
        loadScreenSizeSpinner(view, isEditMode() ? container.getScreenSize() :
                (newPoco ? "960x540" : Container.DEFAULT_SCREEN_SIZE));
        com.winlator.cmod.renderer.PostProcessing displaySettings = new com.winlator.cmod.renderer.PostProcessing(
                isEditMode() ? container.getExtra(com.winlator.cmod.renderer.PostProcessing.EXTRA_KEY) : "");
        if (newPoco) displaySettings.fpsLimit = 30;
        Spinner fpsChoice = VexFpsSetting.bind(view, displaySettings.fpsLimit);""")
replace(details, "String screenSize = getScreenSize(view);",
        "String screenSize = getScreenSize(view);\n                displaySettings.fpsLimit = VexFpsSetting.selected(fpsChoice);")
replace(details, "container.setScreenSize(screenSize);",
        "container.setScreenSize(screenSize);\n                    container.putExtra(com.winlator.cmod.renderer.PostProcessing.EXTRA_KEY, displaySettings.toString());")
replace(details, 'rendererExtraData.put("rendererColorOrder", rendererColorOrderToSave);',
        'rendererExtraData.put(com.winlator.cmod.renderer.PostProcessing.EXTRA_KEY, displaySettings.toString());\n                    rendererExtraData.put("rendererColorOrder", rendererColorOrderToSave);')
settings = java / "contentdialog/ShortcutSettingsDialog.java"
anchor = "loadScreenSizeSpinner(getContentView(), shortcut.getExtra(\"screenSize\", shortcut.container.getScreenSize()), isDarkMode);"
replace(settings, anchor, anchor + """
        String gameDisplay = shortcut.getExtra(com.winlator.cmod.renderer.PostProcessing.EXTRA_KEY);
        com.winlator.cmod.renderer.PostProcessing displaySettings = new com.winlator.cmod.renderer.PostProcessing(
                gameDisplay.isEmpty() ? shortcut.container.getExtra(com.winlator.cmod.renderer.PostProcessing.EXTRA_KEY) : gameDisplay);
        Spinner fpsChoice = com.winlator.cmod.VexFpsSetting.bind(getContentView(), displaySettings.fpsLimit);""")
replace(settings, 'shortcut.putExtra("screenSize", screenSize);', '''shortcut.putExtra("screenSize", screenSize);
                int chosenFps = com.winlator.cmod.VexFpsSetting.selected(fpsChoice);
                if (displaySettings.fpsLimit != chosenFps) {
                    displaySettings.fpsLimit = chosenFps;
                    shortcut.putExtra(com.winlator.cmod.renderer.PostProcessing.EXTRA_KEY, displaySettings.toString());
                }''')

# Self-contained first launch. The two Proton assets are verified by the build.
main = java / "MainActivity.java"
replace(main, "    public ContainerManager getContainerManager() {", """    private final VexOfflineSetup offlineSetup = new VexOfflineSetup(this);

    public void startOfflineSetup() {
        if (!isFinishing() && !isDestroyed() && !ImageFsInstaller.installIfNeeded(this)) offlineSetup.start();
    }

    public ContainerManager getContainerManager() {""")
replace(main, "selectedMenuItemId > 0 ? selectedMenuItemId : R.id.main_menu_containers",
        "selectedMenuItemId > 0 ? selectedMenuItemId : R.id.main_menu_shortcuts")
contents = main.read_text()
start = contents.index("            if (checkStoragePermissions()) {")
end = contents.index("    @Override\n    public void onConfigurationChanged", start)
replace(main, contents[start:end], """        }
    }

""")
replace(main, """        if (checkStoragePermissions()) {
            if (!ImageFsInstaller.installIfNeeded(this)) {
                com.winlator.cmod.contents.WineDownloader.checkFirstLaunchWineSetup(this);
            }
        }""", "        if (!editInputControls) startOfflineSetup();")
installer = java / "xenvironment/ImageFsInstaller.java"
replace(installer, "                    installWineFromAssets(activity);", "                    // Proton is installed transactionally after the base filesystem.")
replace(installer, "            try {\n                clearRootDir(rootDir);",
        "            boolean installed = false;\n            try {\n                clearRootDir(rootDir);")
replace(installer, "                    resetContainerImgVersions(activity);", "                    resetContainerImgVersions(activity);\n                    installed = true;")
replace(installer, "                else AppUtils.showToast(activity, R.string.unable_to_install_system_files);",
        """            } catch (RuntimeException error) {
                android.util.Log.e("VexSetup", "Base filesystem installation failed", error);""")
replace(installer, "                isInstalling.set(false);", "                boolean complete = installed;\n                isInstalling.set(false);")
replace(installer, """                    if (!activity.isFinishing() && !activity.isDestroyed()) {
                        com.winlator.cmod.contents.WineDownloader.checkFirstLaunchWineSetup(activity);
                    }""", """                    MainActivity current = latestActivity.get();
                    if (current == null || current.isFinishing() || current.isDestroyed()) return;
                    if (complete) current.startOfflineSetup();
                    else new androidx.appcompat.app.AlertDialog.Builder(current)
                            .setMessage("Sistem dosyaları açılamadı. Boş alanı kontrol edip tekrar dene.")
                            .setPositiveButton("Tekrar dene", (d,w) -> installFromAssets(current))
                            .setNegativeButton("Kapat", (d,w) -> current.finish()).setCancelable(false).show();""")
replace(installer, "    public static boolean installIfNeeded(final MainActivity activity) {",
        """    private static java.lang.ref.WeakReference<MainActivity> latestActivity = new java.lang.ref.WeakReference<>(null);
    public static boolean installIfNeeded(final MainActivity activity) {
        latestActivity = new java.lang.ref.WeakReference<>(activity);""")
replace(manager, "    private Container createContainer(JSONObject data, ContentsManager contentsManager)",
        "    public Container createContainer(JSONObject data, ContentsManager contentsManager)")
replace(shortcuts, "                String[] names = new String[containers.size()];",
        """                if (containers.size() == 1) {
                    VexGameImporter.importFolder((MainActivity)requireActivity(), containers.get(0), uri,
                        () -> { if (isAdded() && getView() != null) loadShortcutsList(); });
                    return;
                }
                String[] names = new String[containers.size()];""")

for p in (repo / "native-overlay").rglob("*"):
    if p.is_file():
        dest = root / p.relative_to(repo / "native-overlay")
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dest)

# Refuse a build which silently dropped any of the required real engine paths.
required = {
    "app/src/main/cpp/CMakeLists.txt": ["add_subdirectory(zerofg)", "add_subdirectory(gladiorenderer)"],
    "app/src/main/cpp/zerofg/CMakeLists.txt": ["add_library(zerofg STATIC"],
    "app/src/main/cpp/winlator/renderer/egl.cpp": ["postFX.setConfig(config)", "frameGenOn"],
    "app/src/main/java/com/winlator/cmod/XServerDisplayActivity.java": ["WRAPPER_USE_BCN_CACHE", "BCN_TRANSCODE_TO_ASTC", "BCN_TRANSCODE_TO_ETC2", "ENABLE_BCN_COMPUTE"],
    "app/src/main/java/com/winlator/cmod/contentdialog/GraphicsEnhancementsDialog.java": ["UPSCALER_FSR", "Frame Generation (ZeroFG)"],
    "app/src/main/java/com/winlator/cmod/contents/PanvkReleaseManager.java": ["zenithblue-oss", "SHA-256"],
    "app/src/main/java/com/winlator/cmod/AdrenotoolsFragment.java": ["downloadAndImportPanvk"],
}
for rel, anchors in required.items():
    data = (root / rel).read_text(encoding="utf-8")
    if not all(anchor in data for anchor in anchors):
        raise RuntimeError("Missing native feature: " + rel)
for name in ("wrapper", "leegao_bcn", "leegao_bcn_legacy"):
    p = root / "app/src/main/assets/graphics_driver" / (name + ".tzst")
    if not p.is_file() or p.stat().st_size < 1024:
        raise RuntimeError("Missing graphics archive: " + str(p))
print("VEX native Mali source integrated; compile and device validation are separate.")

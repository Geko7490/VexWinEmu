#!/usr/bin/env python3
from pathlib import Path
import shutil
import sys

repo = Path(__file__).resolve().parents[1]
root = Path(sys.argv[1]).resolve()

def replace_once(path, old, new):
    p = root / path
    text = p.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise RuntimeError("Patch target missing or ambiguous: " + path + " [" + old[:50] + "]")
    p.write_text(text.replace(old, new, 1), encoding="utf-8")

main = "app/src/main/java/com/winlator/MainActivity.java"
replace_once(main, "    public void setOpenFileCallback(Callback<Uri> openFileCallback) {",
'''    public static final int VEX_IMPORT_FOLDER_REQUEST = 46;

    public void importGameFolder() {
        if (!RootFS.find(this).isValid()) {
            android.widget.Toast.makeText(this, R.string.vex_workspace_wait, android.widget.Toast.LENGTH_LONG).show();
            return;
        }
        Container container = workspaceContainer(new ContainerManager(this).getContainers());
        if (container == null) {
            createWorkspaceContainer();
            return;
        }
        Intent pick = new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE);
        pick.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);
        startActivityForResult(pick, VEX_IMPORT_FOLDER_REQUEST);
    }

    public void setOpenFileCallback(Callback<Uri> openFileCallback) {''')

replace_once(main, "        super.onActivityResult(requestCode, resultCode, data);",
'''        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == VEX_IMPORT_FOLDER_REQUEST && resultCode == Activity.RESULT_OK && data != null) {
            Container container = workspaceContainer(new ContainerManager(this).getContainers());
            if (container != null) VexGameImporter.importFolder(this, container, data.getData());
            return;
        }''')

workspace = "app/src/main/java/com/winlator/VexWorkspaceFragment.java"
replace_once(workspace, "        LinearLayout entryPoints = new LinearLayout(context);",
'''        Button importGame = button(R.string.vex_game_add, true);
        importGame.setOnClickListener(view -> activity().importGameFolder());
        add(content, importGame, 10);

        LinearLayout entryPoints = new LinearLayout(context);''')

build = "app/build.gradle"
replace_once(build, "versionCode 35", "versionCode 41")
replace_once(build, 'versionName "0.1.2-workspace"', 'versionName "0.4.1-mali"')
replace_once(build, "    implementation 'androidx.appcompat:appcompat:1.4.0'",
             "    implementation 'androidx.appcompat:appcompat:1.4.0'\n    implementation 'androidx.documentfile:documentfile:1.0.1'")

# Fix imported Winlator desktop shortcuts (including games already imported in V0.2).
shortcut = "app/src/main/java/com/winlator/container/Shortcut.java"
replace_once(shortcut,
    '            index = path.indexOf("start.exe ");',
    '''            String vexGamePath = com.winlator.VexShortcutPath.decodeExec(execArgs);
            if (vexGamePath != null) path = vexGamePath;
            index = path.indexOf("start.exe ");''')

# Never crash while resolving malformed third-party shortcut paths.
display = "app/src/main/java/com/winlator/XServerDisplayActivity.java"
replace_once(display,
    '        if (execPath != null) {\n            String execDir = FileUtils.getDirname(execPath);',
    '''        if (execPath != null &&
            Math.max(execPath.lastIndexOf('/'), execPath.lastIndexOf('\\\\')) < 0) {
            android.util.Log.e("VexWinRuntime", "Ignoring malformed Windows EXE path: " + execPath);
            execPath = null;
        }
        if (execPath != null) {
            String execDir = FileUtils.getDirname(execPath);''')


# One POCO X6 Pro performance profile for all Wine containers. Applies to
# both new and existing containers without touching game files or drive data.
manager = "app/src/main/java/com/winlator/container/ContainerManager.java"
replace_once(manager,
    "                            container.loadData(data);\n                            containers.add(container);",
    "                            container.loadData(data);\n" +
    "                            if (com.winlator.VexPocoProfile.apply(container)) container.saveData();\n" +
    "                            containers.add(container);")
replace_once(manager,
    "            container.loadData(data);\n\n            boolean isMainWineVersion",
    "            container.loadData(data);\n" +
    "            com.winlator.VexPocoProfile.apply(container);\n\n" +
    "            boolean isMainWineVersion")
replace_once(manager,
    "        dstContainer.setDesktopTheme(srcContainer.getDesktopTheme());\n        dstContainer.saveData();",
    "        dstContainer.setDesktopTheme(srcContainer.getDesktopTheme());\n" +
    "        com.winlator.VexPocoProfile.apply(dstContainer);\n        dstContainer.saveData();")

# Advanced container UI remains for diagnostics but the saved execution
# profile is fixed to the same device preset.
detail = "app/src/main/java/com/winlator/ContainerDetailFragment.java"
replace_once(detail,
    "                    container.setDesktopTheme(desktopTheme);\n                    container.saveData();",
    "                    container.setDesktopTheme(desktopTheme);\n" +
    "                    com.winlator.VexPocoProfile.apply(container);\n                    container.saveData();")

# No multi-profile wizard: create the first container with fixed settings
# automatically, so +Add Game takes the user straight to a ready launcher.
replace_once(main,
    "    public void createWorkspaceContainer() {\n        if (!workspaceRuntimeReady()) return;\n        showFragment(new ContainerDetailFragment());\n    }",
    '''    public void createWorkspaceContainer() {
        if (!workspaceRuntimeReady()) return;
        ContainerManager manager = new ContainerManager(this);
        Container existing = workspaceContainer(manager.getContainers());
        if (existing != null) {
            selectWorkspaceContainer(existing.id);
            showFragment(new VexWorkspaceFragment());
            return;
        }
        org.json.JSONObject config = new org.json.JSONObject();
        try { config.put("name", "POCO X6 Pro"); }
        catch (org.json.JSONException ignored) {}
        preloaderDialog.show(R.string.creating_container);
        manager.createContainerAsync(config, created -> {
            preloaderDialog.close();
            if (isFinishing() || isDestroyed()) return;
            if (created == null) {
                android.widget.Toast.makeText(this, "Wine container creation failed", android.widget.Toast.LENGTH_LONG).show();
                return;
            }
            selectWorkspaceContainer(created.id);
            showFragment(new VexWorkspaceFragment());
        });
    }''')

# Device-specific profile label replaces the previously generic details.
replace_once(workspace,
    '        containerPicker.setVisibility(containers.size() > 1 ? View.VISIBLE : View.GONE);',
    '        containerPicker.setVisibility(View.GONE);')
replace_once(workspace,
    '''        containerDetails.setText(getString(R.string.vex_workspace_meta,
            WineInfo.fromIdentifier(requireContext(), container.getWineVersion()).toString(), container.getScreenSize()));''',
    '''        containerDetails.setText("Tek profil • POCO X6 Pro / Mali-G615 • 960x540 • Vortek + DXVK • 30 FPS");''')

# Older shortcuts inherit the POCO defaults until their owner saves game settings.
settings = "app/src/main/java/com/winlator/contentdialog/ShortcutSettingsDialog.java"
replace_once(settings, "            shortcut.saveData();",
    '            shortcut.putExtra("vexUseGameSettings", "1");\n            shortcut.saveData();')
replace_once(display, "    @Override\n    public void onCreate(Bundle savedInstanceState) {",
    '    private boolean usePocoLaunchDefaults() {\n'
    '        return VexPocoProfile.isTargetDevice() && (shortcut == null || !"1".equals(shortcut.getExtra("vexUseGameSettings")));\n'
    '    }\n\n    @Override\n    public void onCreate(Bundle savedInstanceState) {')
replace_once(display,
    "            this.graphicsDriver = GraphicsDrivers.parseIdentifiers(graphicsDriver);",
    """            if (usePocoLaunchDefaults()) {
                graphicsDriver = VexPocoProfileSpec.GRAPHICS;
                graphicsDriverConfig = "";
                dxwrapper = VexPocoProfileSpec.DX_WRAPPER;
                dxwrapperConfig = VexPocoProfileSpec.DX_CONFIG;
                screenInfo = new ScreenInfo(VexPocoProfileSpec.SCREEN);
            }
            this.graphicsDriver = GraphicsDrivers.parseIdentifiers(graphicsDriver);""")
replace_once(display,
    '            if (shortcut != null) envVars.putAll(shortcut.getExtra("envVars"));',
    """            if (shortcut != null) {
                if (VexPocoProfile.isTargetDevice()) {
                    envVars.putAll(VexPocoProfileSpec.mergeEnv(shortcut.getExtra("envVars")));
                } else envVars.putAll(shortcut.getExtra("envVars"));
            }""")
replace_once(display,
    '            guestProgramLauncherComponent.setBox64Preset(shortcut != null ? shortcut.getExtra("box64Preset", container.getBox64Preset()) : container.getBox64Preset());',
    """            guestProgramLauncherComponent.setBox64Preset(usePocoLaunchDefaults()
                ? VexPocoProfileSpec.BOX64
                : (shortcut != null ? shortcut.getExtra("box64Preset", container.getBox64Preset()) : container.getBox64Preset()));""")

# Use persistent per-container cache instead of temporary directories.
# Android sustained performance is a hint, not a forced clock or root tweak.
replace_once(display,
    "        guestProgramLauncherComponent.setEnvVars(envVars);",
    """        if (container != null && VexPocoProfile.isTargetDevice()) {
            File cache = new File(rootPath + RootFS.USER_CACHE_PATH, "vex-mali");
            if (cache.isDirectory() || cache.mkdirs()) {
                envVars.put("MESA_SHADER_CACHE_DIR", cache.getAbsolutePath());
                envVars.put("XDG_CACHE_HOME", rootPath + RootFS.USER_CACHE_PATH);
            }
        }
        guestProgramLauncherComponent.setEnvVars(envVars);""")
replace_once(display,
    "        super.onResume();",
    """        super.onResume();
        if (VexPocoProfile.isTargetDevice() && android.os.Build.VERSION.SDK_INT >= 24) {
            android.os.PowerManager power = (android.os.PowerManager)getSystemService(POWER_SERVICE);
            if (power != null && power.isSustainedPerformanceModeSupported()) {
                getWindow().setSustainedPerformanceMode(true);
            }
        }""")
replace_once(display,
    "        super.onPause();",
    """        super.onPause();
        if (VexPocoProfile.isTargetDevice() && android.os.Build.VERSION.SDK_INT >= 24) {
            android.os.PowerManager power = (android.os.PowerManager)getSystemService(POWER_SERVICE);
            if (power != null && power.isSustainedPerformanceModeSupported()) {
                getWindow().setSustainedPerformanceMode(false);
            }
        }""")

# Share the session statistics code with the native build so both APKs report
# averages and frame times in the same units.
benchmark = repo / "native-overlay/app/src/main/java/com/winlator/cmod/VexBenchmark.java"
(root / "app/src/main/java/com/winlator/VexBenchmark.java").write_text(
    benchmark.read_text().replace("package com.winlator.cmod;", "package com.winlator;"))
replace_once(workspace, "    private ExecutorService loader;", """    @Override
    public void onCreateOptionsMenu(android.view.Menu menu, android.view.MenuInflater inflater) {
        super.onCreateOptionsMenu(menu, inflater);
        VexBenchmark.menu(this, menu);
    }
    private ExecutorService loader;""")
replace_once(workspace, "        loader = Executors.newSingleThreadExecutor();",
    "        setHasOptionsMenu(true);\n        loader = Executors.newSingleThreadExecutor();")
replace_once(display, "    private Shortcut shortcut;", "    private Shortcut shortcut;\n    private VexBenchmark vexBenchmark;")
replace_once(display, "            String graphicsDriver = container.getGraphicsDriver();", """            if (shortcut != null && getSharedPreferences("vex_benchmark", 0).getBoolean("enabled", false))
                vexBenchmark = new VexBenchmark(shortcut.name);
            String graphicsDriver = container.getGraphicsDriver();""")
replace_once(display, "container.getHUDMode() != FrameRating.Mode.DISABLED.ordinal())",
    "(vexBenchmark != null || container.getHUDMode() != FrameRating.Mode.DISABLED.ordinal()))")
replace_once(display, "                if (window.id == frameRatingWindowId) frameRating.update();", """                if (window.id == frameRatingWindowId) {
                    if (vexBenchmark != null) vexBenchmark.frame(System.nanoTime());
                    frameRating.update();
                }""")
for hook, statement in [("super.onResume();", "vexBenchmark.foreground(true);"),
                        ("super.onPause();", "vexBenchmark.foreground(false);"),
                        ("private void exit() {", "vexBenchmark.save(this);"),
                        ("protected void onDestroy() {", "vexBenchmark.save(this);")]:
    replace_once(display, hook, hook + "\n        if (vexBenchmark != null) " + statement)

for p in (repo / "overlay").rglob("*"):
    if p.is_file():
        dst = root / p.relative_to(repo / "overlay")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dst)
print("VEX game library installed")

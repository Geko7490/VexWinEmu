# VEX Win Emulator for POCO X6 Pro

**Uygulama Ekle → Klasör Seç → EXE Seç → Kütüphaneye Ekle → Oyna**

Android PC-game launcher built on Winlator 11.2 (Wine/Box64) and the original VEX Win workspace. Open the Android Storage Access Framework folder picker, select a Windows game folder and its main EXE. The entire selected folder is copied into the Wine `C:\VexGames` directory, and a `.desktop` launcher is added to the game library. Selecting the game launches Winlator's existing XServerDisplayActivity/Wine execution path, not a simulated UI.

**Limitations:** Import needs free space for a second copy of the game. Some Windows games require launchers, DRM, specific DirectX components or GPUs and may fail. Game performance, especially GTA IV on Mali GPUs, is **not verified**. Create a Winlator container before adding games. The package ID remains `com.winlator` because of upstream bundled native runtime assumptions; back up any existing installation before installing this debug APK.

## V0.2.1 crash fix

Previous V0.2 builds incorrectly stripped `\\` characters from game shortcut paths via Winlator's desktop Exec decoder, so launching a game could crash with `StringIndexOutOfBoundsException` in `FileUtils.getDirname`. V0.2.1 supplies a dedicated, tested decoder for VEX shortcuts, including shortcuts created by older versions; **do not re-import your game** after updating. Invalid paths are rejected at launch rather than crashing the UI.

## POCO X6 Pro-only profile

This build is specifically configured for the **POCO X6 Pro (Dimensity 8300 Ultra, Mali-G615 MC6, 12 GB RAM)**. It uses one fixed performance profile for every container (not a collection of device presets):

| Setting | Value |
|---|---|
| Game resolution | 960 × 540 |
| Vulkan backend | Vortek |
| OpenGL backend | Gladio |
| D3D9-11 | DXVK, 30 FPS cap |
| Box64 | INTERMEDIATE |
| CPU affinity | All 8 logical cores (0–7); Android scheduler determines little/big core placement |
| Shader cache | 1024 MB, persistent per-container Mesa cache directory |
| Wine | WINEESYNC=1; WINEDEBUG=-all |

A single `POCO X6 Pro` container is created on first use, and existing containers are automatically migrated **without deleting game folders, Wine prefixes, saves, or desktop shortcuts**. Technical advanced settings remain in the Winlator menus for diagnostics, but launching/creating containers enforces the same one profile. The default Vulkan/OpenGL drivers already support Mali in upstream Winlator; this is a preset and integration update, not a replacement GPU driver or proven FPS improvement. **Actual FPS and stability require a POCO X6 Pro device test.** This build intentionally does not expose extra device profiles.

## Native Mali 0.5.1 and Vortek 0.4.1

See [NATIVE_MALI.md](NATIVE_MALI.md) and the [native APK workflow](https://github.com/Geko7490/VexWinEmu/actions/workflows/mali-native.yml). The new build integrates the pinned Mali+ Bionic source, BCn layer, ZeroFG, FSR and PanVK manager with the VEX full-folder importer. The legacy Vortek build below stays separate. Both APKs passed CI packaging and signature verification. On-device performance is unmeasured. [Native Mali 0.5.1 APK archive](https://github.com/Geko7490/VexWinEmu/actions/runs/46653738320/artifacts/15491962070) · [Vortek 0.4.1 APK archive](https://github.com/Geko7490/VexWinEmu/actions/runs/46654627319/artifacts/15492377329). In Vortek 0.4.1, saving the shortcut settings opts that game into its own graphics, resolution and Box64 choices. The performance measurement entry records two play sessions for comparison. See the native notes for migration of imported games and saves.

## V0.4.0: six-pass Mali tuning

- Fixed 30 FPS DXVK cap for D3D9/10/11; this does not guarantee 30 FPS.
- Intermediate Box64 preset, based on [Winlator Mali's recommended starting settings](https://github.com/GunaCharanTeja/WinlatorMali), trades aggressive dynarec settings for compatibility; actual performance needs comparison.
- Existing shortcut overrides can no longer bypass the fixed graphics, resolution, DXVK or Box64 profile on POCO X6 Pro.
- Retain unrelated game environment variables; remove Turnip/Zink flags from the Mali profile. Persist Mesa shader cache across sessions; DXVK's existing state cache is unchanged.
- Request Android sustained performance mode during gameplay only if the device supports it.
- Add tests and CI for the new profile. Device FPS and stability are not verified.

**Native port limitation:** [Winlator Mali+](https://github.com/adesyaefull/WinlatorMaliPlus) uses a different Bionic/EGL and Vulkan wrapper stack. The current project retains Vortek/Gladio (Vortek already performs format emulation and texture decoding). Its BCn→ASTC/ETC2 persistent texture-cache implementation, ZeroFG, FSR and PanVK were not ported; they require a compatible native renderer/driver integration and device validation. The Mesa shader cache is not a BCn texture cache. No unsupported wrapper flags or foreign binaries were added.

## V0.3.1 frame-time stability fix (history)

V0.3.0 incorrectly pinned Wine/Box64 workloads to only CPUs 4–7. That left four cores unused within the game process and could increase contention between Wine and game threads, producing uneven frame times. V0.3.1 lets the process use **all eight cores**, with big/little placement handled by the Android scheduler. The fixed single profile is retained; the profile ID is updated so existing containers migrate on load without rewriting Wine prefixes or game files.

This is a targeted scheduling fix, **not a measured FPS gain**. On the Mali-G615, Vortek/DXVK graphics translation and shader compilation may still dominate stutter. Test multiple minutes of gameplay at 960×540 before comparing FPS and temperature.

## APK build

Build via [GitHub Actions](https://github.com/Geko7490/VexWinEmu/actions/workflows/android-runtime.yml). Artifacts are generated only if the build succeeds. To build locally (Android SDK/NDK, JDK 17 required):

    bash scripts/prepare-runtime.sh
    cd work/winlator
    bash gradlew :app:assembleDebug

## Source layout

- `patches/vex-runtime.patch`: old workspace and touch-mode patch against pinned Winlator app revision `a030f552f452158a2db64fdb32b490fa19c0b48d`.
- `overlay/app/src/main/java/com/winlator/VexGameImporter.java`: SAF scan, full-game folder copy, shortcut generation.
- `scripts/install-game-library.py`: inserts V0.2 UI into patched Winlator sources.
- `scripts/prepare-runtime.sh`: restores pinned upstream and overlays.

See [THIRD_PARTY.md](THIRD_PARTY.md) and `LICENSE` for upstream licenses and components.

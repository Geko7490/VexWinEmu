# VEX WinEmu V0.5 Native Mali (experimental)

This second build uses the complete [Winlator Mali+ source at acff21f](https://github.com/adesyaefull/WinlatorMaliPlus/tree/acff21f20794e085ce3d0f3f27876650e9c01677), rather than copying incompatible native binaries into Vortek. It includes the native renderer, wrapper and BCn archives, ZeroFG static C++ build and shaders, FSR postprocessing, and PanVK download/import manager. Upstream credits and license remain intact; the upstream dependency licenses apply. The existing V0.4 Vortek build is not replaced.

- VEX folder import: Shortcuts > Add game > folder > choose container > main EXE. The whole folder is copied to Wine C:\\VexGames and registered with the upstream shortcut library.
- POCO X6 Pro new container defaults: 960x540, Wrapper, BCn enabled with persistent cache, FSR, 30 FPS cap. ZeroFG is available in the in-game Graphics Enhancements menu; enable only if real frame rate is sufficiently stable. Generated frames are not actual game simulation frames.
- BCn current layer auto-selects formats; legacy layer supports explicitly selecting ASTC or ETC2 in graphics configuration. Both layer archives are built into the APK.
- PanVK: Adrenotools GPU Drivers > browse PanVK releases. Select a compatible POCO X6 Pro package and explicitly choose it in graphics settings. System driver remains the default; experimental drivers can crash or perform worse. No root required by the application UI; actual kernel support varies.
- Package ID is the original standard Mali+ ID com.winlator.mali.plus to preserve native path assumptions. It can coexist with old VEX (com.winlator), but conflicts with an existing Mali+ install using a different signing key. No automatic migration of old Wine prefixes/saves: export or retain the old app and reimport game folders. Do not uninstall either app before backups.
- Source is pinned; upstream Gradle downloads imagefs from its release URL, which is not independently hash-pinned here. Review dependency provenance and corresponding-source obligations before distribution.
- Build: `bash scripts/prepare-mali-native.sh` then `cd work/winlator-mali && bash gradlew :app:assembleStandardDebug`. CI runs archive and ELF checks. These checks do not prove FPS or on-device graphics compatibility.
## POCO build 0.5.1

On POCO X6 Pro, new containers allow both guest architectures to run on all available CPU cores. Box64 starts at Intermediate when selected. Individual shortcuts can select their emulator, driver and graphics options. The DXVK limit is 30 FPS. ZeroFG starts off.

The shortcut library menu includes **Performans ölçümü**. Enable it, launch a game and exit to the library to see the last two sessions, including average guest FPS, the 99th percentile frame time and average FPS after minute 15. Start both runs in the same scene. The Android runtime cannot measure frames that a guest never presents.

For a side-by-side transfer from a legacy debug APK, keep both apps installed and close their game sessions. Create a native container first. On a PC with Python 3 and an authorized Android platform-tools connection, run `python scripts/migrate-poco-library.py --source 1 --target 1` with the desired container numbers. This copies imported games, desktop shortcuts, and regular files in the Wine user's Documents, Saved Games and AppData directories. Existing target files are kept. Shared directory links and registry-only saves require game-specific handling. The source container stays available for rollback.

[Verified native APK build](https://github.com/Geko7490/VexWinEmu/actions/runs/46653738320). Physical POCO testing is pending.

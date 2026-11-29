import com.winlator.VexPocoProfileSpec;
public final class VexPocoProfileSpecTest {
    public static void main(String[] args) {
        check("960x540".equals(VexPocoProfileSpec.SCREEN), "resolution");
        check("vortek,gladio".equals(VexPocoProfileSpec.GRAPHICS), "Mali driver");
        check("dxvk".equals(VexPocoProfileSpec.DX_WRAPPER), "DX backend");
        check("INTERMEDIATE".equals(VexPocoProfileSpec.BOX64), "Box64");
        check("0,1,2,3,4,5,6,7".equals(VexPocoProfileSpec.cpuAffinity(8)), "all CPU cores for smooth scheduling");
        check("0,1,2,3".equals(VexPocoProfileSpec.cpuAffinity(4)), "4-core safety fallback");
        check("".equals(VexPocoProfileSpec.cpuAffinity(0)), "invalid core count");
        check(VexPocoProfileSpec.ENV.contains("MESA_SHADER_CACHE_MAX_SIZE=1024MB"), "shader cache");
        check(!VexPocoProfileSpec.ENV.contains("TU_DEBUG"), "no Adreno flags");
        check("framerate=30|".equals(VexPocoProfileSpec.DX_CONFIG), "DXVK primary config separator and cap");
        check(VexPocoProfileSpec.FPS_CAP == 30, "30 FPS");
        String env = VexPocoProfileSpec.mergeEnv("CUSTOM_GAME=1 TU_DEBUG=noconform ZINK_DEBUG=compact WINEESYNC=0  BROKEN");
        check(env.contains("CUSTOM_GAME=1"), "retain game flags");
        check(!env.contains("TU_DEBUG") && !env.contains("ZINK_DEBUG"), "remove unrelated backend flags");
        check(env.contains("WINEESYNC=1") && !env.contains("WINEESYNC=0"), "enforce fixed policy");
        check(!env.contains("BROKEN"), "ignore malformed entries");
        check(env.equals(VexPocoProfileSpec.mergeEnv(env)), "migration idempotent");
        check(VexPocoProfileSpec.ENV.equals(VexPocoProfileSpec.mergeEnv(null)), "null environment");
        System.out.println("POCO X6 Pro single profile tests passed (17 assertions)");
    }
    private static void check(boolean pass, String what) {
        if (!pass) throw new AssertionError(what);
    }
}

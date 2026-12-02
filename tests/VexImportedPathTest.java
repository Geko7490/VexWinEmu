import com.winlator.cmod.VexImportedPath;

public class VexImportedPathTest {
    public static void main(String[] args) {
        for (String exe : new String[]{"C:\\VexGames\\Şehir Oyunu\\bin32\\Oyun.exe",
                "C:\\VexGames\\wine cellar\\bin64\\Çalıştır.EXE", "C:\\VexGames\\a\\b.exe"}) {
            for (String slash : new String[]{"\\\\", "\\\\\\\\"}) {
                String exec = "wine " + exe.replace("\\", slash).replace(" ", "\\ ");
                if (!exe.equals(VexImportedPath.decode(exec))) throw new AssertionError(exec);
            }
        }
        for (String other : new String[]{null, "", "wine D:\\\\Game.exe", "wine C:\\\\VexGames\\\\x.txt"}) {
            if (VexImportedPath.decode(other) != null) throw new AssertionError(other);
        }
    }
}

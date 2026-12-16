using System;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Security.Cryptography;
using System.Windows.Forms;
using System.Runtime.InteropServices;

[assembly: AssemblyTitle("MathMine Setup")]
[assembly: AssemblyProduct("MathMine")]
[assembly: AssemblyVersion("1.0.0.0")]

public static class Setup {
    public static string Install(string home, string desktop) {
        string versions = Path.Combine(home, "versions");
        Directory.CreateDirectory(versions);
        string folder;
        using (Stream payload = typeof(Setup).Assembly.GetManifestResourceStream("MathMine.zip")) {
            using (SHA256 sha = SHA256.Create()) {
                folder = Path.Combine(versions, BitConverter.ToString(sha.ComputeHash(payload), 0, 10).Replace("-", ""));
            }
            payload.Position = 0;
            // Stage a complete build before pointing the shortcut at it.
            if (!Directory.Exists(folder)) {
                string stage = Path.Combine(versions, Guid.NewGuid().ToString("N"));
                using (var zip = new ZipArchive(payload, ZipArchiveMode.Read)) {
                    zip.ExtractToDirectory(stage);
                }
                Directory.Move(stage, folder);
            }
        }
        string runtime = Path.Combine(folder, "pythonw.exe");
        string launcher = Path.Combine(folder, "launcher.pyw");
        if (!File.Exists(runtime) || !File.Exists(launcher))
            throw new IOException("The installed copy is incomplete. Rename " + folder + " and run setup again.");

        string link = Path.Combine(desktop, "MathMine.lnk");
        dynamic shell = Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell", true));
        dynamic shortcut = shell.CreateShortcut(link);
        if (File.Exists(link) && !((string)shortcut.TargetPath).StartsWith(versions + "\\", StringComparison.OrdinalIgnoreCase)) {
            throw new IOException("There is already a different MathMine shortcut. Rename it and run setup again.");
        }
        shortcut.TargetPath = runtime;
        shortcut.Arguments = "-B \"" + launcher + "\"";
        shortcut.WorkingDirectory = folder;
        shortcut.IconLocation = Path.Combine(folder, "MathMine.ico") + ",0";
        shortcut.Description = "MathMine - The Lantern Crossing";
        shortcut.Save();
        Marshal.FinalReleaseComObject(shortcut);
        Marshal.FinalReleaseComObject(shell);
        if (!File.Exists(link)) throw new IOException("Desktop shortcut creation failed.");
        return folder;
    }

    [STAThread]
    public static int Main() {
        Application.EnableVisualStyles();
        const string title = "MathMine Setup";
        try {
            if (!Environment.Is64BitOperatingSystem)
                throw new PlatformNotSupportedException("MathMine needs 64-bit Windows.");
            string home = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "MathMine");
            string desktop = Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory);
            if (String.IsNullOrEmpty(desktop) || !Directory.Exists(desktop))
                throw new IOException("Windows could not locate your Desktop folder.");
            if (MessageBox.Show("Install MathMine for " + Environment.UserName +
                " and add a desktop icon?\n\nExisting progress will be kept.", title,
                MessageBoxButtons.OKCancel, MessageBoxIcon.Question) != DialogResult.OK) return 0;
            Install(home, desktop);
            MessageBox.Show("MathMine is ready!\n\nDouble-click MathMine on your desktop to play.",
                            title, MessageBoxButtons.OK, MessageBoxIcon.Information);
            return 0;
        } catch (Exception error) {
            MessageBox.Show(error.Message, title, MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        }
    }
}

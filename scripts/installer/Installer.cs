using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Web.Script.Serialization;
using System.Windows.Forms;

internal sealed class Installer {
    static readonly StringComparer Names = StringComparer.OrdinalIgnoreCase;
    const string Owner = "studio.orbit.agentpet|per-user|1";
    const string Marker = ".orbit-managed";
    const string Inventory = "SHA256SUMS.txt";
    const string Maintenance = "Uninstall.exe";
    static readonly Assembly Self = Assembly.GetExecutingAssembly();
    internal readonly string Target, Programs, Lab;
    internal readonly bool Removing;
    internal string Executable { get { return Path.Combine(Target, "Orbit.exe"); } }
    internal string Uninstaller { get { return Path.Combine(Target, Maintenance); } }
    readonly string log;

    Installer(bool removing, string lab) {
        Removing = removing;
        Lab = lab;
        string local;
        if (Lab != null) {
            if (!Path.IsPathRooted(Lab) || !Directory.Exists(Lab) ||
                File.ReadAllText(Path.Combine(Lab, ".orbit-qa")) != "Orbit installer test")
                throw new InvalidDataException("未找到隔离测试目录。");
            local = Path.Combine(Lab, "Local");
            Programs = Path.Combine(Lab, "Start");
        } else {
            local = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
            Programs = Environment.GetFolderPath(Environment.SpecialFolder.Programs);
        }
        Check(Path.IsPathRooted(local) && Path.IsPathRooted(Programs), "无法定位当前用户的程序目录。");
        Target = Path.Combine(local, "Programs", "Orbit");
        log = Path.Combine(Lab ?? local, "Orbit-Setup.log");
    }

    [STAThread]
    static int Main(string[] args) {
        bool quiet = args.Contains("--silent");
        try {
            if (args.Except(new string[]{"--silent","--uninstall","--test"}).Any()) return 2;
            string lab = args.Contains("--test") ? Environment.GetEnvironmentVariable("ORBIT_SETUP_TEST_ROOT") : null;
            if (args.Contains("--test") && (!quiet || String.IsNullOrWhiteSpace(lab))) return 2;
            if (!args.Contains("--test") && !String.IsNullOrEmpty(Environment.GetEnvironmentVariable("ORBIT_SETUP_TEST_ROOT"))) return 2;
#if REMOVE
            var app = new Installer(true, lab);
#else
            var app = new Installer(args.Contains("--uninstall"), lab);
#endif
            // Explorer can use the installation folder as the current working
            // directory. A working directory handle blocks renaming it.
            Environment.CurrentDirectory = lab ?? Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
            if (quiet) return app.Run(delegate(string status,int percent) {});
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            using (var view = new SetupWindow(app)) {
                Application.Run(view);
                return view.Result;
            }
        } catch (Exception e) {
            if (!quiet) MessageBox.Show(e.Message, "Orbit", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            return 1;
        }
    }

    internal string Error { get; private set; }
    internal int Run(Action<string,int> status) {
        try {
            // One transaction at a time for a particular installation.
            var key = Encoding.UTF8.GetBytes(Target.ToUpperInvariant());
            string name;
            using (var stream = new MemoryStream(key)) name = @"Local\Orbit-Setup-" + Hash(stream);
            using (var gate = new Mutex(false,name)) {
                bool owned = false;
                try {
                    try { owned = gate.WaitOne(0); } catch (AbandonedMutexException) { owned = true; }
                    Check(owned, "Orbit 正在安装或卸载，请稍后再试。");
                    Change(status);
                } finally { if (owned) gate.ReleaseMutex(); }
            }
            status(Removing ? "已卸载" : "已安装", 100);
            Log("OK");
            return 0;
        } catch (Exception e) {
            Error = e.Message;
            Log("ERROR " + Error);
            return 1;
        }
    }

    void Log(string text) {
        try {
            File.AppendAllText(log, DateTime.Now.ToString("s") + " " + Build.Version +
                (Removing ? " remove " : " install ") + text + Environment.NewLine);
        } catch (IOException) {} catch (UnauthorizedAccessException) {}
    }

    static void Check(bool ok, string reason) {
        if (!ok) throw new InvalidDataException(reason);
    }

    static string Hash(Stream stream) {
        using (var sha = SHA256.Create())
            return BitConverter.ToString(sha.ComputeHash(stream)).Replace("-","").ToLowerInvariant();
    }

    static string Digest(string path) {
        using (var input = File.OpenRead(path)) return Hash(input);
    }

    static string Under(string folder, string name) {
        Check(name.Length > 0 && !name.Contains("\\") &&
            !name.Split('/').Any(part => part.Length == 0 || part.EndsWith(".") || part.EndsWith(" ") ||
            part.IndexOfAny(Path.GetInvalidFileNameChars()) >= 0), "包内文件路径不合法。");
        string file = Path.GetFullPath(Path.Combine(folder,name));
        Check(file.StartsWith(folder + Path.DirectorySeparatorChar, StringComparison.OrdinalIgnoreCase),
            "文件路径超出安装目录。");
        return file;
    }

    static Dictionary<string,string> Contents(string folder) {
        var files = new Dictionary<string,string>(Names);
        foreach (string line in File.ReadLines(Path.Combine(folder, Inventory), Encoding.UTF8)) {
            var match = Regex.Match(line, @"^([a-f0-9]{64})  (.+)$");
            Check(match.Success, "文件清单格式错误。");
            files.Add(Under(folder,match.Groups[2].Value),match.Groups[1].Value);
        }
        foreach (var file in new string[]{"Orbit.exe","resources/app/package.json","versions.json","plugin/install.ps1"})
            Check(files.ContainsKey(Under(folder,file)), "缺少必要文件：" + file);
        return files;
    }

    // Directory.GetFiles(..., AllDirectories) could follow a junction. Inspect
    // the directory itself and every child before descending.
    static IEnumerable<string> ListTree(string root) {
        Check((File.GetAttributes(root) & FileAttributes.ReparsePoint) == 0, "程序目录包含链接，请先移出链接。");
        foreach (string child in Directory.EnumerateFileSystemEntries(root)) {
            var attributes = File.GetAttributes(child);
            Check((attributes & FileAttributes.ReparsePoint) == 0, "程序目录包含链接：" + child);
            if ((attributes & FileAttributes.Directory) == 0) yield return child;
            else foreach (string item in ListTree(child)) yield return item;
        }
    }

    void VerifyOld() {
        var old = ListTree(Target).ToList();
        string marker = Path.Combine(Target,Marker), inventory = Path.Combine(Target,Inventory);
        string[] identity = File.Exists(marker) ? File.ReadAllText(marker).Split('|') : new string[0];
        Check(File.Exists(inventory) && identity.Length == 5 &&
            String.Join("|",identity.Take(3)) == Owner && identity[3] == Digest(inventory) &&
            Regex.IsMatch(identity[4],@"^[a-f0-9]{64}$"),
            "此目录不是可维护的 Orbit 安装，或清单已变更。请先将它移到其他位置。");
        var allowed = Contents(Target);
        allowed.Add(marker, null);
        allowed.Add(inventory, null);
        allowed.Add(Uninstaller,identity[4]);
        foreach (string item in old) {
            string hash;
            Check(allowed.TryGetValue(item,out hash), "请先移走自行添加的文件：" + item);
            if (hash != null) Check(hash == Digest(item), "已修改的文件请先另存并还原：" + item);
        }
        CheckClosed();
    }

    void CheckClosed() {
        foreach (var process in Process.GetProcessesByName("Orbit")) {
            using (process) {
                string file;
                try { file = process.MainModule.FileName; }
                catch (InvalidOperationException) { continue; }
                catch (System.ComponentModel.Win32Exception) { continue; }
                Check(!Names.Equals(file, Executable), "请先退出 Orbit，若由 dsh 启动，请先关闭对应的 dsh 宿主。");
            }
        }
    }

    void Expand(string stage, Action<string,int> status) {
        status("核对安装包", 4);
        using (var payload = Self.GetManifestResourceStream("Orbit.zip")) {
            Check(payload != null && payload.CanSeek && Hash(payload) == Build.Digest, "安装包校验失败，请重新获取完整安装包。");
            payload.Position = 0;
            using (var archive = new ZipArchive(payload, ZipArchiveMode.Read)) {
                var files = new HashSet<string>(Names);
                long total = archive.Entries.Sum(s => s.Length), count = 0;
                foreach (var entry in archive.Entries) {
                    Check(entry.FullName.StartsWith("Orbit/",StringComparison.Ordinal), "安装包顶层目录有误。");
                    string dest = Under(stage, entry.FullName.Substring(6));
                    Check(files.Add(dest), "安装包文件重名。");
                    Directory.CreateDirectory(Path.GetDirectoryName(dest));
                    using (var src = entry.Open())
                    using (var output = new FileStream(dest,FileMode.CreateNew,FileAccess.Write,FileShare.None)) {
                        byte[] buf = new byte[131072];
                        int length;
                        while ((length = src.Read(buf,0,buf.Length)) != 0) {
                            output.Write(buf,0,length);
                            count += length;
                            status("展开桌面程序", 10 + (int)(count * 57 / total));
                        }
                    }
                }
                var list = Contents(stage);
                int index = 0;
                foreach (var pair in list) {
                    status("核验程序和角色", 67 + ++index * 23 / list.Count);
                    Check(files.Remove(pair.Key) && Digest(pair.Key) == pair.Value, "文件校验失败：" + Path.GetFileName(pair.Key));
                }
                string inventory = Path.Combine(stage, Inventory);
                Check(files.Count == 1 && files.Contains(inventory), "安装包中包含清单外的文件。");
                var info = new JavaScriptSerializer().Deserialize<Dictionary<string,object>>(
                    File.ReadAllText(Path.Combine(stage,"versions.json")));
                Check((string)info["orbit"] == Build.Version && (string)info["platform"] == "win32-x64", "版本或平台不匹配。");
            }
        }
        string maintenance = Path.Combine(stage,Maintenance);
        using (var file = new FileStream(maintenance,FileMode.CreateNew))
        using (var tool = Self.GetManifestResourceStream("Orbit.Maintenance")) tool.CopyTo(file);
        File.WriteAllText(Path.Combine(stage, Marker), Owner + "|" + Digest(Path.Combine(stage,Inventory)) + "|" + Digest(maintenance));
    }

    // Only delete a sibling created in this transaction. Never recursively
    // delete the public installation directory or a user-specified path.
    void Discard(string dir) {
        if (!Directory.Exists(dir)) return;
        Check(Names.Equals(Path.GetDirectoryName(Target),Path.GetDirectoryName(Path.GetFullPath(dir)))
              && Regex.IsMatch(Path.GetFileName(dir), @"^\.Orbit-[0-9a-f]{32}$"), "保留了未知目录：" + dir);
        var files = ListTree(dir).ToList();
        foreach (string path in files) File.Delete(path);
        foreach (string path in Directory.GetDirectories(dir,"*",SearchOption.AllDirectories).OrderByDescending(x=>x.Length))
            Directory.Delete(path);
        Directory.Delete(dir);
    }

    void Change(Action<string,int> status) {
        string parent = Path.GetDirectoryName(Target);
        bool installed = Directory.Exists(Target);
        if (Removing && !installed) return;
        status("检查已有安装", 1);
        if (installed) VerifyOld();
        Directory.CreateDirectory(parent);
        var shell = new Integration(this);
        string stage = Path.Combine(parent,".Orbit-" + Guid.NewGuid().ToString("N"));
        string backup = Path.Combine(parent,".Orbit-" + Guid.NewGuid().ToString("N"));
        bool updated = false, backed = false;
        try {
            if (!Removing) {
                Directory.CreateDirectory(stage);
                Expand(stage, status);
            }
            status(Removing ? "正在卸载" : "更新开始菜单", 94);
            if (installed) {
                CheckClosed();
                Directory.Move(Target, backup);
                backed = true;
            }
            if (!Removing) {
                Directory.Move(stage, Target);
                updated = true;
            }
            shell.Apply();
        } catch {
            if (updated) Directory.Move(Target, stage);
            if (backed) Directory.Move(backup, Target);
            shell.Restore();
            throw;
        } finally {
            Discard(stage);
        }
        // A running PE cannot be deleted on Windows, but it can be renamed.
        // Leave only this small executable under a unique temp name, outside
        // the installed programs tree. Do not launch a shell with user paths.
        try {
            if (Names.Equals(Self.Location, Uninstaller)) {
                var image = Path.Combine(backup,Maintenance);
                var cache = Path.Combine(Lab ?? Path.GetTempPath(), "Orbit-Remove-" + Guid.NewGuid().ToString("N") + ".tmp");
                File.Move(image, cache);
            }
        } catch (IOException e) { Log("卸载程序仍被占用：" + e.Message); }
        catch (UnauthorizedAccessException e) { Log("卸载程序仍被占用：" + e.Message); }
        // Swap is committed; a scanner might still have old files open.
        try { Discard(backup); }
        catch (IOException e) { Log("保留旧文件 " + backup + ": " + e.Message); }
        catch (UnauthorizedAccessException e) { Log("保留旧文件 " + backup + ": " + e.Message); }
    }
}

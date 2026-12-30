using System;
using System.IO;
using System.Collections.Generic;
using System.Web.Script.Serialization;
using Microsoft.Win32;

internal sealed class Integration {
    const string Key = @"Software\Microsoft\Windows\CurrentVersion\Uninstall\studio.orbit.agentpet";
    readonly Installer app;
    readonly string link;
    readonly byte[] previousLink;
    readonly Dictionary<string,object> previousValues;
    bool changed;

    internal Integration(Installer setup) {
        app = setup;
        link = Path.Combine(app.Programs,"Orbit 桌面伙伴.lnk");
        previousValues = Read();
        if (previousValues != null && (!previousValues.ContainsKey("InstallLocation") ||
            !String.Equals(previousValues["InstallLocation"] as string,app.Target,StringComparison.OrdinalIgnoreCase)))
            throw new InvalidDataException("已存在指向其他目录的 Orbit 安装记录。");
        if (File.Exists(link)) {
            if ((File.GetAttributes(link) & FileAttributes.ReparsePoint) != 0 ||
                !String.Equals((string)Shortcut().TargetPath, app.Executable, StringComparison.OrdinalIgnoreCase))
                throw new InvalidDataException("已有同名快捷方式，请先另外保存：" + link);
            previousLink = File.ReadAllBytes(link);
        }
    }

    dynamic Shortcut() {
        dynamic shell = Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell",true));
        return shell.CreateShortcut(link);
    }

    Dictionary<string,object> Read() {
        if (app.Lab != null) {
            string path = Path.Combine(app.Lab,"uninstall.json");
            return File.Exists(path) ? new JavaScriptSerializer().Deserialize<Dictionary<string,object>>(File.ReadAllText(path)) : null;
        }
        using (var key = Registry.CurrentUser.OpenSubKey(Key)) {
            if (key == null) return null;
            var values = new Dictionary<string,object>();
            foreach (string name in key.GetValueNames()) values.Add(name,key.GetValue(name));
            return values;
        }
    }

    void Write(Dictionary<string,object> values) {
        // QA creates a real isolated .lnk but redirects the registry to JSON.
        if (app.Lab != null) {
            string path = Path.Combine(app.Lab,"uninstall.json");
            if (values == null) File.Delete(path);
            else File.WriteAllText(path,new JavaScriptSerializer().Serialize(values));
            return;
        }
        if (values == null) { Registry.CurrentUser.DeleteSubKey(Key,false); return; }
        using (var key = Registry.CurrentUser.CreateSubKey(Key)) {
            foreach (string name in key.GetValueNames()) if (!values.ContainsKey(name)) key.DeleteValue(name);
            foreach (var entry in values) key.SetValue(entry.Key,entry.Value);
        }
    }

    internal void Apply() {
        changed = true;
        if (app.Removing) {
            File.Delete(link);
            Write(null);
            return;
        }
        Directory.CreateDirectory(app.Programs);
        if (previousLink != null) File.Delete(link);
        dynamic item = Shortcut();
        item.TargetPath = app.Executable;
        item.WorkingDirectory = app.Target;
        item.IconLocation = app.Executable + ",0";
        item.Description = "Orbit · 桌面伙伴";
        item.Save();
        if (!File.Exists(link)) throw new IOException("未能创建开始菜单快捷方式。");
        string command = "\"" + app.Uninstaller + "\"";
        Write(new Dictionary<string,object> {
            {"DisplayName","Orbit 桌面伙伴"}, {"Publisher","Orbit"}, {"DisplayVersion",Build.Version},
            {"InstallLocation",app.Target}, {"DisplayIcon",app.Executable + ",0"},
            {"UninstallString",command}, {"QuietUninstallString",command+" --silent"},
            {"NoModify",1}, {"NoRepair",1}
        });
    }

    internal void Restore() {
        if (!changed) return;
        if (previousLink == null) File.Delete(link);
        else File.WriteAllBytes(link,previousLink);
        Write(previousValues);
    }
}

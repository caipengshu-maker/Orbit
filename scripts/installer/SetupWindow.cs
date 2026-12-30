using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Threading;
using System.Windows.Forms;

internal sealed class SetupWindow : Form {
    readonly Installer app;
    readonly Label title = new Label(), detail = new Label(), hint = new Label();
    readonly ProgressBar progress = new ProgressBar();
    readonly Button action = new Button(), close = new Button();
    bool busy;
    internal int Result = 2;

    internal SetupWindow(Installer installer) {
        app = installer;
        bool exists = Directory.Exists(app.Target);
        string verb = app.Removing ? "卸载" : exists ? "更新" : "安装";
        Text = "Orbit · " + verb;
        Icon = Icon.ExtractAssociatedIcon(typeof(SetupWindow).Assembly.Location);
        FormBorderStyle = FormBorderStyle.FixedSingle;
        MaximizeBox = false;
        StartPosition = FormStartPosition.CenterScreen;
        BackColor = Color.FromArgb(247,249,251);
        ForeColor = Color.FromArgb(26,39,53);
        Font = new Font("Microsoft YaHei UI",10);
        AutoScaleDimensions = new SizeF(96,96);
        AutoScaleMode = AutoScaleMode.Dpi;
        ClientSize = new Size(508,334);
        var icon = new PictureBox { Image = Icon.ToBitmap(), SizeMode = PictureBoxSizeMode.Zoom };
        Place(icon, 30, 28, 36, 36);
        var brand = new Label { Text = "Orbit   /   " + Build.Version, Font = new Font("Segoe UI",12,FontStyle.Bold) };
        Place(brand, 78, 35, 295, 30);
        title.Font = new Font(Font.FontFamily,17,FontStyle.Bold);
        title.Text = verb + " Orbit 桌面伙伴";
        Place(title,28,87,452,40);
        detail.Text = app.Removing ? "请先在 dsh 中移除插件并退出 Orbit。\r\n卸载后会保留你的偏好、陪伴记忆和自定义角色。"
            : "只为当前用户安装，保留已有偏好和陪伴记忆。\r\n从开始菜单可打开预览。连接 dsh 需要另外配置插件。";
        Place(detail,30,137,448,64);
        hint.Text = "位置   " + app.Target;
        hint.AutoEllipsis = true;
        hint.Font = new Font(Font.FontFamily,9);
        hint.ForeColor = Color.FromArgb(73,94,110);
        Place(hint,30,209,448,23);
        progress.Visible = false;
        Place(progress,32,238,444,6);
        close.Text = "取消";
        close.FlatStyle = FlatStyle.Flat;
        close.FlatAppearance.BorderSize = 0;
        close.Click += delegate { Close(); };
        Place(close,254,267,92,40);
        action.FlatStyle = FlatStyle.Flat;
        action.FlatAppearance.BorderSize = 0;
        action.BackColor = app.Removing ? Color.FromArgb(176,54,43) : Color.FromArgb(12,100,104);
        action.ForeColor = Color.White;
        action.Text = verb;
        action.Click += Start;
        Place(action,354,267,122,40);
        AcceptButton = action;
        CancelButton = close;
        FormClosing += delegate(object sender,FormClosingEventArgs args) { if (busy) args.Cancel = true; };
    }

    void Place(Control control, int x, int y, int w, int h) {
        control.SetBounds(x,y,w,h);
        Controls.Add(control);
    }

    void Start(object sender, EventArgs args) {
        if (busy) return;
        if (Result == 0) {
            if (!app.Removing) {
                try {
                    Process.Start(new ProcessStartInfo(app.Executable) { UseShellExecute=false, WorkingDirectory=app.Target });
                } catch (Exception error) {
                    MessageBox.Show(this,error.Message,"Orbit",MessageBoxButtons.OK,MessageBoxIcon.Error);
                    return;
                }
            }
            Close();
            return;
        }
        busy = true;
        action.Enabled = close.Enabled = false;
        title.Text = app.Removing ? "正在卸载…" : "正在安装…";
        detail.Text = app.Target;
        progress.Value = 0;
        progress.Visible = true;
        var work = new Thread(new ThreadStart(delegate {
            int latest = -1;
            int code = app.Run(delegate(string state, int percent) {
                if (latest == percent) return;
                latest = percent;
                BeginInvoke((Action)delegate {
                    hint.Text = state + "   " + percent + "%";
                    progress.Value = percent;
                });
            });
            BeginInvoke((Action)delegate { Finish(code); });
        }));
        work.SetApartmentState(ApartmentState.STA);
        work.Start();
    }

    void Finish(int code) {
        Result = code;
        busy = false;
        action.Enabled = close.Enabled = true;
        close.Text = "关闭";
        progress.Visible = false;
        if (code != 0) {
            title.Text = app.Removing ? "未能完成卸载" : "未能完成安装";
            detail.Text = app.Error;
            detail.AutoEllipsis = true;
            hint.Text = "请处理上述问题后重试。";
            action.Text = "重试";
            return;
        }
        title.Text = app.Removing ? "已卸载 Orbit" : "准备好了";
        detail.Text = app.Removing ? "你的偏好和陪伴记忆已保留。" : "打开 Orbit 体验本地预览。\r\n接入 dsh 请阅读程序目录中的 plugin\\README.md。";
        hint.Text = app.Removing ? "" : app.Target;
        close.Visible = !app.Removing;
        action.Text = app.Removing ? "完成" : "打开 Orbit";
    }
}

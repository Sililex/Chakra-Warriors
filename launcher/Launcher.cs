// Chakra Warriors Launcher — GitHub sürümlerinden oyunu kurar / günceller ve başlatır.
// .NET Framework 4.x (Windows 10/11'de hazır), C# 5 (Windows'un kendi csc.exe'si): tools/build_launcher.py derler.
// Oyun, launcher'ın durduğu klasöre kurulur: <klasör>\ChakraWarriors.exe + version.txt. Kayıtlar %APPDATA%'da, dokunulmaz.
// Sınama bayrakları: --dir=<kurulum klasörü> --releases-file=<json> --shot=<png> --shot-wait=<ms> --no-auto --lang=tr|en --exit-when-done
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Drawing.Text;
using System.Globalization;
using System.IO;
using System.IO.Compression;
using System.Net;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Threading;
using System.Web.Script.Serialization;
using System.Windows.Forms;
using Microsoft.Win32;

[assembly: AssemblyTitle("Chakra Warriors Launcher")]
[assembly: AssemblyProduct("Chakra Warriors")]
// yayıncı / sürüm bilgisi: tools/build_launcher.py VERSION dosyasından üretir (bin/Version.cs)

static class Program
{
    [DllImport("user32.dll")] static extern bool SetProcessDPIAware();

    [STAThread]
    static void Main(string[] args)
    {
        bool fresh;
        Mutex m = new Mutex(true, "ChakraWarriorsLauncher_tek", out fresh);
        if (!fresh)
        {
            // kendini yenileyen launcher'ın yeni kopyası eskisinin kapanmasını bekler; başka ikinci kopya açılmaz
            if (Array.IndexOf(args, LauncherForm.AFTER_UPDATE) < 0) return;
            try { if (!m.WaitOne(15000)) return; } catch (AbandonedMutexException) { }
        }
        try { SetProcessDPIAware(); } catch { }
        ServicePointManager.SecurityProtocol = (SecurityProtocolType)3072;   // TLS 1.2 (GitHub)
        ServicePointManager.DefaultConnectionLimit = 16;   // paket 8 bağlantıyla iner (BAG)
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        Application.Run(new LauncherForm(args));
        GC.KeepAlive(m);
    }
}

class NoteLine
{
    public string Text; public int Kind;   // 0 sürüm başlığı, 1 tarih, 2 ara başlık, 3 madde, 4 düz yazı, 5 boşluk
}

class LauncherForm : Form
{
    const string REPO = "Sokucushindo/Chakra-Warriors";
    public const string AFTER_UPDATE = "--after-update";
    const string GAME_EXE = "ChakraWarriors.exe";
    const float W = 1100f, H = 640f;

    enum St { Checking, Ready, WaitGame, Planning, Downloading, Paused, Extracting, Error, Offline, Launching, SelfUpdate, GpuFail, OldDriver }

    // ---- ayarlar / yollar
    string dir, gameExe, verFile, tmpDir, logFile, selfExe;
    string gameLogArg = null;   // sınama
    string gameLog { get { return gameLogArg ?? UserFile(@"logs\godot.log", @"logs\godot.log"); } }
    string releasesFile = null, shotPath = null;
    int shotWait = 2500;
    bool auto = true, noApi = false, exitWhenDone = false, tr, testPlay = false;
    int testDrv = 0;
    float sc = 1f;

    // ---- durum
    volatile St st = St.Checking;
    string installed = "";      // version.txt ("" = kurulu değil)
    string latest = "";         // en yeni sürüm (v0.506.0)
    string assetUrl = "", assetName = "";
    long assetSize = 0;
    string manifestUrl = "";    // büyük paket (2 GB üstü): blok dizini (.cwm) + parçaları (.cwp.001...), tools/make_pack.py
    string manifestSha = "";    // GitHub'ın verdiği dizin özeti ("" = bilinmiyor)
    List<string> partUrls = new List<string>();
    List<long> partSizes = new List<long>();
    string blocksFile, fullFile;
    string partsUrl = "";       // yeni sürümün parça listesi ("" = yok, tamamı iner)
    string errText = "";
    long done = 0, total = 0;
    double speed = 0;           // bayt / sn
    volatile bool cancel = false;
    Thread worker = null;       // süren indirme işçisi: devam etmeden önce eskisinin durması beklenir (iki yazıcı aynı dosyada olmasın)
    bool selfUpdate = false;
    List<NoteLine> notes = new List<NoteLine>();
    float notesScroll = 0, notesHeight = 0;
    List<KeyValuePair<RectangleF, NoteLine>> noteLayout = null;
    float layoutW = -1;

    // ---- görünüm
    Image bg;
    static Image rollerImg, shurikenImg, hitaiImg;   // Blender'da çizilen parşömen sopası / shuriken
    Font fTitle, fSeal, fTag, fStatus, fDetail, fBtn, fNoteH, fNoteSub, fNote, fSmall, fNoteDate;
    PointF mouse = new PointF(-1, -1);
    bool mouseDown = false;
    string hover = "";
    System.Windows.Forms.Timer anim;
    float t = 0;
    System.Windows.Forms.Timer gamePoll;

    // tıklanabilir alanlar (mantıksal 1100x640 düzlem)
    RectangleF rClose = new RectangleF(W - 46, 10, 34, 30);
    RectangleF rMin = new RectangleF(W - 84, 10, 34, 30);
    RectangleF rBtn = new RectangleF(W - 330, H - 104, 290, 66);
    RectangleF rNotes = new RectangleF(W - 400, 92, 360, 410);
    RectangleF rFolder = new RectangleF(60, H - 40, 140, 22);
    RectangleF rGit = new RectangleF(210, H - 40, 110, 22);
    RectangleF rDrvL = new RectangleF(636, H - 45, 22, 30);   // çizim sürücüsü seçicisi: ◀ Vulkan / DirectX 12 / DirectX 11 ▶
    RectangleF rDrvR = new RectangleF(736, H - 45, 22, 30);
    RectangleF rDrv = new RectangleF(538, H - 45, 220, 30);
    int drv = 0;                // seçili sürücü: 0 Vulkan, 1 DirectX 12, 2 DirectX 11 (override.cfg)
    RectangleF rCoffee = new RectangleF(330, H - 44, 196, 28);
    const string COFFEE = "https://buymeacoffee.com/exgon";
    Bitmap paper;   // parşömen dokusu (bir kez çizilir)

    string[] argv;

    public LauncherForm(string[] args)
    {
        argv = args;
        selfExe = Application.ExecutablePath;
        dir = Path.GetDirectoryName(selfExe);
        string lang = "";
        foreach (string a in args)
        {
            if (a.StartsWith("--dir=")) dir = Path.GetFullPath(a.Substring(6));
            else if (a.StartsWith("--releases-file=")) releasesFile = a.Substring(16);
            else if (a.StartsWith("--shot=")) shotPath = a.Substring(7);
            else if (a.StartsWith("--shot-wait=")) shotWait = int.Parse(a.Substring(12));
            else if (a == "--no-auto") auto = false;
            else if (a == "--no-api") noApi = true;   // sınama: GitHub sorgusu reddedilmiş gibi
            else if (a.StartsWith("--lang=")) lang = a.Substring(7);
            else if (a == "--exit-when-done") exitWhenDone = true;
            else if (a.StartsWith("--game-log=")) gameLogArg = Path.GetFullPath(a.Substring(11));   // sınama
            else if (a.StartsWith("--gpu=")) testGpu = a.Substring(6);   // sınama: "PCI\\VEN_1002|kart adı|sürüm|AA-GG-YYYY"
            else if (a.StartsWith("--hover=")) hover = a.Substring(8);   // sınama
            else if (a == "--drv" || a == "--drv2") testDrv = a == "--drv2" ? 2 : 1;   // sınama: sürücü seçicisine 1 / 2 kez basılmış gibi
            else if (a == "--play") testPlay = true;   // sınama: hazır olunca Oyna'ya basılmış gibi
        }
        Directory.CreateDirectory(dir);
        gameExe = Path.Combine(dir, GAME_EXE);
        verFile = Path.Combine(dir, "version.txt");
        tmpDir = Path.Combine(dir, "_update");
        logFile = Path.Combine(dir, "launcher_log.txt");
        blocksFile = Path.Combine(dir, "version_blocks.dat");
        fullFile = Path.Combine(dir, "full_download_needed.txt");
        drv = DrvSelected();
        if (testDrv > 0) SwitchDriver(testDrv);
        tr = lang != "" ? lang == "tr" : GameLangTr();
        installed = File.Exists(gameExe) && File.Exists(verFile) ? File.ReadAllText(verFile).Trim() : "";
        if (File.Exists(fullFile)) installed = "";   // büyük paketi bilmeyen eski launcher yalnız küçük köprü zip'ini kurdu: oyun daha inmedi

        Text = "Chakra Warriors";
        FormBorderStyle = FormBorderStyle.None;
        StartPosition = FormStartPosition.CenterScreen;
        DoubleBuffered = true;
        BackColor = Color.FromArgb(58, 44, 30);
        try { Icon = Icon.ExtractAssociatedIcon(selfExe); } catch { }
        using (Graphics g = CreateGraphics()) sc = g.DpiX / 96f;
        ClientSize = new Size((int)(W * sc), (int)(H * sc));
        // CreateGraphics pencereyi varsayılan küçük boyuttayken oluşturup ortalıyor, sonra sağa / alta büyüyüp öteki ekrana taşıyordu: gerçek boyutla yeniden ortala
        Rectangle wa = Screen.FromPoint(Cursor.Position).WorkingArea;
        Location = new Point(wa.X + (wa.Width - Width) / 2, Math.Max(wa.Y, wa.Y + (wa.Height - Height) / 2));
        Stream s = Assembly.GetExecutingAssembly().GetManifestResourceStream("bg.jpg");
        if (s != null) bg = Image.FromStream(s);
        Stream s2 = Assembly.GetExecutingAssembly().GetManifestResourceStream("scroll_roller.png");
        if (s2 != null) rollerImg = Image.FromStream(s2);
        Stream s3 = Assembly.GetExecutingAssembly().GetManifestResourceStream("shuriken.png");
        if (s3 != null) shurikenImg = Image.FromStream(s3);
        Stream s4 = Assembly.GetExecutingAssembly().GetManifestResourceStream("hitai_plate.png");
        if (s4 != null) hitaiImg = Image.FromStream(s4);

        fTitle = MkFont("Segoe UI Black", 50f, FontStyle.Regular, "Segoe UI", FontStyle.Bold);
        fSeal = MkFont("Yu Gothic UI", 17f, FontStyle.Bold, "MS Gothic", FontStyle.Bold);
        fTag = MkFont("Segoe UI", 16f, FontStyle.Regular, null, 0);
        fStatus = MkFont("Segoe UI Semibold", 22f, FontStyle.Regular, "Segoe UI", FontStyle.Bold);
        fDetail = MkFont("Segoe UI", 14.5f, FontStyle.Regular, null, 0);
        fBtn = MkFont("Segoe UI Black", 28f, FontStyle.Regular, "Segoe UI", FontStyle.Bold);
        fNoteH = MkFont("Segoe UI Semibold", 18f, FontStyle.Regular, "Segoe UI", FontStyle.Bold);
        fNoteSub = MkFont("Segoe UI Semibold", 14f, FontStyle.Regular, "Segoe UI", FontStyle.Bold);
        fNote = MkFont("Segoe UI", 13.5f, FontStyle.Regular, null, 0);
        fNoteDate = MkFont("Segoe UI", 12f, FontStyle.Regular, null, 0);
        fSmall = MkFont("Segoe UI", 13.5f, FontStyle.Regular, null, 0);

        anim = new System.Windows.Forms.Timer();
        anim.Interval = 33;
        anim.Tick += delegate { t += 0.033f; Invalidate(); };
        anim.Start();
        gamePoll = new System.Windows.Forms.Timer();
        gamePoll.Interval = 2000;
        gamePoll.Tick += delegate { if (st == St.WaitGame && !GameRunning()) { gamePoll.Stop(); StartDownload(); } };

        Log("Launcher açıldı, klasör " + dir + ", kurulu sürüm '" + installed + "'");
        Shown += delegate
        {
            new Thread(CleanOld) { IsBackground = true }.Start();
            new Thread(CheckThread) { IsBackground = true }.Start();
            if (shotPath != null)
            {
                System.Windows.Forms.Timer st2 = new System.Windows.Forms.Timer();
                st2.Interval = shotWait;
                st2.Tick += delegate { st2.Stop(); SaveShot(shotPath); if (!exitWhenDone) Close(); };
                st2.Start();
            }
        };
    }

    Font MkFont(string fam, float size, FontStyle style, string fb, FontStyle fbStyle)
    {
        Font f = new Font(fam, size, style, GraphicsUnit.Pixel);   // piksel: ekran ölçeği ScaleTransform ile bir kez uygulanır
        if (f.Name != fam && fb != null) { f.Dispose(); f = new Font(fb, size, fbStyle, GraphicsUnit.Pixel); }
        return f;
    }

    string L(string trs, string ens) { return tr ? trs : ens; }

    // Oyunun kayıt klasöründeki dosya. Klasörün eski adı "Shinobi Yolu": kurulu oyun eskiyse hâlâ oraya yazar, en son yazılan alınır
    static string UserFile(string rel, string oldRel)
    {
        string root = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "Godot", "app_userdata");
        string now = Path.Combine(root, "ChakraWarriors", rel), old = Path.Combine(root, "Shinobi Yolu", oldRel);
        return File.Exists(old) && (!File.Exists(now) || File.GetLastWriteTimeUtc(old) > File.GetLastWriteTimeUtc(now)) ? old : now;
    }

    // Oyunun dil ayarı (%APPDATA%\Godot\app_userdata\ChakraWarriors\settings.cfg), yoksa Windows dili
    bool GameLangTr()
    {
        try
        {
            string cfg = UserFile("settings.cfg", "ayarlar.cfg");
            if (File.Exists(cfg))
                foreach (string line in File.ReadAllLines(cfg))
                    if (line.StartsWith("lang="))
                    {
                        string v = line.Substring(5).Trim().Trim('"');
                        if (v == "tr") return true;
                        if (v == "en") return false;
                    }
        }
        catch { }
        return CultureInfo.CurrentUICulture.TwoLetterISOLanguageName == "tr";
    }

    void Log(string s)
    {
        try { File.AppendAllText(logFile, DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss") + "  " + s + "\r\n"); } catch { }
    }

    void Ui(MethodInvoker f) { if (IsHandleCreated && !IsDisposed) { try { BeginInvoke(f); } catch { } } }

    // ================================================================ sürüm denetimi
    static int[] Ver(string v)
    {
        v = v.Trim().TrimStart('v', 'V');
        string[] p = v.Split('.');
        int[] r = new int[3];
        for (int i = 0; i < 3 && i < p.Length; i++) int.TryParse(p[i], out r[i]);
        return r;
    }

    static int CmpVer(string a, string b)
    {
        int[] x = Ver(a), y = Ver(b);
        for (int i = 0; i < 3; i++) if (x[i] != y[i]) return x[i] < y[i] ? -1 : 1;
        return 0;
    }

    WebRequest Req(string url)
    {
        WebRequest r = WebRequest.Create(url);
        HttpWebRequest h = r as HttpWebRequest;
        if (h != null)
        {
            h.UserAgent = "ChakraWarriorsLauncher/1.0";
            h.Accept = "application/vnd.github+json";
            h.Timeout = 20000;
            h.ReadWriteTimeout = 30000;
            h.AllowAutoRedirect = true;
        }
        return r;
    }

    void CheckThread()
    {
        try
        {
            object[] rels;
            try
            {
                if (noApi) throw new WebException("--no-api");
                JavaScriptSerializer js = new JavaScriptSerializer();
                js.MaxJsonLength = int.MaxValue;
                rels = js.DeserializeObject(releasesFile != null ? File.ReadAllText(releasesFile) : GetText("https://api.github.com/repos/" + REPO + "/releases?per_page=8")) as object[];
            }
            catch (WebException e)
            {
                // GitHub sorgu sınırı (IP başına saatte 60; VPN / ortak IP'de çabuk dolar -> 403): aynı bilgi sınırsız sayfalardan alınır
                Log("GitHub sorgusu olmadı (" + e.Message + "), sürüm sayfasından bakılıyor");
                try { rels = WebReleases(); }
                catch (Exception e2) { Log("Sürüm sayfası da olmadı: " + e2.Message); throw e; }
            }
            List<NoteLine> nl = new List<NoteLine>();
            string lt = "", lu = "", ln = "", lp = "", lm = "", lms = ""; long ls = 0;
            List<string> pu = new List<string>(); List<long> pz = new List<long>();
            int shown = 0;
            foreach (object o in rels)
            {
                Dictionary<string, object> r = o as Dictionary<string, object>;
                if (r == null || Truthy(r, "draft") || Truthy(r, "prerelease")) continue;
                string tag = Str(r, "tag_name");
                if (lt == "")
                {
                    object[] assets = r.ContainsKey("assets") ? r["assets"] as object[] : null;
                    lp = "";
                    string man = "", msha = "";
                    SortedDictionary<string, Dictionary<string, object>> packs = new SortedDictionary<string, Dictionary<string, object>>(StringComparer.Ordinal);
                    if (assets != null)
                        foreach (object ao in assets)
                        {
                            Dictionary<string, object> a = ao as Dictionary<string, object>;
                            string n = Str(a, "name");
                            if (n.StartsWith("ChakraWarriors_") && n.EndsWith(".zip"))
                            {
                                lt = tag; lu = Str(a, "browser_download_url"); ln = n;
                                ls = Convert.ToInt64(a["size"]);
                            }
                            else if (n.StartsWith("ChakraWarriors_") && n.EndsWith(".parts")) lp = Str(a, "browser_download_url");
                            else if (n.StartsWith("ChakraWarriors_") && n.EndsWith(".cwm")) { man = Str(a, "browser_download_url"); msha = Str(a, "digest"); }
                            else if (System.Text.RegularExpressions.Regex.IsMatch(n, @"^ChakraWarriors_.*\.cwp\.\d{3}$")) packs[n] = a;
                        }
                    if (man != "" && packs.Count > 0)   // yanındaki .zip yalnız eski launcher'lar içindir
                    {
                        bool full = true;
                        foreach (string n in packs.Keys)
                        {
                            pu.Add(Str(packs[n], "browser_download_url")); pz.Add(Convert.ToInt64(packs[n]["size"]));
                            if (!n.EndsWith("." + pu.Count.ToString("000"))) full = false;
                        }
                        if (full) { lt = tag; lm = man; lms = msha; lp = ""; ln = "ChakraWarriors_" + tag; ls = 0; foreach (long z in pz) ls += z; }
                        else { pu.Clear(); pz.Clear(); lt = ""; }   // paket daha yükleniyor: bir önceki sürüme bakılır
                    }
                }
                if (shown < 6) { AddNotes(nl, tag, Str(r, "published_at"), Str(r, "body")); shown++; }
            }
            if (lt == "") throw new Exception(L("GitHub'da indirilecek oyun dosyası bulunamadı", "No game download found on GitHub"));
            Ui(delegate
            {
                latest = lt; assetUrl = lu; assetName = ln; assetSize = ls; partsUrl = lp;
                manifestUrl = lm; manifestSha = lms; partUrls = pu; partSizes = pz;
                notes = nl; noteLayout = null;
                Log("En yeni sürüm " + lt + " (" + ln + ", " + ls + " bayt)");
                if (installed != "" && CmpVer(installed, latest) >= 0) { st = St.Ready; Done(); }
                else if (auto) BeginUpdate();
                else st = St.Ready;
            });
        }
        catch (Exception e)
        {
            Log("Denetim hatası: " + e.Message);
            Ui(delegate
            {
                errText = e.Message;
                st = installed != "" || File.Exists(gameExe) ? St.Offline : St.Error;
                Done();
            });
        }
    }

    string GetText(string url)
    {
        using (WebResponse resp = Req(url).GetResponse())
        using (StreamReader sr = new StreamReader(resp.GetResponseStream(), Encoding.UTF8))
            return sr.ReadToEnd();
    }

    // dosyanın boyu; sürümde yoksa -1
    long RemoteSize(string url)
    {
        HttpWebRequest h = (HttpWebRequest)Req(url);
        h.Method = "HEAD";
        try { using (WebResponse resp = h.GetResponse()) return resp.ContentLength; }
        catch (WebException e)
        {
            HttpWebResponse r = e.Response as HttpWebResponse;
            if (r != null && r.StatusCode == HttpStatusCode.NotFound) return -1;
            throw;
        }
    }

    // Sorgu arayüzü olmadan: sürüm akışı (releases.atom) + indirme adresleri. Dönen yapı GitHub sorgusununkiyle aynı alanları taşır.
    object[] WebReleases()
    {
        string page = "https://github.com/" + REPO + "/releases";
        List<object> r = new List<object>();
        bool found = false;
        foreach (System.Text.RegularExpressions.Match m in System.Text.RegularExpressions.Regex.Matches(GetText(page + ".atom"), "<entry>.*?</entry>", System.Text.RegularExpressions.RegexOptions.Singleline))
        {
            string tag = Rx(m.Value, "/releases/tag/([^\"]+)\"");
            if (tag == "") continue;
            Dictionary<string, object> d = new Dictionary<string, object>();
            d["tag_name"] = tag;
            d["published_at"] = Rx(m.Value, "<updated>(.*?)</updated>");
            string t = WebUtility.HtmlDecode(Rx(m.Value, "<content[^>]*>(.*?)</content>"));
            t = System.Text.RegularExpressions.Regex.Replace(t, "<h[1-6][^>]*>", "\n## ");
            t = System.Text.RegularExpressions.Regex.Replace(t, "<li[^>]*>\\s*(<p[^>]*>)?", "\n- ");
            t = System.Text.RegularExpressions.Regex.Replace(t, "<(p|br)\\b[^>]*>", "\n");
            d["body"] = WebUtility.HtmlDecode(System.Text.RegularExpressions.Regex.Replace(t, "<[^>]+>", ""));
            if (!found)
            {
                // yeni sürümün paketi hâlâ yükleniyorsa bir öncekine bakılır
                List<object> assets = new List<object>();
                foreach (string ext in new string[] { ".zip", ".parts" })
                {
                    string n = "ChakraWarriors_" + tag + ext, u = page + "/download/" + tag + "/" + n;
                    long size = RemoteSize(u);
                    if (size <= 0) { if (ext == ".zip") break; continue; }
                    Dictionary<string, object> a = new Dictionary<string, object>();
                    a["name"] = n; a["browser_download_url"] = u; a["size"] = size;
                    assets.Add(a);
                    found = true;
                }
                // büyük paket: dizin + numaralı parçalar
                string kok = page + "/download/" + tag + "/", mn = "ChakraWarriors_" + tag + ".cwm";
                long msz = RemoteSize(kok + mn);
                for (int k = 0; msz > 0 && k <= 99; k++)
                {
                    string n = k == 0 ? mn : "ChakraWarriors_" + tag + ".cwp." + k.ToString("000");
                    long size = k == 0 ? msz : RemoteSize(kok + n);
                    if (size <= 0) break;
                    Dictionary<string, object> a = new Dictionary<string, object>();
                    a["name"] = n; a["browser_download_url"] = kok + n; a["size"] = size;
                    assets.Add(a);
                    if (k > 0) found = true;
                }
                d["assets"] = assets.ToArray();
            }
            r.Add(d);
            if (found && r.Count >= 8) break;
        }
        if (!found) throw new Exception("sürüm bulunamadı");
        return r.ToArray();
    }

    static string Rx(string s, string p)
    {
        return System.Text.RegularExpressions.Regex.Match(s, p, System.Text.RegularExpressions.RegexOptions.Singleline).Groups[1].Value;
    }

    static bool Truthy(Dictionary<string, object> d, string k) { return d.ContainsKey(k) && d[k] is bool && (bool)d[k]; }
    static string Str(Dictionary<string, object> d, string k) { return d != null && d.ContainsKey(k) && d[k] != null ? d[k].ToString() : ""; }

    // GitHub sürüm notu (markdown) -> satırlar
    void AddNotes(List<NoteLine> nl, string tag, string date, string body)
    {
        nl.Add(new NoteLine { Text = tag, Kind = 0 });
        DateTime dt;
        if (DateTime.TryParse(date, CultureInfo.InvariantCulture, DateTimeStyles.AdjustToUniversal, out dt))
            nl.Add(new NoteLine { Text = dt.ToString(tr ? "d MMMM yyyy" : "MMMM d, yyyy", new CultureInfo(tr ? "tr-TR" : "en-US")), Kind = 1 });
        foreach (string raw in body.Replace("\r", "").Split('\n'))
        {
            string s = raw.Trim();
            if (s == "" || s.StartsWith("Download:") || s.StartsWith("---")) continue;
            s = s.Replace("**", "").Replace("__", "").Replace("`", "");
            s = System.Text.RegularExpressions.Regex.Replace(s, @"\[([^\]]+)\]\([^)]+\)", "$1");
            if (s.StartsWith("#"))
            {
                string h = s.TrimStart('#').Trim();
                if (h == tag || h.TrimStart('v') == tag.TrimStart('v')) continue;
                nl.Add(new NoteLine { Text = h, Kind = 2 });
            }
            else if (s.StartsWith("- ") || s.StartsWith("* ")) nl.Add(new NoteLine { Text = s.Substring(2).Trim(), Kind = 3 });
            else nl.Add(new NoteLine { Text = s, Kind = 4 });
        }
        nl.Add(new NoteLine { Text = "", Kind = 5 });
    }

    // ================================================================ güncelleme
    bool GameRunning()
    {
        try { return Process.GetProcessesByName(Path.GetFileNameWithoutExtension(GAME_EXE)).Length > 0; } catch { return false; }
    }

    void BeginUpdate()
    {
        if (GameRunning()) { st = St.WaitGame; gamePoll.Start(); Log("Oyun açık: kapanınca güncellenecek"); return; }
        StartDownload();
    }

    void StartDownload()
    {
        errText = "";
        st = St.Downloading;
        done = 0; total = assetSize; speed = 0;
        Thread prev = worker;
        worker = new Thread(delegate ()
        {
            // duraklat -> hemen devam: önceki işçi ağ okumasında bekliyor olabilir; o çıkmadan iptal bayrağı kapatılmaz
            if (prev != null && prev.IsAlive) prev.Join();
            cancel = false;
            UpdateThread();
        }) { IsBackground = true };
        worker.Start();
    }

    void UpdateThread()
    {
        try
        {
            Directory.CreateDirectory(tmpDir);
            if (manifestUrl != "") { if (UpdateBlocks()) Finish(); return; }
            if (DeltaInstall()) { Finish(); return; }
            if (cancel) return;
            done = 0; total = assetSize; speed = 0;   // sayaçlar burada yazılır: Ui() gecikip işçinin yazdığı toplamı eziyordu (%165596364800)
            Ui(delegate { if (!cancel) st = St.Downloading; });
            string zip = Path.Combine(tmpDir, assetName);
            string part = zip + ".part";
            // yer: indirilecek kalan + açılmış oyun (sıkıştırılmış boyutun ~1.6 katı)
            long have = File.Exists(part) ? new FileInfo(part).Length : 0;
            bool zipReady = File.Exists(zip) && new FileInfo(zip).Length == assetSize;
            long need = (zipReady ? 0 : assetSize - have) + (long)(assetSize * 1.7);
            DriveInfo di = new DriveInfo(Path.GetPathRoot(dir));
            if (di.AvailableFreeSpace < need)
                throw new Exception(string.Format(L("Diskte yer yok: {0} GB boş alan gerekiyor", "Not enough disk space: {0} GB free space needed"), (need / 1073741824.0).ToString("0.0", new CultureInfo(tr ? "tr-TR" : "en-US"))));
            if (!zipReady)
            {
                if (File.Exists(zip)) File.Delete(zip);
                Download(part);
                if (cancel) return;
                File.Move(part, zip);
            }
            done = 0; total = 1;
            Ui(delegate { st = St.Extracting; });
            try { Extract(zip); }
            catch (InvalidDataException)
            {
                // boyu tutan ama bozuk arşiv: silinir, "tekrar dene" yeniden indirir (eskiden aynı bozuk dosyayı açıp duruyordu)
                try { File.Delete(zip); } catch { }
                throw new Exception(L("İndirilen paket bozuk çıktı, tekrar denersen yeniden indirilecek", "The downloaded package was corrupt; retrying will download it again"));
            }
            Finish();
        }
        catch (Exception e)
        {
            Log("Güncelleme hatası: " + e);
            Ui(delegate { errText = e.Message; st = St.Error; Done(); });
        }
    }

    void Download(string part)
    {
        int tries = 0;
        while (true)
        {
            long have = File.Exists(part) ? new FileInfo(part).Length : 0;
            if (have > assetSize) { File.Delete(part); have = 0; }
            if (have == assetSize) return;
            try
            {
                WebRequest r = Req(assetUrl);
                HttpWebRequest h = r as HttpWebRequest;
                if (h != null && have > 0) { h.AddRange(have); Log("Kaldığı yerden sürüyor: " + have + " bayt"); }   // yarım kalan indirme
                using (WebResponse resp = r.GetResponse())
                {
                    HttpWebResponse hr = resp as HttpWebResponse;
                    if (have > 0 && (hr == null || hr.StatusCode != HttpStatusCode.PartialContent)) have = 0;   // sunucu baştan veriyor
                    using (Stream src = resp.GetResponseStream())
                    using (FileStream dst = new FileStream(part, have > 0 ? FileMode.Append : FileMode.Create, FileAccess.Write, FileShare.Read, 1 << 20))
                    {
                        byte[] buf = new byte[1 << 18];
                        long got = have;
                        done = got;
                        Stopwatch sw = Stopwatch.StartNew();
                        long mark = got; double markT = 0;
                        int n;
                        while ((n = src.Read(buf, 0, buf.Length)) > 0)
                        {
                            if (cancel) return;
                            dst.Write(buf, 0, n);
                            got += n;
                            done = got;
                            double el = sw.Elapsed.TotalSeconds;
                            if (el - markT >= 0.5)
                            {
                                double sp = (got - mark) / (el - markT);
                                speed = speed <= 0 ? sp : speed * 0.7 + sp * 0.3;
                                mark = got; markT = el;
                            }
                        }
                    }
                }
                if (new FileInfo(part).Length != assetSize) throw new IOException(L("İndirme yarım kaldı", "Download was cut off"));
                Log("İndirildi " + assetName);
                return;
            }
            catch (Exception e)
            {
                if (cancel) return;
                tries++;
                Log("İndirme denemesi " + tries + ": " + e.Message);
                if (tries >= 4) throw;
                Thread.Sleep(2000 * tries);
            }
        }
    }

    void Extract(string zip)
    {
        using (ZipArchive z = ZipFile.OpenRead(zip))
        {
            long sum = 0;
            foreach (ZipArchiveEntry e in z.Entries) sum += e.Length;
            long got = 0;
            total = Math.Max(1, sum);
            string root = Path.GetFullPath(dir).TrimEnd('\\') + "\\";
            // iki aşama: önce HER dosya yanına (.partial) açılır; hepsi açılınca yerine konur, yerine koyarken hata olursa
            // o ana dek değişenler eskisine döner (yarım güncelleme iki sürümün dosyalarını karıştırmasın)
            List<string[]> staged = new List<string[]>();
            try
            {
            foreach (ZipArchiveEntry e in z.Entries)
            {
                string name = e.FullName.Replace('\\', '/');
                int slash = name.IndexOf('/');
                if (slash >= 0 && name.Substring(0, slash).Equals("ChakraWarriors", StringComparison.OrdinalIgnoreCase)) name = name.Substring(slash + 1);
                if (name == "" || name.EndsWith("/")) continue;
                string target = Path.GetFullPath(Path.Combine(dir, name.Replace('/', '\\')));
                if (!target.StartsWith(root, StringComparison.OrdinalIgnoreCase)) continue;   // klasör dışına yazma
                if (target.Equals(Path.GetFullPath(selfExe), StringComparison.OrdinalIgnoreCase))
                {
                    target += ".new";   // çalışan launcher'ın yenisi: kapanınca yerine konur
                    selfUpdate = true;
                }
                Directory.CreateDirectory(Path.GetDirectoryName(target));
                string tmp = target + ".partial";
                using (Stream src = e.Open())
                using (FileStream dst = new FileStream(tmp, FileMode.Create, FileAccess.Write, FileShare.None, 1 << 20))
                {
                    byte[] buf = new byte[1 << 18];
                    int n;
                    while ((n = src.Read(buf, 0, buf.Length)) > 0)
                    {
                        dst.Write(buf, 0, n);
                        got += n;
                        done = got;
                    }
                }
                staged.Add(new string[] { tmp, target });
            }
            }
            catch
            {
                foreach (string[] s in staged) { try { File.Delete(s[0]); } catch { } }
                throw;
            }
            Commit(staged);
        }
    }

    void Finish()
    {
        File.WriteAllText(verFile, latest);
        try { File.Delete(fullFile); } catch { }
        try { Directory.Delete(tmpDir, true); } catch { }
        Log("Kuruldu " + latest);
        Ui(delegate
        {
            installed = latest;
            if (selfUpdate) { SelfRestart(); return; }
            st = St.Ready;
            Done();
        });
    }

    // yanına açılmış dosyaları yerine koyar; hata olursa o ana dek değişenler eskisine döner
    void Commit(List<string[]> staged)
    {
        List<string[]> moved = new List<string[]>();
        try
        {
        foreach (string[] s in staged)
        {
            string tmp = s[0], target = s[1];
            for (int i = 0; ; i++)
            {
                try
                {
                    if (File.Exists(target))
                    {
                        if (File.Exists(target + ".old")) File.Delete(target + ".old");
                        File.Move(target, target + ".old");
                    }
                    File.Move(tmp, target);
                    moved.Add(s);
                    break;
                }
                catch (IOException)
                {
                    if (i >= 10) throw new IOException(L("Dosya kullanımda (oyun açık mı?): ", "File in use (is the game running?): ") + Path.GetFileName(target));
                    Thread.Sleep(500);
                }
                catch (UnauthorizedAccessException)
                {
                    if (i >= 10) throw new IOException(L("Dosyaya yazılamadı (oyun açık mı?): ", "Cannot write file (is the game running?): ") + Path.GetFileName(target));
                    Thread.Sleep(500);
                }
            }
        }
        }
        catch
        {
            // geri al: yerine konanlar silinir, eskileri döner; açılmış ama konmamışlar atılır
            for (int k = moved.Count - 1; k >= 0; k--)
            {
                string target = moved[k][1];
                try { if (File.Exists(target)) File.Delete(target); } catch { }
                try { if (File.Exists(target + ".old")) File.Move(target + ".old", target); } catch { }
            }
            foreach (string[] s in staged) { try { if (File.Exists(s[0])) File.Delete(s[0]); } catch { } }
            throw;
        }
        foreach (string[] s in moved) { try { if (File.Exists(s[1] + ".old")) File.Delete(s[1] + ".old"); } catch { } }
    }

    // ================================================================ yalnız değişen parçalar
    // Yayınlanan zip parça parça sıkıştırılmıştır (tools/parts_zip.py). Kurulu dosyalardaki parçalar yeniden kullanılır, eksikler
    // aynı zip'in içinden aralık isteğiyle iner. Uygulanamazsa (liste yok, dosya bozuk, kazanç yok) false: tamamı indirilir.
    const string PARTS = "parts.dat";

    class Chunk { public string h; public int raw, clen; public long off, coff; }
    class PartFile { public string name; public long size; public List<Chunk> chunks = new List<Chunk>(); }
    class Span { public long start, end, pos; }   // zip'teki aralık [start, end) -> indirilen dosyada pos

    static List<PartFile> ReadParts(string path)
    {
        List<PartFile> r = new List<PartFile>();
        using (StreamReader sr = new StreamReader(new GZipStream(File.OpenRead(path), CompressionMode.Decompress), Encoding.UTF8))
        {
            string l = sr.ReadLine();
            if (l == null || !l.StartsWith("CWP1 ")) throw new InvalidDataException("parça listesi tanınmadı");
            PartFile f = null; long off = 0, coff = 0;
            while ((l = sr.ReadLine()) != null)
            {
                if (l.StartsWith("F|"))
                {
                    string[] p = l.Split(new char[] { '|' }, 4);
                    f = new PartFile { size = long.Parse(p[1]), name = p[3] };
                    off = 0; coff = long.Parse(p[2]);
                    r.Add(f);
                }
                else
                {
                    string[] p = l.Split(' ');
                    Chunk c = new Chunk { h = p[0], raw = int.Parse(p[1]), clen = int.Parse(p[2]), off = off, coff = coff };
                    if (c.raw <= 0 || c.raw > (1 << 20) || c.clen <= 0 || c.clen > (1 << 21)) throw new InvalidDataException("parça boyu");
                    f.chunks.Add(c);
                    off += c.raw; coff += c.clen;
                }
            }
        }
        return r;
    }

    static string Hash(SHA256 sha, byte[] b, int n)
    {
        byte[] d = sha.ComputeHash(b, 0, n);
        StringBuilder sb = new StringBuilder(32);
        for (int i = 0; i < 16; i++) sb.Append(d[i].ToString("x2"));
        return sb.ToString();
    }

    static bool ReadFull(Stream s, byte[] b, int n)
    {
        int g = 0, k;
        while (g < n && (k = s.Read(b, g, n - g)) > 0) g += k;
        return g == n;
    }

    bool DeltaInstall()
    {
        string localList = Path.Combine(dir, PARTS);
        if (partsUrl == "" || installed == "" || !File.Exists(localList)) return false;
        done = 0; total = 1;
        Ui(delegate { st = St.Planning; });
        string newList = Path.Combine(tmpDir, "new.parts");
        FetchSmall(partsUrl, newList);
        string data = null;
        List<string[]> staged = new List<string[]>();
        try
        {
            List<PartFile> fresh = ReadParts(newList), old = ReadParts(localList);
            string root = Path.GetFullPath(dir).TrimEnd('\\') + "\\";
            HashSet<string> want = new HashSet<string>();
            foreach (PartFile f in fresh)
            {
                if (!Path.GetFullPath(Path.Combine(dir, f.name)).StartsWith(root, StringComparison.OrdinalIgnoreCase)) throw new InvalidDataException("dosya yolu");
                foreach (Chunk c in f.chunks) want.Add(c.h);
            }
            // kurulu dosyalarda gerçekten duran parçalar (listeye güvenilmez, içerik özetiyle doğrulanır)
            Dictionary<string, KeyValuePair<string, long>> have = new Dictionary<string, KeyValuePair<string, long>>();
            HashSet<string> intact = new HashSet<string>();   // "dosya|konum|özet": değişmeyen dosyayı tanımak için
            long all = 0, seen = 0;
            foreach (PartFile f in old) all += f.size;
            total = Math.Max(1, all);
            byte[] buf = new byte[1 << 20];
            using (SHA256 sha = new SHA256CryptoServiceProvider())
            {
                foreach (PartFile f in old)
                {
                    string p = Path.Combine(dir, f.name);
                    if (!File.Exists(p)) { seen += f.size; continue; }
                    using (FileStream s = new FileStream(p, FileMode.Open, FileAccess.Read, FileShare.Read, 1 << 20, FileOptions.SequentialScan))
                        foreach (Chunk c in f.chunks)
                        {
                            seen += c.raw; done = seen;
                            if (!want.Contains(c.h)) continue;
                            if (s.Position != c.off) s.Position = c.off;
                            if (!ReadFull(s, buf, c.raw)) break;
                            if (Hash(sha, buf, c.raw) != c.h) continue;
                            have[c.h] = new KeyValuePair<string, long>(p, c.off);
                            intact.Add(f.name + "|" + c.off + "|" + c.h);
                        }
                }

                List<PartFile> changed = new List<PartFile>();
                Dictionary<string, Chunk> miss = new Dictionary<string, Chunk>();
                long outBytes = 0;
                foreach (PartFile f in fresh)
                {
                    FileInfo fi = new FileInfo(Path.Combine(dir, f.name));
                    bool same = fi.Exists && fi.Length == f.size;
                    foreach (Chunk c in f.chunks)
                    {
                        if (same && !intact.Contains(f.name + "|" + c.off + "|" + c.h)) same = false;
                        if (!have.ContainsKey(c.h) && !miss.ContainsKey(c.h)) miss[c.h] = c;
                    }
                    if (!same) { changed.Add(f); outBytes += f.size; }
                }
                List<Chunk> order = new List<Chunk>(miss.Values);
                order.Sort(delegate (Chunk x, Chunk y) { return x.coff.CompareTo(y.coff); });
                // yakın aralıklar birleşir: istek sayısı 300'ü geçmesin
                List<Span> spans;
                for (long gap = 32768; ; gap *= 2)
                {
                    spans = new List<Span>();
                    foreach (Chunk c in order)
                    {
                        Span l = spans.Count > 0 ? spans[spans.Count - 1] : null;
                        if (l != null && c.coff - l.end <= gap) l.end = c.coff + c.clen;
                        else spans.Add(new Span { start = c.coff, end = c.coff + c.clen });
                    }
                    if (spans.Count <= 300) break;
                }
                long bytes = 0;
                StringBuilder plan = new StringBuilder(latest);
                foreach (Span s in spans) { s.pos = bytes; bytes += s.end - s.start; plan.Append('|').Append(s.start).Append('-').Append(s.end); }
                string fullPart = Path.Combine(tmpDir, assetName) + ".part";
                long fullLeft = assetSize - (File.Exists(fullPart) ? new FileInfo(fullPart).Length : 0);
                if (File.Exists(Path.Combine(tmpDir, assetName))) fullLeft = 0;
                Log("Fark: " + bytes + " / " + assetSize + " bayt, " + spans.Count + " aralık, " + changed.Count + " dosya");
                if (bytes > fullLeft * 0.9) return false;
                byte[] pb = Encoding.UTF8.GetBytes(plan.ToString());
                data = Path.Combine(tmpDir, "delta_" + Hash(sha, pb, pb.Length) + ".part");   // plan aynıysa kaldığı yerden sürer
                long got = File.Exists(data) ? new FileInfo(data).Length : 0;
                long need = Math.Max(0, bytes - got) + outBytes + (64 << 20);
                if (new DriveInfo(Path.GetPathRoot(dir)).AvailableFreeSpace < need)
                    throw new Exception(string.Format(L("Diskte yer yok: {0} GB boş alan gerekiyor", "Not enough disk space: {0} GB free space needed"), (need / 1073741824.0).ToString("0.0", new CultureInfo(tr ? "tr-TR" : "en-US"))));
                done = got; total = Math.Max(1, bytes); speed = 0;
                Ui(delegate { if (!cancel) st = St.Downloading; });
                DownloadSpans(data, spans, bytes);
                if (cancel) return false;

                done = 0; total = Math.Max(1, outBytes);
                Ui(delegate { st = St.Extracting; });
                long wrote = 0;
                byte[] cb = new byte[1 << 21];
                Dictionary<string, FileStream> src = new Dictionary<string, FileStream>();
                try
                {
                    using (FileStream df = new FileStream(data, FileMode.OpenOrCreate, FileAccess.Read, FileShare.Read, 1 << 16))
                        foreach (PartFile f in changed)
                        {
                            string target = Path.GetFullPath(Path.Combine(dir, f.name));
                            if (target.Equals(Path.GetFullPath(selfExe), StringComparison.OrdinalIgnoreCase)) { target += ".new"; selfUpdate = true; }
                            Directory.CreateDirectory(Path.GetDirectoryName(target));
                            string tmp = target + ".partial";
                            staged.Add(new string[] { tmp, target });
                            using (FileStream o = new FileStream(tmp, FileMode.Create, FileAccess.Write, FileShare.None, 1 << 20))
                                foreach (Chunk c in f.chunks)
                                {
                                    KeyValuePair<string, long> at;
                                    if (have.TryGetValue(c.h, out at))
                                    {
                                        FileStream s;
                                        if (!src.TryGetValue(at.Key, out s)) src[at.Key] = s = new FileStream(at.Key, FileMode.Open, FileAccess.Read, FileShare.Read, 1 << 20);
                                        if (s.Position != at.Value) s.Position = at.Value;
                                        if (!ReadFull(s, buf, c.raw)) throw new InvalidDataException("kurulu dosya kısa");
                                    }
                                    else
                                    {
                                        Chunk m = miss[c.h];
                                        int lo = 0, hi = spans.Count - 1;
                                        while (lo < hi) { int mid = (lo + hi + 1) / 2; if (spans[mid].start <= m.coff) lo = mid; else hi = mid - 1; }
                                        df.Position = spans[lo].pos + m.coff - spans[lo].start;
                                        if (!ReadFull(df, cb, m.clen)) throw new InvalidDataException("inen parça kısa");
                                        using (DeflateStream ds = new DeflateStream(new MemoryStream(cb, 0, m.clen), CompressionMode.Decompress))
                                            if (!ReadFull(ds, buf, c.raw)) throw new InvalidDataException("parça açılmadı");
                                    }
                                    if (Hash(sha, buf, c.raw) != c.h) throw new InvalidDataException("parça özeti tutmadı");
                                    o.Write(buf, 0, c.raw);
                                    wrote += c.raw; done = wrote;
                                }
                        }
                }
                finally { foreach (FileStream s in src.Values) s.Dispose(); }
            }
            // liste de dosyalarla birlikte yerine konur
            string lt = localList + ".partial";
            File.Copy(newList, lt, true);
            staged.Add(new string[] { lt, localList });
            Commit(staged);
            Log("Yalnız değişen parçalarla güncellendi");
            return true;
        }
        catch (InvalidDataException e) { Log("Parçalı güncelleme olmadı, tamamı indirilecek: " + e.Message); }
        catch (FormatException e) { Log("Parça listesi okunamadı, tamamı indirilecek: " + e.Message); }
        catch { DropStaged(staged); throw; }
        DropStaged(staged);
        selfUpdate = false;
        try { if (data != null) File.Delete(data); } catch { }
        return false;
    }

    static void DropStaged(List<string[]> staged)
    {
        foreach (string[] s in staged) { try { File.Delete(s[0]); } catch { } }
    }

    void FetchSmall(string url, string path)
    {
        for (int tries = 1; ; tries++)
        {
            try
            {
                using (WebResponse resp = Req(url).GetResponse())
                using (Stream s = resp.GetResponseStream())
                using (FileStream d = new FileStream(path, FileMode.Create))
                    s.CopyTo(d);
                return;
            }
            catch (Exception e)
            {
                Log("Parça listesi denemesi " + tries + ": " + e.Message);
                if (tries >= 4) throw;
                Thread.Sleep(2000 * tries);
            }
        }
    }

    void DownloadSpans(string path, List<Span> spans, long bytes)
    {
        int tries = 0;
        string direct = null;   // GitHub'ın yönlendirdiği asıl adres: her aralıkta yeniden sorulmaz
        byte[] buf = new byte[1 << 17];
        using (FileStream dst = new FileStream(path, FileMode.OpenOrCreate, FileAccess.Write, FileShare.Read, 1 << 16))
        {
            if (dst.Length > bytes) dst.SetLength(0);
            dst.Position = dst.Length;
            long got = dst.Length;
            done = got;
            Stopwatch sw = Stopwatch.StartNew();
            long mark = got; double markT = 0;
            int i = 0;
            while (got < bytes)
            {
                if (cancel) return;
                while (spans[i].pos + spans[i].end - spans[i].start <= got) i++;
                long from = spans[i].start + got - spans[i].pos, left = spans[i].end - from;
                try
                {
                    HttpWebRequest h = (HttpWebRequest)Req(direct ?? assetUrl);
                    h.AddRange(from, spans[i].end - 1);
                    using (HttpWebResponse resp = (HttpWebResponse)h.GetResponse())
                    {
                        if (resp.StatusCode != HttpStatusCode.PartialContent) throw new InvalidDataException("sunucu aralık vermedi");
                        direct = resp.ResponseUri.AbsoluteUri;
                        using (Stream s = resp.GetResponseStream())
                        {
                            int n;
                            while (left > 0 && (n = s.Read(buf, 0, (int)Math.Min(buf.Length, left))) > 0)
                            {
                                if (cancel) { h.Abort(); return; }
                                dst.Write(buf, 0, n);
                                got += n; left -= n; done = got; tries = 0;
                                double el = sw.Elapsed.TotalSeconds;
                                if (el - markT >= 0.5)
                                {
                                    double sp = (got - mark) / (el - markT);
                                    speed = speed <= 0 ? sp : speed * 0.7 + sp * 0.3;
                                    mark = got; markT = el;
                                }
                            }
                        }
                    }
                    if (left > 0) throw new IOException(L("İndirme yarım kaldı", "Download was cut off"));
                }
                catch (InvalidDataException) { throw; }
                catch (Exception e)
                {
                    if (cancel) return;
                    direct = null;   // imzalı adresin süresi dolmuş olabilir
                    tries++;
                    Log("Parça indirme denemesi " + tries + ": " + e.Message);
                    if (tries >= 4) throw;
                    Thread.Sleep(2000 * tries);
                }
            }
        }
        Log("Parçalar indirildi " + bytes);
    }

    // ================================================================ blok blok güncelleme
    class Blk { public string Sha; public int Size; public int CSize; public long Pack; }
    class FileEnt { public string Name; public long Size; public string Sha; public List<Blk> Blocks = new List<Blk>(); }
    class Src { public string File; public long Off; }
    class Run { public long A, B, Cache; }   // paketin [A, B) aralığı, önbellek dosyasındaki yeri

    static List<FileEnt> ParseManifest(byte[] raw)
    {
        List<FileEnt> o = new List<FileEnt>();
        using (GZipStream g = new GZipStream(new MemoryStream(raw), CompressionMode.Decompress))
        using (StreamReader r = new StreamReader(g, Encoding.UTF8))
        {
            if (r.ReadLine() != "CWM1") throw new InvalidDataException("manifest");
            string l;
            while ((l = r.ReadLine()) != null)
            {
                string[] p = l.Split(new char[] { ' ' }, l.StartsWith("f ") ? 4 : 5);
                if (p[0] == "f") o.Add(new FileEnt { Size = long.Parse(p[1]), Sha = p[2], Name = p[3] });
                else if (p[0] == "b") o[o.Count - 1].Blocks.Add(new Blk { Sha = p[1], Size = int.Parse(p[2]), CSize = int.Parse(p[3]), Pack = long.Parse(p[4]) });
            }
        }
        foreach (FileEnt f in o)
        {
            long t = 0;
            foreach (Blk b in f.Blocks) t += b.Size;
            if (t != f.Size) throw new InvalidDataException("manifest");
        }
        return o;
    }

    static string Hex(byte[] h) { StringBuilder s = new StringBuilder(64); foreach (byte b in h) s.Append(b.ToString("x2")); return s.ToString(); }

    static string BHash(string p)
    {
        using (SHA256 h = SHA256.Create())
        using (FileStream f = new FileStream(p, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete, 1 << 20)) return Hex(h.ComputeHash(f));
    }

    static void BRead(Stream s, byte[] b, int n)
    {
        int g = 0, k;
        while (g < n) { if ((k = s.Read(b, g, n - g)) <= 0) throw new EndOfStreamException(); g += k; }
    }

    // Paketteki [a, b) aralığını out'a yazar; parça dosyası sınırını kendisi geçer. İptalde false. j: paralel indirmenin işi (ilerlemesi yazılır)
    bool FetchRange(long a, long b, Stream dst, Job j)
    {
        byte[] buf = new byte[1 << 17];
        int tries = 0;
        while (a < b)
        {
            int pi = 0; long start = 0;
            while (a >= start + partSizes[pi]) start += partSizes[pi++];
            long end = Math.Min(b, start + partSizes[pi]);
            long was = a;
            string dogru = null;
            try
            {
                lock (direct) direct.TryGetValue(partUrls[pi], out dogru);
                HttpWebRequest h = (HttpWebRequest)Req(dogru ?? partUrls[pi]);
                if (j != null) j.Req = h;
                h.AddRange(a - start, end - start - 1);
                using (HttpWebResponse resp = (HttpWebResponse)h.GetResponse())
                using (Stream src = resp.GetResponseStream())
                {
                    if (resp.StatusCode != HttpStatusCode.PartialContent && !(a == start && end == start + partSizes[pi])) throw new IOException("HTTP " + (int)resp.StatusCode);
                    if (dogru == null) lock (direct) direct[partUrls[pi]] = resp.ResponseUri.AbsoluteUri;
                    int n;
                    while (a < end && (n = src.Read(buf, 0, (int)Math.Min(buf.Length, end - a))) > 0)
                    {
                        if (cancel) return false;
                        dst.Write(buf, 0, n);
                        a += n;
                        if (j != null) j.Got += n;
                        Interlocked.Add(ref done, n);
                        if (j == null) Hizla();
                    }
                }
                if (a < end) throw new IOException(L("İndirme yarım kaldı", "Download was cut off"));
            }
            catch (Exception e)
            {
                if (cancel) return false;
                lock (direct) direct.Remove(partUrls[pi]);   // imzalı adresin süresi dolmuş olabilir
                if (a > was) tries = 0;
                tries++;
                Log("İndirme denemesi " + tries + ": " + e.Message);
                if (tries >= 5) throw;
                Thread.Sleep(1500 * tries);
            }
        }
        return true;
    }

    readonly Dictionary<string, string> direct = new Dictionary<string, string>();   // GitHub'ın yönlendirdiği asıl adresler: her istekte yeniden sorulmaz

    // ---- paralel indirme: aralıklar en çok IS baytlık işlere bölünür, BAG bağlantı sıradaki işi alır (tek bağlantı uzak oyuncuda hattı
    // dolduramıyor). İşlerin ne kadarı indiği önbelleğin yanındaki .map dosyasında durur: duraklatma / kapanma sonrası oradan sürer.
    const int BAG = 8;
    const long IS = 16L << 20;
    class Job { public long A, B, Cache, Got; public volatile HttpWebRequest Req; }

    static List<Job> Jobs(List<Run> runs)
    {
        List<Job> r = new List<Job>();
        foreach (Run s in runs)
            for (long a = s.A; a < s.B; a += IS) r.Add(new Job { A = a, B = Math.Min(s.B, a + IS), Cache = s.Cache + a - s.A });
        return r;
    }

    // Yarım kalan indirmenin durumu; .map yoksa dosya eski launcher'ındır: baştan have baytı iner durumdadır
    static void LoadJobs(string cache, List<Job> jobs)
    {
        long have = File.Exists(cache) ? new FileInfo(cache).Length : 0;
        long[] g = null;
        if (File.Exists(cache + ".map"))
        {
            g = new long[jobs.Count];
            try
            {
                byte[] b = File.ReadAllBytes(cache + ".map");
                if (b.Length == jobs.Count * 8) Buffer.BlockCopy(b, 0, g, 0, b.Length);
            }
            catch (IOException) { }
        }
        for (int i = 0; i < jobs.Count; i++)
        {
            Job j = jobs[i];
            long en = Math.Max(0, Math.Min(j.B - j.A, have - j.Cache));
            j.Got = g == null ? en : Math.Max(0, Math.Min(en, g[i]));
        }
    }

    static void SaveJobs(string cache, List<Job> jobs)
    {
        long[] g = new long[jobs.Count];
        for (int i = 0; i < g.Length; i++) g[i] = Interlocked.Read(ref jobs[i].Got);
        byte[] b = new byte[g.Length * 8];
        Buffer.BlockCopy(g, 0, b, 0, b.Length);
        File.WriteAllBytes(cache + ".map", b);   // yarım yazılırsa boyu tutmaz, baştan iner; yanlış sayı da blok özetinde yakalanır
    }

    // Tamamı indiyse true, duraklatılırsa false. Bir bağlantı denemelerini tüketirse işini bırakıp çekilir, kalanlar sürdürür;
    // hepsi çekilirse hata fırlatılır.
    bool FetchJobs(string cache, List<Job> jobs)
    {
        Queue<Job> sira = new Queue<Job>();
        foreach (Job j in jobs) if (j.Got < j.B - j.A) sira.Enqueue(j);
        if (sira.Count == 0) return true;
        SaveJobs(cache, jobs);   // dosya sıradan dolmaz: boyu artık ilerleme sayılmaz
        Exception hata = null;
        List<Job> suren = new List<Job>();
        List<Thread> ts = new List<Thread>();
        for (int i = Math.Min(BAG, sira.Count); i > 0; i--)
        {
            Thread th = new Thread(delegate ()
            {
                Job j = null;
                try
                {
                    using (FileStream dst = new FileStream(cache, FileMode.OpenOrCreate, FileAccess.Write, FileShare.ReadWrite, 1))   // tamponsuz: Got yazılmış baytı sayar
                        while (!cancel)
                        {
                            lock (sira)
                            {
                                if (sira.Count > 0) { j = sira.Dequeue(); suren.Add(j); }
                                else if (suren.Count == 0) return;
                            }
                            if (j == null) { Thread.Sleep(100); continue; }   // çekilen bağlantının bıraktığı iş olabilir
                            dst.Seek(j.Cache + j.Got, SeekOrigin.Begin);
                            if (!FetchRange(j.A + j.Got, j.B, dst, j)) return;
                            lock (sira) suren.Remove(j);
                            j = null;
                        }
                }
                catch (Exception e)
                {
                    Log("Bir bağlantı çekildi: " + e.Message);
                    lock (sira) { hata = e; if (j != null) { suren.Remove(j); sira.Enqueue(j); } }
                }
            }) { IsBackground = true };
            ts.Add(th);
            th.Start();
        }
        Stopwatch sw = Stopwatch.StartNew();
        double son = 0;
        foreach (Thread th in ts)
            while (!th.Join(200))
            {
                Hizla();
                if (cancel) lock (sira) foreach (Job j in suren) { HttpWebRequest h = j.Req; if (h != null) h.Abort(); }   // ağ okumasında beklemesin
                if (sw.Elapsed.TotalSeconds - son >= 2) { son = sw.Elapsed.TotalSeconds; try { SaveJobs(cache, jobs); } catch (IOException) { } }
            }
        SaveJobs(cache, jobs);
        if (cancel) return false;
        foreach (Job j in jobs) if (j.Got < j.B - j.A) throw hata ?? new IOException(L("İndirme yarım kaldı", "Download was cut off"));
        return true;
    }

    Stopwatch hzS; long hzN; double hzT;
    void Hizla()
    {
        if (hzS == null) { hzS = Stopwatch.StartNew(); hzN = done; hzT = 0; return; }
        double el = hzS.Elapsed.TotalSeconds;
        if (el - hzT < 0.5) return;
        double sp = Math.Max(0, done - hzN) / (el - hzT);
        speed = speed <= 0 ? sp : speed * 0.7 + sp * 0.3;
        hzN = done; hzT = el;
    }

    // Sıkıştırılmış bloğu açar ve parmak izini doğrular; tutmazsa null
    static byte[] Unpack(Blk b, byte[] c, SHA256 sha)
    {
        byte[] d = c;
        if (b.CSize != b.Size)
        {
            d = new byte[b.Size];
            try { using (DeflateStream z = new DeflateStream(new MemoryStream(c), CompressionMode.Decompress)) BRead(z, d, b.Size); }
            catch { return null; }
        }
        return Hex(sha.ComputeHash(d)) == b.Sha ? d : null;
    }

    // Kurulursa true; duraklatılırsa false; hata fırlatılır
    bool UpdateBlocks()
    {
        Directory.CreateDirectory(tmpDir);
        done = 0; total = 1;
        Ui(delegate { st = St.Planning; });
        byte[] raw;
        using (WebResponse resp = Req(manifestUrl).GetResponse())
        using (Stream rs = resp.GetResponseStream())
        using (MemoryStream ms = new MemoryStream()) { rs.CopyTo(ms); raw = ms.ToArray(); }
        if (manifestSha.StartsWith("sha256:"))
            using (SHA256 h = SHA256.Create()) if ("sha256:" + Hex(h.ComputeHash(raw)) != manifestSha.ToLowerInvariant()) throw new IOException(L("İndirme yarım kaldı", "Download was cut off"));
        List<FileEnt> yeni = ParseManifest(raw);
        string root = Path.GetFullPath(dir).TrimEnd('\\') + "\\";
        foreach (FileEnt f in yeni)
            if (!Path.GetFullPath(Path.Combine(dir, f.Name)).StartsWith(root, StringComparison.OrdinalIgnoreCase)) throw new InvalidDataException("manifest");   // klasör dışına yazma
        // elimizdeki bloklar: kurulu sürümün dizini (okurken yine doğrulanır, dosyaya güvenilmez)
        Dictionary<string, Src> elde = new Dictionary<string, Src>();
        Dictionary<string, string> eskiSha = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        if (File.Exists(blocksFile))
        {
            try
            {
                foreach (FileEnt f in ParseManifest(File.ReadAllBytes(blocksFile)))
                {
                    string p = Path.Combine(dir, f.Name);
                    if (!File.Exists(p) || new FileInfo(p).Length != f.Size) continue;
                    eskiSha[f.Name] = f.Sha;
                    long off = 0;
                    foreach (Blk b in f.Blocks) { if (!elde.ContainsKey(b.Sha)) elde[b.Sha] = new Src { File = p, Off = off }; off += b.Size; }
                }
            }
            catch (Exception e) { Log("Kurulu blok dizini okunamadı: " + e.Message); elde.Clear(); eskiSha.Clear(); }
        }
        List<FileEnt> yap = new List<FileEnt>();
        long yaz = 0;
        foreach (FileEnt f in yeni)
        {
            string p = f.Name.Equals("ChakraWarriorsLauncher.exe", StringComparison.OrdinalIgnoreCase) ? Path.GetFullPath(selfExe) : Path.Combine(dir, f.Name);
            bool ayni = File.Exists(p) && new FileInfo(p).Length == f.Size;
            if (ayni) ayni = f.Size < 300L << 20 ? BHash(p) == f.Sha : (eskiSha.ContainsKey(f.Name) && eskiSha[f.Name] == f.Sha);
            if (ayni) { Log(f.Name + " değişmemiş"); continue; }   // değişmeyen exe'ye hiç dokunulmaz
            yap.Add(f);
            yaz += f.Size;
        }
        // eksik blokların paketteki aralıkları; aradaki küçük boşluklar da çekilir (binlerce ayrı istek olmasın)
        List<Blk> eksik = new List<Blk>();
        HashSet<string> gor = new HashSet<string>();
        foreach (FileEnt f in yap) foreach (Blk b in f.Blocks) if (!elde.ContainsKey(b.Sha) && gor.Add(b.Sha)) eksik.Add(b);
        eksik.Sort(delegate (Blk x, Blk y) { return x.Pack.CompareTo(y.Pack); });
        List<Run> runs = new List<Run>();
        foreach (Blk b in eksik)
        {
            Run s = runs.Count > 0 ? runs[runs.Count - 1] : null;
            if (s != null && b.Pack - s.B <= 512 << 10) s.B = Math.Max(s.B, b.Pack + b.CSize);
            else runs.Add(new Run { A = b.Pack, B = b.Pack + b.CSize });
        }
        long ind = 0;
        StringBuilder iz = new StringBuilder(latest);
        foreach (Run s in runs) { s.Cache = ind; ind += s.B - s.A; iz.Append(' ').Append(s.A).Append('-').Append(s.B); }
        string ad;
        using (SHA256 h = SHA256.Create()) ad = "blocks_" + Hex(h.ComputeHash(Encoding.ASCII.GetBytes(iz.ToString()))).Substring(0, 16) + ".part";
        string cache = Path.Combine(tmpDir, ad);
        foreach (string f in Directory.GetFiles(tmpDir)) if (Path.GetFileName(f) != ad && Path.GetFileName(f) != ad + ".map") { try { File.Delete(f); } catch { } }   // başka sürümden yarım kalan
        if (File.Exists(cache) && new FileInfo(cache).Length > ind) File.Delete(cache);
        List<Job> jobs = Jobs(runs);
        LoadJobs(cache, jobs);
        long have = 0;
        foreach (Job j in jobs) have += j.Got;
        Log("Güncelleme: " + yap.Count + " dosya, " + eksik.Count + " blok, " + ind + " bayt inecek (paketin tamamı " + assetSize + "), " + runs.Count + " istek" + (have > 0 ? ", " + have + " bayt zaten inmiş" : ""));
        long need = ind - have + yaz + (64L << 20);
        if (new DriveInfo(Path.GetPathRoot(dir)).AvailableFreeSpace < need)
            throw new Exception(string.Format(L("Diskte yer yok: {0} GB boş alan gerekiyor", "Not enough disk space: {0} GB free space needed"), (need / 1073741824.0).ToString("0.0", new CultureInfo(tr ? "tr-TR" : "en-US"))));
        done = have; total = Math.Max(1, ind); speed = 0; hzS = null;
        Ui(delegate { if (!cancel) st = St.Downloading; });
        if (!FetchJobs(cache, jobs)) return false;   // duraklatıldı: inen kısım durur
        done = 0; total = Math.Max(1, yaz);
        Ui(delegate { st = St.Extracting; });
        List<string[]> staged = new List<string[]>();
        Dictionary<string, FileStream> acik = new Dictionary<string, FileStream>();
        long yazilan = 0; int onarilan = 0;
        try
        {
            using (SHA256 sha = SHA256.Create())
            using (FileStream ch = new FileStream(cache, FileMode.OpenOrCreate, FileAccess.Read, FileShare.Read, 1 << 20))
            {
                foreach (FileEnt f in yap)
                {
                    string target = Path.GetFullPath(Path.Combine(dir, f.Name.Replace('/', '\\')));
                    if (target.Equals(Path.GetFullPath(selfExe), StringComparison.OrdinalIgnoreCase) || f.Name.Equals("ChakraWarriorsLauncher.exe", StringComparison.OrdinalIgnoreCase))
                    {
                        target = Path.GetFullPath(selfExe) + ".new";
                        selfUpdate = true;
                    }
                    Directory.CreateDirectory(Path.GetDirectoryName(target));
                    string tmp = target + ".partial";
                    staged.Add(new string[] { tmp, target });
                    using (FileStream o = new FileStream(tmp, FileMode.Create, FileAccess.Write, FileShare.None, 1 << 20))
                        foreach (Blk b in f.Blocks)
                        {
                            byte[] d = null;
                            Src s;
                            if (elde.TryGetValue(b.Sha, out s))
                            {
                                FileStream e;
                                if (!acik.TryGetValue(s.File, out e)) acik[s.File] = e = new FileStream(s.File, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete, 1 << 20);
                                byte[] x = new byte[b.Size];
                                try { e.Seek(s.Off, SeekOrigin.Begin); BRead(e, x, b.Size); if (Hex(sha.ComputeHash(x)) == b.Sha) d = x; } catch (IOException) { }
                            }
                            else
                            {
                                int lo = 0, hi = runs.Count - 1;
                                while (lo < hi) { int mi = (lo + hi + 1) / 2; if (runs[mi].A <= b.Pack) lo = mi; else hi = mi - 1; }
                                byte[] c = new byte[b.CSize];
                                ch.Seek(runs[lo].Cache + b.Pack - runs[lo].A, SeekOrigin.Begin);
                                BRead(ch, c, b.CSize);
                                d = Unpack(b, c, sha);
                            }
                            for (int k = 0; d == null && k < 3; k++)   // diskte ya da yolda bozulmuş blok: yalnız o blok yeniden iner
                            {
                                onarilan++;
                                using (MemoryStream mm = new MemoryStream())
                                {
                                    if (!FetchRange(b.Pack, b.Pack + b.CSize, mm, null)) throw new OperationCanceledException();
                                    d = Unpack(b, mm.ToArray(), sha);
                                }
                            }
                            if (d == null) throw new Exception(L("İndirilen paket bozuk çıktı, tekrar denersen yeniden indirilecek", "The downloaded package was corrupt; retrying will download it again"));
                            o.Write(d, 0, d.Length);
                            yazilan += d.Length;
                            done = yazilan;
                        }
                }
            }
        }
        catch
        {
            foreach (string[] s in staged) { try { File.Delete(s[0]); } catch { } }
            selfUpdate = false;
            throw;
        }
        finally { foreach (FileStream e in acik.Values) e.Dispose(); }
        if (onarilan > 0) Log(onarilan + " bozuk blok yeniden indirildi");
        byte[] eskiDizin = null;   // yerine koyma sırasında kapanırsa eski dizin yeni dosyayı anlatmasın
        try { if (File.Exists(blocksFile)) { eskiDizin = File.ReadAllBytes(blocksFile); File.Delete(blocksFile); } } catch { }
        try { Commit(staged); }
        catch
        {
            // dosyalar eskisine döndü: dizin de döner, tekrar denemede yine yalnız değişenler iner
            try { if (eskiDizin != null) File.WriteAllBytes(blocksFile, eskiDizin); } catch { }
            selfUpdate = false;
            throw;
        }
        File.WriteAllBytes(blocksFile, raw);
        return true;
    }

    // Çalışan exe silinemez ama adı değiştirilebilir: eskisi .old olur, yenisi yerine konur ve doğrudan açılır.
    // .old dosyasını yeni kopya açılışta siler (CleanOld).
    void SelfRestart()
    {
        st = St.SelfUpdate;
        Log("Launcher kendini güncelliyor");
        string nw = selfExe + ".new", old = selfExe + ".old";
        selfUpdate = false;
        try
        {
            if (File.Exists(old)) File.Delete(old);
            File.Move(selfExe, old);
            try { File.Move(nw, selfExe); }
            catch { File.Move(old, selfExe); throw; }
            ProcessStartInfo p = new ProcessStartInfo(selfExe, AFTER_UPDATE + PassArgs());
            p.WorkingDirectory = dir;
            p.UseShellExecute = false;
            Process.Start(p);
        }
        catch (Exception e)
        {
            // oyun kuruldu, yalnız launcher eski kaldı: oynamaya engel değil
            Log("Launcher yenilenemedi: " + e.Message);
            st = St.Ready;
            Done();
            return;
        }
        System.Windows.Forms.Timer q = new System.Windows.Forms.Timer();
        q.Interval = 300;
        q.Tick += delegate { q.Stop(); Close(); };
        q.Start();
    }

    void CleanOld()
    {
        string old = selfExe + ".old";
        for (int i = 0; i < 20 && File.Exists(old); i++)
        {
            try { File.Delete(old); } catch { Thread.Sleep(500); }
        }
    }

    string PassArgs()
    {
        StringBuilder sb = new StringBuilder();
        foreach (string a in argv) if (!a.StartsWith("--shot") && a != AFTER_UPDATE) sb.Append(" \"" + a + "\"");
        return sb.ToString();
    }

    // sınama: iş bitti (--exit-when-done)
    void Done()
    {
        if (testPlay && st == St.Ready && installed != "" && CmpVer(installed, latest) >= 0) { TryPlay(); return; }
        if (exitWhenDone)
        {
            System.Windows.Forms.Timer q = new System.Windows.Forms.Timer();
            q.Interval = 400;
            q.Tick += delegate
            {
                q.Stop();
                if (shotPath != null) SaveShot(shotPath);
                Log("Sınama bitti: durum " + st + " kurulu '" + installed + "' hata '" + errText + "'");
                Close();
            };
            q.Start();
        }
    }

    // ---------------------------------------------------------------- açılış koruması
    // 2026-12-29: çok eski sürücüde (AMD Vega 11, Vulkan 1.1.101) gölgelendiriciler kurulamıyor, oyun kendi koduna gelmeden
    // kapanıyor; oyunun içindeki koruma (_driver_guard) hiç çalışamıyor. Launcher açılışı izler: Vulkan'da ekran kartı hatasıyla
    // kapanırsa DirectX 12, o da olmazsa DirectX 11 ile dener; hiçbiri açılmazsa seçimi geri alır ve sürücü güncelleme ekranını gösterir.
    const int WATCH_SEC = 90;
    const string DRV_KEY = "rendering_device/driver.windows", DRV_MARK = "launcher_d3d12";
    // DirectX 11: motorun uyumluluk çizicisi + ANGLE (oyunun game.gd _drv_cfg ile aynı anahtarlar)
    const string DX11_KEY = "renderer/rendering_method", ANGLE_KEY = "gl_compatibility/driver.windows";
    static readonly string[] GPU_ERR = { "creating module for shader stage", "Parameter \"shader\" is null", "VkResult", "VK_ERROR", "vkCreate", "D3D12", "Direct3D 12", "CreateDevice", "ANGLE", "EGL", "OpenGL" };
    Process game;
    DateTime gameStart;
    bool triedOther = false;
    readonly List<int> tried = new List<int>();   // bu açılış denemesinde kapanan sürücüler
    string gpuVendor = "";
    System.Windows.Forms.Timer watch;

    string ReadGameLog()
    {
        try
        {
            if (!File.Exists(gameLog) || File.GetLastWriteTimeUtc(gameLog) < gameStart.AddSeconds(-2)) return "";
            using (FileStream f = new FileStream(gameLog, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete))
            using (StreamReader r = new StreamReader(f, Encoding.UTF8))
            {
                char[] buf = new char[1 << 20];   // açılış hataları başta; uzun kayıt belleğe alınmaz
                int n = r.ReadBlock(buf, 0, buf.Length);
                return new string(buf, 0, n);
            }
        }
        catch { return ""; }
    }

    static bool GameReached(string log) { return log.Contains("YUKLEME ") || log.Contains("Sürüm "); }

    void WatchGame()
    {
        if (watch != null) watch.Stop();
        watch = new System.Windows.Forms.Timer();
        watch.Interval = 1000;
        watch.Tick += delegate
        {
            bool exited;
            try { exited = game.HasExited; } catch { exited = false; }
            double sec = (DateTime.UtcNow - gameStart).TotalSeconds;
            if (!exited)
            {
                if (sec > 1.5 && Visible) Hide();
                if (sec > WATCH_SEC || GameReached(ReadGameLog())) { watch.Stop(); Close(); }
                return;
            }
            watch.Stop();
            if (GameRunning()) { Close(); return; }   // kapanan ikinci kopyaydı ya da oyun kendini yeniden başlattı: çökme değil
            string log = ReadGameLog();
            bool gpu = false;
            if (!GameReached(log))
                foreach (string line in log.Split('\n'))
                    if (!line.Contains("Using Device"))   // motorun olağan başlığı "D3D12 12_0 - ... Using Device #0" / "OpenGL API ... Using Device: ..." hata değil
                        foreach (string k in GPU_ERR) if (line.Contains(k)) gpu = true;
            if (!gpu) { Close(); return; }
            GpuCrash(log);
        };
        watch.Start();
    }

    void GpuCrash(string log)
    {
        string head = log.Substring(0, Math.Min(600, log.Length)).ToUpperInvariant();
        gpuVendor = head.Contains("NVIDIA") ? "nvidia" : head.Contains("INTEL") ? "intel" : head.Contains("AMD") || head.Contains("RADEON") ? "amd" : gpuVendor;
        int cur = DrvSelected();
        if (!tried.Contains(cur)) tried.Add(cur);
        for (int k = 0; k < 3; k++)
        {
            if (tried.Contains(k)) continue;   // sırayla: Vulkan, DirectX 12, DirectX 11 (denenmemiş ilk sürücü)
            triedOther = true;
            Log("Oyun açılışta ekran kartı hatasıyla kapandı (" + DrvName(cur) + "): " + DrvName(k) + " ile deneniyor");
            if (SetDrv(k)) { Play(); return; }
            break;
        }
        Log("Oyun hiçbir sürücüyle açılmadı: ekran kartı sürücüsü güncellenmeli");
        SetDrv(0);   // sürücü güncellenince yeniden Vulkan ile açılsın
        tried.Clear();
        triedOther = false;
        st = St.GpuFail;
        Show();
        WindowState = FormWindowState.Normal;
        Activate();
        Done();
    }

    string OverridePath() { return Path.Combine(dir, "override.cfg"); }

    int DrvSelected()
    {
        int d = 0;
        try
        {
            if (File.Exists(OverridePath()))
                foreach (string l in File.ReadAllLines(OverridePath()))
                {
                    if (l.Trim().StartsWith(DX11_KEY + "=") && l.Contains("gl_compatibility")) return 2;
                    if (l.Trim().StartsWith(DRV_KEY + "=") && l.Contains("d3d12")) d = 1;
                }
        }
        catch { }
        return d;
    }

    // override.cfg'deki öteki seçimlere dokunmadan sürücü satırlarını yazar / siler. [chakra] işareti (yalnız DirectX 12) oyuna
    // "bu seçimi launcher yaptı" der.
    bool SetDrv(int want)
    {
        try
        {
            string path = OverridePath();
            List<string> o = new List<string>();
            if (File.Exists(path))
                foreach (string l in File.ReadAllLines(path))
                {
                    string s = l.Trim();
                    if (!s.StartsWith(DRV_KEY + "=") && !s.StartsWith(DX11_KEY + "=") && !s.StartsWith(ANGLE_KEY + "=")
                        && !s.StartsWith(DRV_MARK + "=") && s != "[chakra]"
                        && !(want == 2 && s.StartsWith("driver/threads/thread_model="))) o.Add(l);   // DirectX 11 tek çekirdekle çizer
                }
            if (want > 0)
            {
                int i = o.FindIndex(delegate(string l) { return l.Trim() == "[rendering]"; });
                if (i < 0) { o.Add("[rendering]"); i = o.Count - 1; }
                if (want == 1)
                {
                    o.Insert(i + 1, DRV_KEY + "=\"d3d12\"");
                    o.Add("[chakra]");
                    o.Add(DRV_MARK + "=true");
                }
                else
                {
                    o.Insert(i + 1, DX11_KEY + "=\"gl_compatibility\"");
                    o.Insert(i + 2, ANGLE_KEY + "=\"opengl3_angle\"");
                }
            }
            if (!o.Exists(delegate(string l) { return l.Contains("="); })) File.Delete(path);
            else File.WriteAllLines(path, o.ToArray(), new UTF8Encoding(false));
            drv = want;
            return true;
        }
        catch (Exception e) { Log("override.cfg yazılamadı: " + e.Message); return false; }
    }

    static string DrvName(int d) { return d == 2 ? "DirectX 11" : d == 1 ? "DirectX 12" : "Vulkan"; }

    bool DrvEnabled() { return st != St.Launching && st != St.SelfUpdate; }

    // oyuncunun kendi seçimi: bir sonraki "Oyna"da geçerli
    void SwitchDriver(int step)
    {
        if (!SetDrv((drv + step + 3) % 3)) return;
        tried.Clear();
        Log("Oyuncu çizim sürücüsünü seçti: " + DrvName(drv));
        if (st == St.GpuFail) st = St.Ready;   // öbür sürücüyle hemen oynayabilsin
    }

    void DriverPage()
    {
        string url = gpuVendor == "nvidia" ? "https://www.nvidia.com/en-us/drivers/"
            : gpuVendor == "intel" ? "https://www.intel.com/content/www/us/en/download-center/home.html"
            : gpuVendor == "amd" ? "https://www.amd.com/en/support/download/drivers.html"
            : "https://www.google.com/search?q=graphics+driver+download";
        try { Process.Start(url); } catch { }
        st = St.Ready;   // güncelledikten sonra buradan yeniden oynayabilsin
    }

    // ---------------------------------------------------------------- eski sürücü uyarısı
    // Oyun açılmadan önce ekran kartı sürücüsünün tarihi okunur. Çöktüğü bilinen sürücü (Vega 11, Vulkan 1.1.101) 2019'dan; sınır 2021 başı.
    // Yalnız uyarır: "Yine de oyna" denince bu sürücü sürümü için bir daha sorulmaz (yeni sürücüsü çıkmayan eski kartlar takılmasın).
    static readonly DateTime DRIVER_MIN = new DateTime(2021, 1, 1);
    string testGpu = "", oldGpu = "", oldDrv = "";
    DateTime oldDate;
    RectangleF rAnyway = new RectangleF(W - 330, H - 34, 290, 24);

    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    struct DISPLAY_DEVICE
    {
        public int cb;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 32)] public string DeviceName;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 128)] public string DeviceString;
        public int StateFlags;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 128)] public string DeviceID;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 128)] public string DeviceKey;
    }
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern bool EnumDisplayDevices(string dev, int i, ref DISPLAY_DEVICE d, int flags);

    string DriverAckPath() { return Path.Combine(dir, "launcher_driver.txt"); }

    // Takılı gerçek kartların HEPSİ eski sürücülüyse true (biri güncelse motor onu seçebilir). Okunamayan bilgi uyarı üretmez.
    bool DriverOld()
    {
        try
        {
            List<string[]> cards = new List<string[]>();   // kimlik, ad, sürücü sürümü, tarih (AA-GG-YYYY)
            if (testGpu != "") foreach (string c in testGpu.Split(';')) cards.Add(c.Split('|'));
            else
            {
                List<string> present = new List<string>();   // kayıt defterinde sökülmüş kartlar da durur: yalnız takılı olanlar
                DISPLAY_DEVICE d = new DISPLAY_DEVICE();
                d.cb = Marshal.SizeOf(d);
                for (int i = 0; EnumDisplayDevices(null, i, ref d, 0); i++)
                {
                    present.Add((d.DeviceID ?? "").ToUpperInvariant());
                    d.cb = Marshal.SizeOf(d);
                }
                using (RegistryKey k = Registry.LocalMachine.OpenSubKey(@"SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"))
                    foreach (string n in k.GetSubKeyNames())
                    {
                        if (n.Length != 4) continue;   // "Properties" okunamaz
                        using (RegistryKey c = k.OpenSubKey(n))
                        {
                            string id = Convert.ToString(c.GetValue("MatchingDeviceId")).ToUpperInvariant();
                            if (id != "" && present.Exists(delegate(string x) { return x.StartsWith(id); }))
                                cards.Add(new string[] { id, Convert.ToString(c.GetValue("DriverDesc")), Convert.ToString(c.GetValue("DriverVersion")), Convert.ToString(c.GetValue("DriverDate")) });
                        }
                    }
            }
            oldGpu = "";
            foreach (string[] c in cards)
            {
                string v = c[0].Contains("VEN_1002") ? "amd" : c[0].Contains("VEN_10DE") ? "nvidia" : c[0].Contains("VEN_8086") ? "intel" : "";
                if (v == "") continue;   // sanal ekran / uzak masaüstü
                DateTime dt;
                if (!DateTime.TryParseExact(c[3], "M-d-yyyy", CultureInfo.InvariantCulture, DateTimeStyles.None, out dt)) return false;
                Log("Ekran kartı " + c[1] + ", sürücü " + c[2] + " (" + dt.ToString("yyyy-MM-dd") + ")");
                if (dt >= DRIVER_MIN) return false;
                oldGpu = c[1]; oldDrv = c[2]; oldDate = dt; gpuVendor = v;
            }
            if (oldGpu == "") return false;
            return !File.Exists(DriverAckPath()) || File.ReadAllText(DriverAckPath()).Trim() != oldDrv;
        }
        catch (Exception e) { Log("Sürücü bilgisi okunamadı: " + e.Message); return false; }
    }

    void TryPlay()
    {
        if (File.Exists(gameExe) && DriverOld())
        {
            Log("Sürücü eski: uyarı gösterildi");
            st = St.OldDriver;
            Done();
            return;
        }
        Play();
    }

    void PlayAnyway()
    {
        try { File.WriteAllText(DriverAckPath(), oldDrv); } catch { }
        Log("Eski sürücüyle yine de oynanıyor");
        Play();
    }

    void Play()
    {
        if (!File.Exists(gameExe)) return;
        try
        {
            ProcessStartInfo p = new ProcessStartInfo(gameExe);
            p.WorkingDirectory = dir;
            p.UseShellExecute = true;
            gameStart = DateTime.UtcNow;
            game = Process.Start(p);
            Log("Oyun başlatıldı " + installed);
            st = St.Launching;
            if (game != null) { WatchGame(); return; }
            System.Windows.Forms.Timer q = new System.Windows.Forms.Timer();
            q.Interval = 1500;
            q.Tick += delegate { q.Stop(); Close(); };
            q.Start();
        }
        catch (Exception e) { errText = e.Message; st = St.Error; }
    }

    void Primary()
    {
        switch (st)
        {
            case St.Ready:
                if (installed != "" && (latest == "" || CmpVer(installed, latest) >= 0)) TryPlay();
                else if (latest != "") BeginUpdate();
                break;
            case St.Offline: TryPlay(); break;
            case St.GpuFail:
            case St.OldDriver: DriverPage(); break;
            case St.Downloading: cancel = true; st = St.Paused; Log("İndirme durduruldu"); break;
            case St.Paused: StartDownload(); break;
            case St.WaitGame: break;
            case St.Error:
                if (latest != "") BeginUpdate();
                else { st = St.Checking; new Thread(CheckThread) { IsBackground = true }.Start(); }
                break;
        }
    }

    // ================================================================ çizim
    string StatusText()
    {
        switch (st)
        {
            case St.Checking: return L("Güncellemeler denetleniyor...", "Checking for updates...");
            case St.Ready:
                if (installed != "" && (latest == "" || CmpVer(installed, latest) >= 0)) return L("Oyun güncel", "Game is up to date");
                return installed == "" ? L("Oyun kurulu değil", "Game is not installed") : L("Yeni sürüm var: ", "New version available: ") + latest;
            case St.WaitGame: return L("Oyun açık: kapatınca güncelleme başlayacak", "The game is running: the update starts when you close it");
            case St.Downloading: return (installed == "" ? L("İndiriliyor ", "Downloading ") : L("Güncelleniyor ", "Updating to ")) + latest;
            case St.Planning: return L("Değişen dosyalar bulunuyor...", "Finding changed files...");
            case St.Paused: return L("İndirme durduruldu", "Download paused");
            case St.Extracting: return L("Dosyalar yerleştiriliyor...", "Installing files...");
            case St.Error: return L("Bir sorun çıktı", "Something went wrong");
            case St.Offline: return L("Güncelleme denetlenemedi", "Could not check for updates");
            case St.Launching: return triedOther ? L(DrvName(drv) + " ile deneniyor...", "Trying with " + DrvName(drv) + "...") : L("Oyun açılıyor...", "Starting the game...");
            case St.GpuFail: return L("Ekran kartı sürücün çok eski olabilir", "Your graphics driver may be outdated");
            case St.OldDriver: return L("Önce ekran kartı sürücünü güncelle", "Update your graphics driver first");
            case St.SelfUpdate: return L("Launcher güncellendi, yeniden açılıyor...", "Launcher updated, restarting...");
        }
        return "";
    }

    string DetailText()
    {
        string iv = installed == "" ? "—" : installed;
        string lv = latest == "" ? "—" : latest;
        if (hover == "drv" && DrvEnabled())
            return L("Oyun açılmıyorsa, çöküyorsa ya da görüntü bozuksa başka bir çizim sürücüsünü dene. Bir sonraki açılışta geçerli olur.",
                "If the game won't start, crashes or looks broken, try another graphics API. Applies the next time you play.");
        switch (st)
        {
            case St.Downloading:
            case St.Paused:
            {
                CultureInfo ci = new CultureInfo(tr ? "tr-TR" : "en-US");
                string s = (done / 1048576.0).ToString("0", ci) + " / " + (total / 1048576.0).ToString("0", ci) + " MB";
                if (st == St.Downloading && speed > 1)
                {
                    double left = (total - done) / speed;
                    s += "   ·   " + (speed / 1048576.0).ToString("0.0", ci) + L(" MB/sn", " MB/s") + "   ·   " + Dur(left) + L(" kaldı", " left");
                }
                return s;
            }
            case St.Planning:
            case St.Extracting: return ((done * 100) / Math.Max(1, total)) + "%";
            case St.Error: return errText;
            case St.GpuFail: return L("Oyun ekran kartı hatasıyla açılamadı. Güncel sürücüyü kurup bilgisayarı yeniden başlat, sonra tekrar dene.", "The game could not start because of a graphics error. Install the latest driver, restart your PC, then try again.");
            case St.OldDriver:
            {
                string my = oldDate.ToString("MM.yyyy", CultureInfo.InvariantCulture);
                return oldGpu + L(": sürücün çok eski (" + my + "). Oyun açılmayabilir ya da çökebilir. Yeni sürücüyü kurup bilgisayarı yeniden başlat.",
                    ": your driver is very old (" + my + "). The game may crash or fail to start. Install the latest driver and restart your PC.");
            }
            case St.Offline: return L("İnternet bağlantını kontrol et. Kurulu sürümü oynayabilirsin.", "Check your internet connection. You can still play the installed version.") + "  (" + iv + ")";
        }
        return L("Kurulu sürüm: ", "Installed: ") + iv + "     " + L("En yeni: ", "Latest: ") + lv;
    }

    static string Dur(double s)
    {
        if (s < 0 || double.IsInfinity(s) || double.IsNaN(s)) return "--";
        int x = (int)s;
        return x >= 3600 ? (x / 3600) + ":" + ((x / 60) % 60).ToString("00") + ":" + (x % 60).ToString("00") : (x / 60) + ":" + (x % 60).ToString("00");
    }

    string BtnText()
    {
        switch (st)
        {
            case St.Checking:
            case St.Planning: return "...";
            case St.Ready:
                if (installed != "" && (latest == "" || CmpVer(installed, latest) >= 0)) return L("OYNA", "PLAY");
                return installed == "" ? L("YÜKLE", "INSTALL") : L("GÜNCELLE", "UPDATE");
            case St.Offline: return L("OYNA", "PLAY");
            case St.Downloading: return L("DURDUR", "PAUSE");
            case St.Paused: return L("DEVAM ET", "RESUME");
            case St.WaitGame: return L("BEKLENİYOR", "WAITING");
            case St.Extracting: return L("KURULUYOR", "INSTALLING");
            case St.Error: return L("TEKRAR DENE", "RETRY");
            case St.Launching: return L("AÇILIYOR", "STARTING");
            case St.GpuFail:
            case St.OldDriver: return L("SÜRÜCÜ İNDİR", "GET DRIVER");
            case St.SelfUpdate: return "...";
        }
        return "";
    }

    bool BtnEnabled()
    {
        return st == St.Ready || st == St.Offline || st == St.Downloading || st == St.Paused || st == St.Error || st == St.GpuFail || st == St.OldDriver;
    }

    static readonly Color RED = Color.FromArgb(204, 41, 28);
    static readonly Color CREAM = Color.FromArgb(242, 232, 214);
    static readonly Color MUTED = Color.FromArgb(160, 150, 138);
    static readonly Color GOLD = Color.FromArgb(214, 178, 110);
    static readonly Color ORANGE = Color.FromArgb(242, 128, 30);    // Konoha turuncusu
    static readonly Color INK = Color.FromArgb(46, 34, 26);         // parşömen mürekkebi
    static readonly Color PAPER = Color.FromArgb(236, 222, 190);
    static readonly Color WOOD = Color.FromArgb(92, 52, 30);

    // parşömen kâğıdı: düz krem + lif + kenar sararması (boyalı, sade)
    Bitmap MakePaper(int w, int h)
    {
        Bitmap b = new Bitmap(w, h);
        using (Graphics g = Graphics.FromImage(b))
        {
            g.SmoothingMode = SmoothingMode.AntiAlias;
            using (SolidBrush br = new SolidBrush(PAPER)) g.FillRectangle(br, 0, 0, w, h);
            Random rnd = new Random(17);
            for (int i = 0; i < 26; i++)
            {
                float x = (float)rnd.NextDouble() * w, y = (float)rnd.NextDouble() * h, r = 30 + (float)rnd.NextDouble() * 90;
                using (SolidBrush br = new SolidBrush(Color.FromArgb(7, 150, 110, 60))) g.FillEllipse(br, x - r, y - r * 0.6f, r * 2, r * 1.2f);
            }
            for (int i = 0; i < 260; i++)
            {
                float x = (float)rnd.NextDouble() * w, y = (float)rnd.NextDouble() * h, l = 4 + (float)rnd.NextDouble() * 14, a = (float)(rnd.NextDouble() * Math.PI);
                using (Pen p = new Pen(Color.FromArgb(22, 120, 90, 50), 0.7f)) g.DrawLine(p, x, y, x + (float)Math.Cos(a) * l, y + (float)Math.Sin(a) * l);
            }
            using (LinearGradientBrush lg = new LinearGradientBrush(new RectangleF(0, 0, 24, h), Color.FromArgb(70, 150, 100, 40), Color.FromArgb(0, 150, 100, 40), 0f)) g.FillRectangle(lg, 0, 0, 24, h);
            using (LinearGradientBrush lg = new LinearGradientBrush(new RectangleF(w - 24, 0, 24, h), Color.FromArgb(0, 150, 100, 40), Color.FromArgb(70, 150, 100, 40), 0f)) g.FillRectangle(lg, w - 24, 0, 24, h);
        }
        return b;
    }

    // parşömen sopası: koyu ahşap silindir + uçlarda altın başlık
    static void Roller(Graphics g, float x, float y, float w)
    {
        if (rollerImg != null) { g.DrawImage(rollerImg, new RectangleF(x - 12, y - 5, w + 24, 24)); return; }
        RectangleF r = new RectangleF(x, y, w, 14);
        using (LinearGradientBrush lg = new LinearGradientBrush(r, Color.FromArgb(130, 80, 46), Color.FromArgb(58, 30, 16), 90f)) g.FillRectangle(lg, r);
        using (Pen p = new Pen(Color.FromArgb(150, 255, 220, 170), 1f)) g.DrawLine(p, x + 2, y + 3, x + w - 2, y + 3);
        foreach (float cx in new float[] { x - 10, x + w })
        {
            RectangleF c = new RectangleF(cx, y - 2, 10, 18);
            using (LinearGradientBrush lg = new LinearGradientBrush(c, Color.FromArgb(236, 196, 112), Color.FromArgb(150, 104, 40), 90f)) g.FillRectangle(lg, c);
        }
    }

    // kâğıt tılsım (ofuda) düğme: krem kâğıt, kırmızı mürekkep çerçeve, sol uçta mühür
    void Ofuda(Graphics g, RectangleF r, bool en, bool hv)
    {
        using (SolidBrush b = new SolidBrush(Color.FromArgb(110, 0, 0, 0))) g.FillRectangle(b, r.X + 3, r.Y + 5, r.Width, r.Height);
        if (paper != null) g.DrawImage(paper, r, new RectangleF(40, 40, r.Width, r.Height), GraphicsUnit.Pixel);
        if (!en) using (SolidBrush b = new SolidBrush(Color.FromArgb(120, 60, 56, 52))) g.FillRectangle(b, r);
        if (hv) using (SolidBrush b = new SolidBrush(Color.FromArgb(60, ORANGE))) g.FillRectangle(b, r);
        Color ink = en ? (hv ? Color.FromArgb(214, 70, 20) : RED) : Color.FromArgb(150, 120, 100);
        using (Pen p = new Pen(ink, 2.4f)) g.DrawRectangle(p, r.X + 6, r.Y + 6, r.Width - 12, r.Height - 12);
        using (Pen p = new Pen(Color.FromArgb(150, ink), 1f)) g.DrawRectangle(p, r.X + 10, r.Y + 10, r.Width - 20, r.Height - 20);
        RectangleF sl = new RectangleF(r.X + 18, r.Y + (r.Height - 36) / 2, 36, 36);
        using (SolidBrush b = new SolidBrush(Color.FromArgb(en ? 230 : 120, ink))) g.FillRectangle(b, sl);
        StringFormat cf = new StringFormat { Alignment = StringAlignment.Center, LineAlignment = StringAlignment.Center };
        using (SolidBrush b = new SolidBrush(PAPER)) g.DrawString("忍", fSeal, b, sl, cf);
    }

    // kuru fırça darbesi: üst üste ince, boyu ve tonu değişen çizgiler (oyundaki kırmızı fırça çizgileri gibi)
    static void Brush(Graphics g, RectangleF r, Color c, int seed, float fill)
    {
        if (fill <= 0) return;
        Random rnd = new Random(seed);
        float step = 1.2f;
        int rows = Math.Max(2, (int)(r.Height / step));
        float wFull = r.Width * Math.Min(1f, fill);
        for (int i = 0; i < rows; i++)
        {
            float v = (i + 0.5f) / rows;
            float edge = (float)Math.Sin(v * Math.PI);           // kenarlarda kısa
            float x0 = r.X + (float)rnd.NextDouble() * 10f * (1.2f - edge);
            float x1 = r.X + wFull * (0.86f + 0.14f * edge) - (float)rnd.NextDouble() * wFull * 0.07f;
            if (x1 <= x0) continue;
            int a = (int)(c.A * (0.55 + 0.45 * rnd.NextDouble()) * (0.6 + 0.4 * edge));
            using (Pen p = new Pen(Color.FromArgb(Math.Min(255, a), c), step * 1.25f))
                g.DrawLine(p, x0, r.Y + i * step, x1, r.Y + i * step);
            // kuyruk: ince lifler darbenin sonundan taşar
            if (rnd.NextDouble() < 0.18)
                using (Pen p = new Pen(Color.FromArgb(Math.Min(255, a / 2), c), 0.8f))
                    g.DrawLine(p, x1, r.Y + i * step, x1 + (float)rnd.NextDouble() * 26f * Math.Min(1f, fill), r.Y + i * step);
        }
    }

    static GraphicsPath Round(RectangleF r, float rad)
    {
        GraphicsPath p = new GraphicsPath();
        float d = rad * 2;
        p.AddArc(r.X, r.Y, d, d, 180, 90);
        p.AddArc(r.Right - d, r.Y, d, d, 270, 90);
        p.AddArc(r.Right - d, r.Bottom - d, d, d, 0, 90);
        p.AddArc(r.X, r.Bottom - d, d, d, 90, 90);
        p.CloseFigure();
        return p;
    }

    protected override void OnPaint(PaintEventArgs e)
    {
        Render(e.Graphics);
    }

    void Render(Graphics g)
    {
        g.SmoothingMode = SmoothingMode.AntiAlias;
        g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;
        g.InterpolationMode = InterpolationMode.HighQualityBicubic;
        g.ScaleTransform(sc, sc);
        // arka plan + okunurluk için sol ve alt karartma
        if (bg != null) g.DrawImage(bg, 0, 0, W, H);
        using (LinearGradientBrush lg = new LinearGradientBrush(new RectangleF(0, 0, 720, H), Color.FromArgb(120, 40, 26, 14), Color.FromArgb(0, 40, 26, 14), 0f))
            g.FillRectangle(lg, 0, 0, 720, H);
        using (LinearGradientBrush lg = new LinearGradientBrush(new RectangleF(0, H - 230, W, 231), Color.FromArgb(0, 40, 26, 14), Color.FromArgb(200, 40, 26, 14), 90f))
            g.FillRectangle(lg, 0, H - 230, W, 231);
        using (Pen p = new Pen(Color.FromArgb(90, ORANGE), 1.5f)) g.DrawRectangle(p, 0.75f, 0.75f, W - 1.5f, H - 1.5f);
        if (paper == null) paper = MakePaper(420, 520);

        // başlık (yükleme ekranıyla aynı düzen)
        if (hitaiImg != null) g.DrawImage(hitaiImg, 58, 22, 150, 60);
        else using (SolidBrush b = new SolidBrush(ORANGE)) g.DrawString("忍 の 道", fSeal, b, 62, 58);
        using (SolidBrush b = new SolidBrush(Color.FromArgb(150, 30, 18, 8))) g.DrawString("CHAKRA WARRIORS", fTitle, b, 57, 80);   // yumuşak gölge
        using (SolidBrush b = new SolidBrush(CREAM)) g.DrawString("CHAKRA WARRIORS", fTitle, b, 54, 76);
        Brush(g, new RectangleF(64, 150, 230, 11), Color.FromArgb(235, ORANGE), 7, 1f);
        using (SolidBrush b = new SolidBrush(CREAM)) g.DrawString(L("Açık dünya ninja oyunu", "Open-world ninja game"), fTag, b, 64, 170);

        // pencere düğmeleri
        WinBtn(g, rMin, "min");
        WinBtn(g, rClose, "close");

        PaintNotes(g);

        // durum + ilerleme
        float y = H - 168;
        using (SolidBrush b = new SolidBrush(st == St.Error || st == St.GpuFail || st == St.OldDriver ? Color.FromArgb(240, 120, 100) : CREAM)) g.DrawString(StatusText(), fStatus, b, 60, y);
        bool busy = st == St.Checking || st == St.Planning || st == St.Extracting || st == St.Downloading || st == St.WaitGame || st == St.Launching || st == St.SelfUpdate;
        if (busy) Enso(g, new PointF(48, y + 17), 9f);
        RectangleF bar = new RectangleF(62, y + 44, 600, 12);
        using (Pen p = new Pen(Color.FromArgb(70, CREAM), 1f)) g.DrawLine(p, bar.X, bar.Bottom - 2, bar.Right, bar.Bottom - 2);
        float frac = 0;
        if (st == St.Downloading || st == St.Paused || st == St.Planning || st == St.Extracting) frac = (float)done / Math.Max(1, total);
        else if (st == St.Ready && installed != "" && latest != "" && CmpVer(installed, latest) >= 0) frac = 1f;
        else if (st == St.Launching) frac = 1f;
        if (st == St.Checking || st == St.WaitGame)
        {
            // belirsiz: kısa bir fırça darbesi bar boyunca gidip gelir
            float pos = (float)(0.5 + 0.5 * Math.Sin(t * 2.2));
            Brush(g, new RectangleF(bar.X + pos * (bar.Width - 120), bar.Y, 120, bar.Height), Color.FromArgb(200, ORANGE), 3, 1f);
        }
        else Brush(g, bar, Color.FromArgb(235, ORANGE), 11, frac);
        using (SolidBrush b = new SolidBrush(MUTED))
        {
            RectangleF dr = new RectangleF(62, y + 64, 660, 40);
            g.DrawString(DetailText(), fDetail, b, dr);
        }

        // alt bağlantılar
        Link(g, rFolder, L("Oyun klasörü", "Game folder"), "folder");
        Link(g, rGit, "GitHub", "git");
        CoffeeLink(g);
        DriverPicker(g);

        // ana düğme: kâğıt tılsım (ofuda)
        bool en = BtnEnabled();
        bool hv = en && hover == "btn";
        RectangleF br = rBtn;
        if (hv && mouseDown) br.Offset(0, 1.5f);
        Ofuda(g, br, en, hv);
        StringFormat cf = new StringFormat { Alignment = StringAlignment.Center, LineAlignment = StringAlignment.Center };
        RectangleF tr2 = new RectangleF(br.X + 50, br.Y, br.Width - 56, br.Height);
        using (SolidBrush b = new SolidBrush(en ? INK : Color.FromArgb(120, 100, 90)))
            g.DrawString(BtnText(), fBtn, b, tr2, cf);
        if (st == St.OldDriver)
            using (Font f = new Font(fSmall, hover == "anyway" ? FontStyle.Underline : FontStyle.Regular))
            using (SolidBrush b = new SolidBrush(hover == "anyway" ? Color.White : CREAM)) g.DrawString(L("Yine de oyna", "Play anyway"), f, b, rAnyway, cf);
    }

    // ◀ Vulkan / DirectX 12 / DirectX 11 ▶
    void DriverPicker(Graphics g)
    {
        bool en = DrvEnabled(), hv = en && hover == "drv";
        using (StringFormat m = new StringFormat { Alignment = StringAlignment.Center, LineAlignment = StringAlignment.Center })
        using (StringFormat l = new StringFormat { LineAlignment = StringAlignment.Center })
        using (SolidBrush lb = new SolidBrush(en ? CREAM : MUTED))
        using (SolidBrush vb = new SolidBrush(!en ? MUTED : hv ? Color.White : GOLD))
        {
            g.DrawString(L("Çizim sürücüsü", "Graphics API"), fSmall, lb, new RectangleF(rDrv.X, rDrv.Y, rDrvL.X - rDrv.X, rDrv.Height), l);
            g.DrawString(DrvName(drv), fNoteSub, vb, new RectangleF(rDrvL.Right, rDrv.Y, rDrvR.X - rDrvL.Right, rDrv.Height), m);
        }
        foreach (bool right in new bool[] { false, true })
        {
            RectangleF r = right ? rDrvR : rDrvL;
            float cx = r.X + r.Width / 2, cy = r.Y + r.Height / 2, d = right ? 4.5f : -4.5f;
            using (SolidBrush b = new SolidBrush(!en ? MUTED : r.Contains(mouse) ? Color.White : ORANGE))
                g.FillPolygon(b, new PointF[] { new PointF(cx + d, cy), new PointF(cx - d, cy - 6), new PointF(cx - d, cy + 6) });
        }
    }

    // destek bağlantısı: turuncu fincan + yazı (en altta)
    void CoffeeLink(Graphics g)
    {
        bool hv = hover == "coffee";
        RectangleF r = rCoffee;
        using (GraphicsPath gp = Round(r, 12f))
        using (SolidBrush b = new SolidBrush(Color.FromArgb(hv ? 255 : 225, ORANGE))) g.FillPath(b, gp);
        float cx = r.X + 13, cy = r.Y + 8;
        using (SolidBrush b = new SolidBrush(Color.FromArgb(255, 252, 244))) g.FillRectangle(b, cx, cy + 2, 11, 10);
        using (Pen p = new Pen(Color.FromArgb(255, 252, 244), 1.6f)) g.DrawArc(p, cx + 9, cy + 4, 6, 6, -90, 180);
        using (Pen p = new Pen(Color.FromArgb(180, 255, 252, 244), 1.2f)) { g.DrawLine(p, cx + 3, cy, cx + 4, cy - 3); g.DrawLine(p, cx + 7, cy, cx + 8, cy - 3); }
        using (SolidBrush b = new SolidBrush(Color.FromArgb(40, 22, 10))) g.DrawString("Buy Me a Coffee", fNoteSub, b, r.X + 36, r.Y + 5);
    }

    void WinBtn(Graphics g, RectangleF r, string id)
    {
        bool hv = hover == id;
        if (hv) using (SolidBrush b = new SolidBrush(id == "close" ? Color.FromArgb(220, ORANGE) : Color.FromArgb(60, 255, 255, 255))) g.FillRectangle(b, r);
        using (Pen p = new Pen(hv ? Color.White : CREAM, 1.4f))
        {
            float cx = r.X + r.Width / 2, cy = r.Y + r.Height / 2;
            if (id == "close") { g.DrawLine(p, cx - 6, cy - 6, cx + 6, cy + 6); g.DrawLine(p, cx + 6, cy - 6, cx - 6, cy + 6); }
            else g.DrawLine(p, cx - 7, cy, cx + 7, cy);
        }
    }

    void Link(Graphics g, RectangleF r, string text, string id)
    {
        using (SolidBrush b = new SolidBrush(hover == id ? Color.White : CREAM)) g.DrawString(text, fSmall, b, r.X, r.Y);
        if (hover == id)
        {
            SizeF s = g.MeasureString(text, fSmall);
            using (Pen p = new Pen(Color.FromArgb(200, ORANGE), 1f)) g.DrawLine(p, r.X + 2, r.Y + s.Height - 2, r.X + s.Width - 4, r.Y + s.Height - 2);
        }
    }

    // dönen ensō (yükleme ekranındaki gibi)
    void Enso(Graphics g, PointF c, float r)
    {
        if (shurikenImg != null)
        {
            GraphicsState gs = g.Save();
            g.TranslateTransform(c.X, c.Y);
            g.RotateTransform((t * 300f) % 360f);
            float s = r * 2.6f;
            g.DrawImage(shurikenImg, -s / 2, -s / 2, s, s);
            g.Restore(gs);
            return;
        }
        float a0 = (t * 260f) % 360f;
        for (int i = 0; i < 24; i++)
        {
            float a = a0 + i * 12f;
            int al = (int)(30 + 200 * (i / 24f));
            using (Pen p = new Pen(Color.FromArgb(al, RED), 1.2f + 1.6f * (i / 24f)))
                g.DrawArc(p, c.X - r, c.Y - r, r * 2, r * 2, a, 12f);
        }
    }

    void PaintNotes(Graphics g)
    {
        RectangleF r = rNotes;
        // parşömen: kâğıt + üstte / altta ahşap sopa
        using (SolidBrush b = new SolidBrush(Color.FromArgb(120, 0, 0, 0))) g.FillRectangle(b, r.X + 4, r.Y + 6, r.Width, r.Height);
        if (paper != null) g.DrawImage(paper, r, new RectangleF(0, 0, r.Width, r.Height), GraphicsUnit.Pixel);
        Roller(g, r.X - 6, r.Y - 9, r.Width + 12);
        Roller(g, r.X - 6, r.Bottom - 5, r.Width + 12);
        using (SolidBrush b = new SolidBrush(RED)) g.DrawString("新", fSeal, b, r.X + 16, r.Y + 13);
        using (SolidBrush b = new SolidBrush(INK)) g.DrawString(L("GÜNCELLEME NOTLARI", "PATCH NOTES"), fNoteSub, b, r.X + 40, r.Y + 14);
        Brush(g, new RectangleF(r.X + 16, r.Y + 42, 120, 4), Color.FromArgb(220, RED), 5, 1f);
        RectangleF inner = new RectangleF(r.X + 16, r.Y + 56, r.Width - 30, r.Height - 66);
        if (notes.Count == 0)
        {
            using (SolidBrush b = new SolidBrush(Color.FromArgb(130, 110, 90)))
                g.DrawString(st == St.Checking ? L("Yükleniyor...", "Loading...") : L("Notlar alınamadı.", "Could not load the notes."), fNote, b, inner.X, inner.Y);
            return;
        }
        if (noteLayout == null || layoutW != inner.Width) LayoutNotes(g, inner.Width);
        notesScroll = Math.Max(0, Math.Min(notesScroll, Math.Max(0, notesHeight - inner.Height)));
        GraphicsState gs = g.Save();
        g.SetClip(inner);
        foreach (KeyValuePair<RectangleF, NoteLine> kv in noteLayout)
        {
            RectangleF lr = kv.Key;
            lr.Offset(inner.X, inner.Y - notesScroll);
            if (lr.Bottom < inner.Y || lr.Y > inner.Bottom) continue;
            NoteLine n = kv.Value;
            Font f = NoteFont(n.Kind);
            Color c = n.Kind == 0 ? INK : n.Kind == 1 ? Color.FromArgb(130, 110, 90) : n.Kind == 2 ? Color.FromArgb(170, 70, 20) : Color.FromArgb(70, 56, 44);
            if (n.Kind == 3)
            {
                using (SolidBrush b = new SolidBrush(RED)) g.FillEllipse(b, lr.X - 11, lr.Y + 7, 4.5f, 4.5f);
            }
            if (n.Kind == 0)
                using (SolidBrush b = new SolidBrush(Color.FromArgb(160, RED))) g.FillRectangle(b, lr.X - 16, lr.Y + 4, 3, lr.Height - 8);
            using (SolidBrush b = new SolidBrush(c)) g.DrawString(n.Text, f, b, lr, Typo);
        }
        g.Restore(gs);
        // alt kenar: yazı keskin kesilmesin, panele karışarak solsun
        if (notesHeight - notesScroll > inner.Height)
            using (LinearGradientBrush lg = new LinearGradientBrush(new RectangleF(inner.X, inner.Bottom - 34, inner.Width, 35), Color.FromArgb(0, PAPER), Color.FromArgb(240, PAPER), 90f))
                g.FillRectangle(lg, inner.X, inner.Bottom - 34, inner.Width, 35);
        // kaydırma çubuğu
        if (notesHeight > inner.Height)
        {
            float h = inner.Height * inner.Height / notesHeight;
            float y = inner.Y + (inner.Height - h) * (notesScroll / (notesHeight - inner.Height));
            using (SolidBrush b = new SolidBrush(Color.FromArgb(hover == "notes" ? 170 : 90, WOOD))) g.FillRectangle(b, r.Right - 8, y, 3, h);
        }
    }

    static StringFormat _typo;
    static StringFormat Typo
    {
        get
        {
            if (_typo == null) { _typo = (StringFormat)StringFormat.GenericTypographic.Clone(); _typo.Trimming = StringTrimming.Word; _typo.FormatFlags &= ~StringFormatFlags.NoWrap; }
            return _typo;
        }
    }

    Font NoteFont(int k) { return k == 0 ? fNoteH : k == 1 ? fNoteDate : k == 2 ? fNoteSub : fNote; }

    void LayoutNotes(Graphics g, float w)
    {
        noteLayout = new List<KeyValuePair<RectangleF, NoteLine>>();
        float y = 0;
        foreach (NoteLine n in notes)
        {
            if (n.Kind == 5) { y += 14; continue; }
            float ind = n.Kind == 3 ? 14 : 0;
            float top = n.Kind == 2 ? 6 : 0;
            Font f = NoteFont(n.Kind);
            SizeF s = g.MeasureString(n.Text, f, new SizeF(w - ind - 4, 10000f), Typo);
            RectangleF lr = new RectangleF(ind, y + top, w - ind - 4, s.Height + 2);
            noteLayout.Add(new KeyValuePair<RectangleF, NoteLine>(lr, n));
            y += top + s.Height + (n.Kind == 0 ? 2 : n.Kind == 1 ? 9 : 6);
        }
        notesHeight = y;
        layoutW = w;
    }

    // ================================================================ fare
    PointF Lg(Point p) { return new PointF(p.X / sc, p.Y / sc); }

    string HitTest(PointF p)
    {
        if (rClose.Contains(p)) return "close";
        if (rMin.Contains(p)) return "min";
        if (rBtn.Contains(p)) return "btn";
        if (st == St.OldDriver && rAnyway.Contains(p)) return "anyway";
        if (rFolder.Contains(p)) return "folder";
        if (rGit.Contains(p)) return "git";
        if (rDrv.Contains(p)) return "drv";
        if (rCoffee.Contains(p)) return "coffee";
        if (rNotes.Contains(p)) return "notes";
        return "";
    }

    [DllImport("user32.dll")] static extern bool ReleaseCapture();
    [DllImport("user32.dll")] static extern IntPtr SendMessage(IntPtr h, int msg, int w, int l);

    protected override void OnMouseMove(MouseEventArgs e)
    {
        mouse = Lg(e.Location);
        string h = HitTest(mouse);
        if (h != hover) { hover = h; Cursor = (h == "btn" && BtnEnabled()) || (h == "drv" && DrvEnabled()) || h == "anyway" || h == "folder" || h == "git" || h == "coffee" || h == "close" || h == "min" ? Cursors.Hand : Cursors.Default; }
    }

    protected override void OnMouseLeave(EventArgs e) { hover = ""; Cursor = Cursors.Default; }

    protected override void OnMouseDown(MouseEventArgs e)
    {
        if (e.Button != MouseButtons.Left) return;
        string h = HitTest(Lg(e.Location));
        if (h == "" || h == "notes")
        {
            // boş yerden sürükleyince pencere taşınır
            ReleaseCapture();
            SendMessage(Handle, 0xA1, 2, 0);
            return;
        }
        mouseDown = true;
    }

    protected override void OnMouseUp(MouseEventArgs e)
    {
        bool was = mouseDown;
        mouseDown = false;
        if (!was || e.Button != MouseButtons.Left) return;
        string h = HitTest(Lg(e.Location));
        if (h == "close") Close();
        else if (h == "min") WindowState = FormWindowState.Minimized;
        else if (h == "btn" && BtnEnabled()) Primary();
        else if (h == "drv") { if (DrvEnabled()) SwitchDriver(rDrvL.Contains(Lg(e.Location)) ? -1 : 1); }
        else if (h == "anyway") PlayAnyway();
        else if (h == "folder") { try { Process.Start("explorer.exe", "\"" + dir + "\""); } catch { } }
        else if (h == "coffee") { try { Process.Start(COFFEE); } catch { } }
        else if (h == "git") { try { Process.Start("https://github.com/" + REPO + "/releases"); } catch { } }
    }

    protected override void OnMouseWheel(MouseEventArgs e)
    {
        if (rNotes.Contains(Lg(e.Location))) notesScroll -= e.Delta / 120f * 48f;
    }

    protected override void OnKeyDown(KeyEventArgs e)
    {
        if (e.KeyCode == Keys.Enter && BtnEnabled()) Primary();
        else if (e.KeyCode == Keys.Escape) Close();
    }

    protected override void OnFormClosing(FormClosingEventArgs e)
    {
        cancel = true;   // indirme yarıda kalırsa .part dosyası durur, sonraki açılışta kaldığı yerden sürer
        base.OnFormClosing(e);
    }

    void SaveShot(string path)
    {
        try
        {
            using (Bitmap b = new Bitmap(ClientSize.Width, ClientSize.Height))
            {
                using (Graphics g = Graphics.FromImage(b)) Render(g);
                b.Save(path, ImageFormat.Png);
            }
        }
        catch (Exception e) { Log("Görüntü kaydedilemedi: " + e.Message); }
    }
}

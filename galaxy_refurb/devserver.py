"""Relist test dev server: the real app with a simulated phone. No phone, Windows or downloads needed.

    python -m galaxy_refurb.devserver            # http://127.0.0.1:8790
    python -m galaxy_refurb.devserver --port 9000 --fresh

A "Dev controls" panel floats on the page: plug a phone in or out, put it in Download
mode, pick the model, and make the next download / flash / check fail on purpose to see
the diagnosis cards. Data lives in ~/.relist-dev (use --fresh to wipe it).
"""
from __future__ import annotations

import argparse
import io
import json
import os
import shutil
import tarfile
import threading
import time
import zipfile
from pathlib import Path

from . import flash, gui, workflow
from . import devices as devices_mod
from .config import Config

MODELS = {
    "SM-S921B": ("BTU", "256"), "SM-S928B": ("BTU", "512"), "SM-A156B": ("BTU", "128"),
    "SM-F956B": ("EUX", "512"), "SM-A356B": ("EUX", "128"),
}


class Phone:
    """The simulated phone and the failure switches the dev panel flips."""

    def __init__(self):
        self.lock = threading.Lock()
        self.state = "none"          # none | device | unauthorized | download | no_driver | no_debug
        self.model = "SM-S921B"
        self.serial = "R5CXDEV00001"
        self.flashed = False
        self.accounts = False        # a Google account signed in (triggers the remove-accounts card)
        self.demo_fw = False         # looks like demo (LDU) firmware
        self.fail_download = False
        self.fail_flash = False
        self.fail_battery = False
        self.speed = 1.0             # 0.25 = 4x faster

    def to_dict(self) -> dict:
        return {k: getattr(self, k) for k in ("state", "model", "serial", "flashed", "accounts", "demo_fw",
                                              "fail_download", "fail_flash", "fail_battery", "speed")}

    def nap(self, seconds: float) -> None:
        time.sleep(seconds * self.speed)


PHONE = Phone()


class FakeAdb:
    exe = "fake-adb"

    def run(self, *args, **kw) -> str:
        return ""

    def devices(self):
        if PHONE.state == "device":
            return [(PHONE.serial, "device")]
        if PHONE.state == "unauthorized":
            return [(PHONE.serial, "unauthorized")]
        return []

    def getprop(self, serial):
        from .adb import parse_getprop
        return parse_getprop(self.shell(serial, "getprop"))

    def reboot_download(self, serial):
        PHONE.state = "none"
        threading.Timer(2.0 * PHONE.speed, lambda: setattr(PHONE, "state", "download")).start()

    def shell(self, serial, cmd, timeout=60):
        region, size = MODELS.get(PHONE.model, ("BTU", "128"))
        if cmd.strip() == "getprop ro.product.model":
            return PHONE.model + "\n"
        if cmd.strip() == "getprop":
            name = PHONE.model.lower().replace("sm-", "") + ("_ldu" if PHONE.demo_fw and not PHONE.flashed else "xeea")
            return "\n".join(f"[{k}]: [{v}]" for k, v in {
                "ro.product.model": PHONE.model, "ro.product.name": name, "ro.boot.serialno": PHONE.serial,
                "ro.csc.sales_code": region, "ro.build.PDA": PHONE.model[3:] + ("XXSJEZK1" if PHONE.flashed else "XXU3AXH7"),
                "ro.build.version.release": "15" if PHONE.flashed else "14", "ro.boot.warranty_bit": "0",
                "gsm.sim.state": "ABSENT"}.items()) + "\n"
        if cmd.startswith("pm list packages"):
            pk = ["com.android.settings", "com.google.android.gms"]
            if not PHONE.flashed:
                pk += ["com.samsung.sea.retailagent", "com.samsung.android.app.retaildemo"]
            return "".join(f"package:{p}\n" for p in pk)
        if "device_policy" in cmd:
            return "" if PHONE.flashed else "  Device Owner:\n    admin=ComponentInfo{com.samsung.knox.retail/.Receiver}\n"
        if "dumpsys account" in cmd:
            if PHONE.accounts and not PHONE.flashed:
                return "  Accounts: 1\n    Account {name=store.demo@gmail.com, type=com.google}\n\n"
            return "  Accounts: 0\n\n"
        if "dumpsys battery" in cmd:
            return "  level: 86\n  health: %d\n" % (4 if PHONE.fail_battery else 2)
        if cmd.startswith("df"):
            kb = {"128": 110_000_000, "256": 229_000_000, "512": 470_000_000}[size]
            return f"Filesystem 1K-blocks Used Available Use% Mounted on\n/dev/block/dm-46 {kb} 9123456 {kb - 9123456} 4% /data\n"
        if "iphonesubinfo" in cmd:
            imei = "490154203237518"
            text = "".join(c + "." for c in imei)
            return "Result: Parcel(\n  0x00000000: 00000000 0000000f '" + text + "')\n"
        return ""


def _tar_md5(files: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as tf:
        for name, data in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tf.addfile(info, io.BytesIO(data))
    return buf.getvalue() + b"0" * 32 + b"  x\n"


def write_fake_firmware(out_dir: Path, model: str) -> Path:
    code = model.replace("SM-", "")
    zpath = out_dir / f"{model}_2_DEV_fac.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        for comp in ("BL", "AP", "CP", "CSC", "HOME_CSC"):
            zf.writestr(f"{comp}_{code}XXSJEZK1.tar.md5", _tar_md5({f"{comp.lower()}.img": b"dev"}))
    return zpath


def fake_run_stream(cmd, on_line=None, timeout=None, keep=60):
    """Simulates `samloader download` and `samloader flash`."""
    tail: list[str] = []

    def say(t):
        tail.append(t)
        if on_line:
            on_line(t)

    if "download" in cmd:
        out = Path(cmd[cmd.index("-d") + 1])
        part = out / "download.part"
        for _ in range(10):
            with part.open("ab") as fh:
                fh.write(b"\0" * 30_000_000)
            PHONE.nap(0.6)
            if PHONE.fail_download and part.stat().st_size > 150_000_000:
                part.unlink(missing_ok=True)
                say("ERROR: Download failed: connection reset by peer (os error 54)")
                return 1, tail
        part.unlink(missing_ok=True)
        write_fake_firmware(out, PHONE.model)
        say("Download complete")
        return 0, tail

    if "flash" in cmd:
        for comp in ("BL", "AP", "CP", "CSC"):
            say(f"Flashing {comp} partition")
            PHONE.nap(1.6 if comp == "AP" else 0.8)
            if PHONE.fail_flash and comp == "AP":
                say(f"Sending AP_{PHONE.model[3:]}XXSJEZK1.tar.md5 (6.8 GB)")
                say("ERROR: Failed to send data: timed out after 30s (COM5)")
                return 1, tail
        say("Rebooting device")
        PHONE.flashed = True
        PHONE.state = "none"
        # after the flash the phone boots; USB debugging is off until the person turns it back on
        return 0, tail
    return 0, tail


def install_fakes(cfg: Config) -> None:
    """Point the real app at the simulated phone."""
    def detect(self):
        if PHONE.state != "download":
            return None
        _, size = MODELS.get(PHONE.model, ("BTU", "128"))
        region = MODELS.get(PHONE.model, ("BTU",))[0]
        return flash.DownloadModeInfo(model=PHONE.model, serial=PHONE.serial, sales_code=region,
                                      storage=f"{size} GB SAMSUNG")
    flash.Samloader.detect = detect
    workflow.run_stream = fake_run_stream
    workflow.firmware.check_update = lambda exe, model, region: (
        f"{model[3:]}XXSJEZK1/{model[3:]}OXMJEZK1/{model[3:]}XXSJEZK1/{model[3:]}XXSJEZK1"
        if region.upper() == "EUX" else None)
    workflow.MIN_FREE_GB = 0
    devices_mod.windows_samsung_usb = lambda: (
        [{"Name": "SAMSUNG Mobile USB Modem", "ConfigManagerErrorCode": 28}] if PHONE.state == "no_driver" else
        [{"Name": "SAMSUNG Mobile USB Composite Device", "ConfigManagerErrorCode": 0}] if PHONE.state == "no_debug" else [])
    devices_mod.IS_WINDOWS = True  # let the watcher run the (fake) USB scan


PANEL = """
<style>
#devp{position:fixed;right:16px;bottom:16px;z-index:99;width:258px;background:#111113f2;border:1px solid #3a3a3e;border-radius:12px;
  font:12px/1.4 "Segoe UI",system-ui,sans-serif;color:#d8d8dc;box-shadow:0 18px 40px -12px #000;backdrop-filter:blur(6px)}
#devp header{display:flex;align-items:center;gap:8px;padding:9px 12px;border-bottom:1px solid #2e2e31;cursor:pointer;font-weight:600}
#devp header i{width:8px;height:8px;border-radius:50%;background:#ff9f0a}
#devp header span{margin-left:auto;color:#8e8e96;font-weight:400}
#devp .b{padding:10px 12px;display:flex;flex-direction:column;gap:8px}
#devp.min .b{display:none}
#devp .row{display:flex;flex-wrap:wrap;gap:5px}
#devp button,#devp select{font:inherit;color:#ececee;background:#2a2a2d;border:1px solid #3a3a3e;border-radius:6px;padding:4px 8px;cursor:pointer}
#devp button.on{background:#3d7bfd;border-color:#3d7bfd;color:#fff}
#devp button:hover{background:#323235}
#devp label{display:flex;align-items:center;gap:6px;color:#a1a1a8}
#devp .h{color:#8e8e96;font-size:11px;text-transform:none;margin-top:2px}
</style>
<div id="devp"><header><i></i>Dev controls<span>simulated phone</span></header><div class="b">
 <div class="h">Phone</div>
 <div class="row" id="dvState">
  <button data-s="none">Unplugged</button><button data-s="device">Plugged in</button><button data-s="unauthorized">Needs Allow</button>
  <button data-s="no_debug">Debugging off</button><button data-s="download">Download mode</button><button data-s="no_driver">No driver</button></div>
 <label>Model <select id="dvModel"></select></label>
 <div class="h">Make it go wrong</div>
 <label><input type="checkbox" data-f="accounts"> Google account signed in</label>
 <label><input type="checkbox" data-f="demo_fw"> Demo (LDU) firmware</label>
 <label><input type="checkbox" data-f="fail_download"> Download fails</label>
 <label><input type="checkbox" data-f="fail_flash"> Install fails (USB timeout)</label>
 <label><input type="checkbox" data-f="fail_battery"> Battery dead</label>
 <div class="h">Speed</div>
 <div class="row" id="dvSpeed"><button data-v="1">Real-ish</button><button data-v="0.35">Fast</button><button data-v="0.1">Very fast</button></div>
 <div class="row"><button id="dvNew">New phone (fresh serial)</button><button id="dvWipe">Clear history</button></div>
</div></div>
<script>
(()=>{
 const P = document.getElementById("devp"), q = s=>P.querySelector(s);
 const api = (b)=>fetch("/api/dev",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(b||{})}).then(r=>r.json()).then(draw);
 function draw(st){
   P.querySelectorAll("#dvState button").forEach(b=>b.classList.toggle("on", b.dataset.s===st.state));
   P.querySelectorAll("#dvSpeed button").forEach(b=>b.classList.toggle("on", parseFloat(b.dataset.v)===st.speed));
   P.querySelectorAll("[data-f]").forEach(c=>c.checked = !!st[c.dataset.f]);
   const sel = q("#dvModel"); if(!sel.options.length) st.models.forEach(m=>sel.add(new Option(m,m))); sel.value = st.model;
   q("header span").textContent = st.serial;
 }
 q("header").onclick = ()=>P.classList.toggle("min");
 P.querySelectorAll("#dvState button").forEach(b=>b.onclick=()=>api({state:b.dataset.s}));
 P.querySelectorAll("#dvSpeed button").forEach(b=>b.onclick=()=>api({speed:parseFloat(b.dataset.v)}));
 P.querySelectorAll("[data-f]").forEach(c=>c.onchange=()=>api({[c.dataset.f]:c.checked}));
 q("#dvModel").onchange = e=>api({model:e.target.value});
 q("#dvNew").onclick = ()=>api({new_phone:true});
 q("#dvWipe").onclick = ()=>{ if(confirm("Clear the dev history?")) api({wipe:true}); };
 api(); setInterval(()=>fetch("/api/dev").then(r=>r.json()).then(draw), 1500);
})();
</script>
"""


def make_dev_handler(app: gui.App, home: Path):
    Base = gui.make_handler(app)

    class DevHandler(Base):
        def do_GET(self):
            if self.path.split("?")[0] == "/":
                from importlib import resources
                html = resources.files("galaxy_refurb").joinpath("web/index.html").read_text(encoding="utf-8")
                body = html.replace("</body>", PANEL + "</body>").replace("<title>Relist</title>", "<title>Relist (dev)</title>").encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif self.path == "/api/dev":
                self._json({**PHONE.to_dict(), "models": list(MODELS)})
            else:
                super().do_GET()

        def do_POST(self):
            if self.path != "/api/dev":
                return super().do_POST()
            body = self._body()
            with PHONE.lock:
                for key in ("state", "model"):
                    if key in body:
                        setattr(PHONE, key, str(body[key]))
                for key in ("accounts", "demo_fw", "fail_download", "fail_flash", "fail_battery"):
                    if key in body:
                        setattr(PHONE, key, bool(body[key]))
                if "speed" in body:
                    PHONE.speed = float(body["speed"])
                if body.get("new_phone"):
                    PHONE.serial = "R5CXDEV%05d" % (int(PHONE.serial[-5:]) + 1)
                    PHONE.flashed = False
                    PHONE.state = "none"
                if body.get("wipe"):
                    for p in (app.cfg.inventory_csv,):
                        p.unlink(missing_ok=True)
            self._json({**PHONE.to_dict(), "models": list(MODELS)})

    return DevHandler


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=int(os.environ.get("PORT", 8790)))
    ap.add_argument("--fresh", action="store_true", help="wipe ~/.relist-dev first")
    ap.add_argument("--open", action="store_true", help="open the page in your browser")
    args = ap.parse_args(argv)

    home = Path(os.environ.get("RELIST_DEV_HOME", Path.home() / ".relist-dev"))
    if args.fresh and home.exists():
        shutil.rmtree(home)
    cfg = Config(app_home=home / "app", data_home=home / "data")
    cfg.ensure_dirs()
    for sub, name in (("platform-tools", "adb"), ("samloader", "samloader")):
        (cfg.tools_dir / sub).mkdir(parents=True, exist_ok=True)
        (cfg.tools_dir / sub / name).write_text("simulated\n")
    os.environ["GALAXY_REFURB_NO_UPDATE_CHECK"] = "1"

    install_fakes(cfg)
    gui.Adb = lambda exe: FakeAdb()   # App() builds its adb from this
    app = gui.App(cfg)
    app.tools["odin"] = False

    server = gui.ThreadingHTTPServer(("127.0.0.1", args.port), make_dev_handler(app, home))
    server.daemon_threads = True
    app.watcher.interval = 1.0
    app.watcher.start()
    url = f"http://127.0.0.1:{args.port}/"
    print(f"Relist dev server (simulated phone) at {url}")
    print(f"Data folder: {home}   ·   Ctrl+C to stop")
    if args.open:
        import webbrowser
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

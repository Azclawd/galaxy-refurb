"""Selling helpers: friendly model names, storage size, grade wording, listing text and a printable label."""
from __future__ import annotations

import html
import re

# Model codes -> marketing names. Unknown codes fall back to the code itself.
MODEL_NAMES = {
    "SM-S901B": "Galaxy S22", "SM-S906B": "Galaxy S22+", "SM-S908B": "Galaxy S22 Ultra",
    "SM-S911B": "Galaxy S23", "SM-S916B": "Galaxy S23+", "SM-S918B": "Galaxy S23 Ultra", "SM-S711B": "Galaxy S23 FE",
    "SM-S921B": "Galaxy S24", "SM-S926B": "Galaxy S24+", "SM-S928B": "Galaxy S24 Ultra", "SM-S721B": "Galaxy S24 FE",
    "SM-S931B": "Galaxy S25", "SM-S936B": "Galaxy S25+", "SM-S938B": "Galaxy S25 Ultra",
    "SM-A146B": "Galaxy A14 5G", "SM-A145R": "Galaxy A14", "SM-A155F": "Galaxy A15", "SM-A156B": "Galaxy A15 5G",
    "SM-A166B": "Galaxy A16 5G", "SM-A346B": "Galaxy A34 5G", "SM-A356B": "Galaxy A35 5G", "SM-A546B": "Galaxy A54 5G",
    "SM-A556B": "Galaxy A55 5G", "SM-F946B": "Galaxy Z Fold5", "SM-F956B": "Galaxy Z Fold6", "SM-F731B": "Galaxy Z Flip5",
    "SM-F741B": "Galaxy Z Flip6",
}

GRADES = {
    "A": ("Grade A", "Excellent - little or no visible wear"),
    "B": ("Grade B", "Good - light signs of use"),
    "C": ("Grade C", "Fair - visible wear, fully working"),
    "P": ("Parts", "For parts or repair"),
}

STORAGE_SIZES = (16, 32, 64, 128, 256, 512, 1024)


def friendly_name(model: str) -> str:
    code = (model or "").strip().upper()
    return MODEL_NAMES.get(code, code)


def family(model: str) -> str:
    """'fold', 'flip' or 'bar' - drives the phone drawing."""
    name = friendly_name(model).lower()
    if "fold" in name:
        return "fold"
    if "flip" in name:
        return "flip"
    return "bar"


def marketing_size(gb: float) -> str:
    """Round a measured capacity up to the size printed on the box."""
    for size in STORAGE_SIZES:
        if gb <= size:
            return "1 TB" if size == 1024 else f"{size} GB"
    return f"{round(gb)} GB"


def parse_df_storage(df_text: str) -> str:
    """`df /data` (1K blocks) -> marketing size, e.g. '256 GB'. The data partition is smaller than the chip."""
    for line in df_text.splitlines():
        if line.rstrip().endswith("/data"):
            nums = re.findall(r"\s(\d{4,})\s", line)
            if nums:
                return marketing_size(int(nums[0]) * 1024 / 1e9)
    return ""


def parse_download_storage(text: str) -> str:
    """samloader detect 'Storage: 256 GB SAMSUNG ...' -> '256 GB'."""
    m = re.search(r"(\d+)\s*GB", text or "")
    return marketing_size(int(m.group(1))) if m else ""


def listing_text(p: dict) -> str:
    """Plain listing description from a phone record (job.phone or an inventory row)."""
    name = p.get("name") or friendly_name(p.get("model", ""))
    storage = p.get("storage", "")
    grade = GRADES.get(p.get("grade", ""), ("", ""))
    title = " ".join(x for x in (f"Samsung {name}", storage, "Unlocked", grade[0] and f"- {grade[0]}") if x)
    lines = [title, ""]
    if grade[1]:
        lines.append(f"Condition: {grade[1]}.")
    lines += [
        "Ex-display unit, fully reset with official Samsung software (no store demo software).",
        "IMEI checked: not blacklisted." if (p.get("imei_check") or "clean") == "clean" else "",
        "Not locked to any Google, Samsung or store account.",
        f"Battery health: {p['battery'].split('·')[0].strip()}." if p.get("battery") else "",
        f"Model {p.get('model', '')}" + (f" · IMEI {p['imei_full']}" if p.get("imei_full") else ""),
    ]
    return "\n".join(l for l in lines if l is not None and l != "")


def label_html(row: dict) -> str:
    """A printable condition label (fits A6 / a sticky label), opened in its own window."""
    e = html.escape
    name = friendly_name(row.get("model", ""))
    grade = GRADES.get(row.get("grade", ""), ("Ungraded", ""))
    result = (row.get("final_result") or "").upper()
    ready = result.startswith("PASS")
    checks = [
        ("IMEI not blacklisted", (row.get("imei_check") or "") == "clean"),
        ("Official Samsung software installed", ready),
        ("Factory reset, no accounts or store locks", ready),
        ("Hardware checked", ready),
    ]
    rows = "".join(f'<li><span class="{"y" if ok else "n"}">{"✓" if ok else "–"}</span>{e(t)}</li>' for t, ok in checks)
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>Label · {e(row.get('serial', ''))}</title>
<style>
@page{{size:105mm 148mm;margin:6mm}}
*{{box-sizing:border-box}}body{{margin:0;font:12px/1.4 "Segoe UI",system-ui,sans-serif;color:#111;background:#e9e9ec}}
.l{{width:105mm;min-height:148mm;margin:12px auto;background:#fff;padding:7mm 7mm 6mm;border-radius:3mm;display:flex;flex-direction:column;gap:3.5mm}}
.top{{display:flex;justify-content:space-between;align-items:center;font-size:10px;color:#555;letter-spacing:.06em;text-transform:uppercase}}
h1{{margin:0;font-size:22px;line-height:1.1}}.sub{{color:#444;font-size:13px}}
.grade{{display:flex;align-items:center;gap:3mm;border:1.5px solid #111;border-radius:2mm;padding:2.5mm 3mm}}
.grade b{{font-size:20px}}.grade span{{color:#333}}
dl{{display:grid;grid-template-columns:auto 1fr;gap:1mm 4mm;margin:0;font-variant-numeric:tabular-nums}}dt{{color:#666}}dd{{margin:0;font-weight:600}}
ul{{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:1.3mm}}li{{display:flex;gap:2mm}}
.y{{color:#137a3a;font-weight:700}}.n{{color:#999}}
.foot{{margin-top:auto;display:flex;justify-content:space-between;color:#666;font-size:10px;border-top:1px solid #ddd;padding-top:2mm}}
.bar{{text-align:center;margin:10px}}button{{font:inherit;padding:8px 18px;border-radius:8px;border:0;background:#3d7bfd;color:#fff;cursor:pointer}}
@media print{{body{{background:#fff}}.l{{margin:0;border-radius:0}}.bar{{display:none}}}}
</style></head><body>
<div class="bar"><button onclick="print()">Print label</button></div>
<div class="l">
  <div class="top"><span>Checked &amp; reset</span><span>{e((row.get('updated') or '')[:10])}</span></div>
  <div><h1>Samsung {e(name)}</h1><div class="sub">{e(" · ".join(x for x in (row.get('storage', ''), row.get('model', ''), 'Unlocked') if x))}</div></div>
  <div class="grade"><b>{e(grade[0])}</b><span>{e(grade[1])}</span></div>
  <dl><dt>IMEI</dt><dd>{e(row.get('imei', '') or '-')}</dd><dt>Serial</dt><dd>{e(row.get('serial', ''))}</dd>
      <dt>Battery</dt><dd>{e(row.get('battery', '') or '-')}</dd></dl>
  <ul>{rows}</ul>
  <div class="foot"><span>{"Ready to sell" if ready else e(result.replace('_', ' ').title() or 'In progress')}</span><span>Relist</span></div>
</div>
<script>setTimeout(()=>print(),400)</script>
</body></html>"""

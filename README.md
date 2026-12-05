# Relist

*(formerly Galaxy Refurb)*

Turn ex-store / display Samsung Galaxy phones into clean, sellable phones on a Windows PC.

For each phone it walks you through three steps and records the result in a spreadsheet:

1. **Triage** — reads the model, serial, region, firmware, store/Knox management, signed-in accounts and demo (LDU) firmware. You enter the IMEI and check it isn't blacklisted.
2. **Flash + wipe** — downloads the official Samsung firmware for that model straight from Samsung's update servers and installs it. This removes the store software and factory-resets the phone.
3. **Final check** — confirms the phone isn't locked to the store, the store apps are gone, the IMEI is present, SIM/calls work and the battery is healthy, then has you do a final reset so the buyer gets a fresh "Welcome" screen.

> **What it will not do:** remove a Knox enrollment lock, a Google account lock (FRP) or a Samsung Reactivation Lock, or touch a blacklisted IMEI. Those phones are marked **RETURN_TO_SELLER**, with the IMEI recorded, so the seller can release them.

---

## Install (one command)

On the Windows 10/11 PC:

1. Press **Start**, type **PowerShell**, and open **Windows PowerShell** (no admin needed).
2. Paste this line and press Enter:

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; irm https://raw.githubusercontent.com/Azclawd/galaxy-refurb/main/install.ps1 | iex
```

The first part switches PowerShell to TLS 1.2, which GitHub requires; without it a fresh Windows install can fail with "The underlying connection was closed: An unexpected error occurred on a send". If you still get that error, check the PC's date and time are correct (Settings > Time & language > Sync now).

**If that fails** with *"The underlying connection was closed: An unexpected error occurred on a send"*, use this instead. It downloads the installer with `curl.exe` (built into Windows 10/11), which works when PowerShell's own downloader doesn't:

```powershell
curl.exe -fsSL -o "$env:TEMP\relist-install.ps1" https://raw.githubusercontent.com/Azclawd/galaxy-refurb/main/install.ps1; if ($LASTEXITCODE -eq 0) { powershell -ExecutionPolicy Bypass -File "$env:TEMP\relist-install.ps1" }
```

It takes about 2-5 minutes. It installs everything into `%LOCALAPPDATA%\GalaxyRefurb` and puts a **Relist** icon on your Desktop. To update later, run the same command again.

**Samsung USB driver.** If the installer says it's missing, it opens Samsung's page. Download *Samsung Android USB Driver for Windows*, run it and click Next until it finishes. You only need to do this once per PC.

### Setting up a freshly reset Windows PC

If you've just wiped and reinstalled Windows on the PC (for example from a USB installer):

1. **No Wi-Fi during setup?** Windows doesn't include some laptops' Wi-Fi drivers. Plug in an Android phone with a USB cable and turn on **Settings > Connections > Mobile Hotspot and Tethering > USB tethering**. Windows Update then installs the Wi-Fi driver by itself.
2. **Fix the clock.** **Settings > Time & language > Date & time**: turn on *Set time automatically* and press **Sync now**. A wrong date breaks secure downloads.
3. **Run Windows Update**, including **Advanced options > Optional updates > Driver updates**, and restart.
4. Samsung laptops: install **Samsung Update** from the Microsoft Store for the remaining drivers.
5. Then run the install command above.

What gets installed:

| Piece | What it's for | From |
|---|---|---|
| Python 3.12 (private copy) | runs this tool | python.org |
| adb (platform-tools) | reads the phone over USB | Google, official |
| samloader-rs 2.2.0 | downloads official firmware from Samsung and flashes it | [topjohnwu/samloader-rs](https://github.com/topjohnwu/samloader-rs) (open source, checksum verified) |

---

## Doing a phone

Double-click **Relist**. The app opens in its own window.

1. **Plug in a phone.** The phone on screen flips upright and starts glowing once it's connected, and shows the model.
2. **Press Start.** The 10 steps animate in and tick off one by one:
   Connect → Read details → IMEI & blacklist → Accounts & locks → Firmware → Install & wipe → First start-up → Reconnect → Final checks → Fresh reset.
3. **When it needs you,** a card pops up in the bottom right and the phone glows amber. Examples are "Tap Allow on the phone" or "Remove the signed-in accounts". Where it can, the app moves on by itself as soon as it sees you've done it.
4. **If something fails,** a red card explains **what went wrong, why, and what to do**, with the matching log lines, plus Retry / Use Odin / Stop buttons.
5. At the end you see **Ready to sell** (green) or **Return to seller** (amber), with the reason. Press **Next phone**.

While it works you'll see live progress: download speed and size, unzip percentage, which partition is being installed, and a running clock on every step. When a card needs you, there's a soft chime and the window title changes to "● Your turn" (toggle with the bell, top right), so you can leave it running and come back. When a phone is finished, **just unplug it and plug in the next** - the app starts fresh by itself.

### Selling and batch tools

- **Condition grade** (A / B / C / Parts) is asked at the end and saved with the phone.
- **Copy listing text**: on a pass, one click copies a ready-to-paste listing (model name, storage, grade, battery, "IMEI checked", "factory reset").
- **Print label**: a condition label for the box or bag (model, grade, IMEI, serial, battery, checks passed).
- **Copy returns list** (History): every return-to-seller phone with IMEI and reason, ready to send to the seller. A return also has **Copy return note**.
- **Batch progress**: click the first number on Bench and enter how many phones are in the batch (e.g. 36) to see "7 of 36".
- **Windows notifications** when Relist needs you while you're in another window, and a sidebar notice when an update is available.
- Press **Enter** to start a connected phone, and again for the next phone.

**Already flashed a phone and closed the app?** Plug it in (USB debugging on) and choose **"Already flashed? Run final checks only"** under the Start button.

If a store phone won't let you turn on USB debugging, choose **"Phone won't allow it - use Download mode"** on the first card.

The **History** tab lists every phone with counts of Ready / Return / Needs attention. **Open in Excel** opens `Documents\GalaxyRefurb\inventory.csv`.

### Results you'll see

| Result | Meaning |
|---|---|
| `PASS_READY_TO_SELL` | Clean and working. Sell it. |
| `FAIL_NEEDS_ATTENTION` | Something's off (still demo firmware, no IMEI, hardware fault…). The notes column says what. |
| `LOCKED_KNOX_RETURN_TO_SELLER` | After the wipe it re-enrolled into the store's Knox account. Only the seller can release it. |
| `LOCKED_ACCOUNT_RETURN_TO_SELLER` | It asked for the previous Google/Samsung account. Only the account owner can remove it. |
| `RETURN_TO_SELLER` | Blacklisted IMEI, or accounts that couldn't be removed. |

---

## Good to know

- **Region code (CSC).** The tool reads the phone's region (e.g. `BTU` = UK). Samsung publishes most UK/EU phones' firmware under the European package `EUX`, which already contains `BTU`, so the tool tries the phone's own region first and then falls back to `EUX`, then `EUY`. The phone keeps its UK settings.
- **Demo units (LDU).** Many convert to normal phones with retail firmware. Some keep demo restrictions in hardware (no IMEI, no SIM). The final check catches this. Don't sell those as working phones.
- **Knox warranty bit.** If it's tripped, the phone works but Samsung Pay / Secure Folder won't. The tool flags it so you can mention it in the listing.
- **Disk space.** Allow about 25 GB per phone model (the zip plus an unpacked copy, kept so the next phone of the same model is instant). Delete folders in `Documents\GalaxyRefurb\firmware` when you've finished a model.
- **Selling.** List the phones honestly as ex-display / refurbished.

## If automatic flashing fails: Odin

The tool offers a guided **Odin** flash instead. It uses the same Samsung driver, so nothing needs changing. Samsung doesn't publish Odin for public download. If you want this fallback, get a recent Odin3 from a source you trust and put it in `%LOCALAPPDATA%\GalaxyRefurb\tools\odin\`, and the tool will open it for you. A phone that failed mid-flash is not broken: it stays in Download mode and can be flashed again.

## Adding firmware by hand

If the automatic download fails, put the official firmware zip (or the `BL_`, `AP_`, `CP_`, `CSC_` `.tar.md5` files) in:

```
Documents\GalaxyRefurb\firmware\SM-XXXXX\
```

Use the phone's model number as the folder name, then press Enter in the tool. Open-source tools that download official firmware: [samloader-rs](https://github.com/topjohnwu/samloader-rs) and [Bifrost](https://github.com/zacharee/Bifrost).

## Troubleshooting

| Problem | Fix |
|---|---|
| Install fails: *"The underlying connection was closed: An unexpected error occurred on a send"* | Set the PC clock (Settings > Time & language > Sync now), then use the `curl.exe` install command above. If that fails too, open https://github.com/Azclawd/galaxy-refurb in Edge: if it won't load, your network (some mobile-data content filters) is blocking GitHub, so try another Wi-Fi. |
| Install fails: `curl: (35) Recv failure: Connection was reset` | Your network is blocking `raw.githubusercontent.com` (home broadband filters such as Sky Broadband Shield or BT Parental Controls often do this). Switch to another network, such as phone USB tethering on mobile data, or set the PC's DNS to `1.1.1.1` (Settings > Network & internet > your connection > DNS server assignment > Edit), then run the command again. |
| "No phone found" | Use a data cable (not charge-only), try another USB port, check the Samsung driver is installed, and tap **Allow** on the phone. |
| Shows `unauthorized` | Unlock the phone and tap **Allow**. Tick "Always allow". |
| Can't see the phone in Download mode | Different cable/port; reinstall the Samsung driver; unplug and replug. |
| Firmware download fails | Check the region code; try `EUX`/`BTU`; or add the firmware by hand (see above). |
| Anything else | Each phone has a log in `Documents\GalaxyRefurb\logs`. Send that file. |

Settings live in `%LOCALAPPDATA%\GalaxyRefurb\settings.json` (optional). For example, `{"flash_backend": "odin"}` always uses guided Odin.

## Test dev server (no phone needed)

Try the whole app in a browser on any Mac, Linux or Windows machine with a **simulated phone**:

```bash
git clone https://github.com/Azclawd/galaxy-refurb && cd galaxy-refurb
python3 -m venv .venv && .venv/bin/pip install -e .
.venv/bin/python -m galaxy_refurb.devserver --open
```

It opens http://127.0.0.1:8790 with a **Dev controls** panel (bottom right):
- **Phone:** Unplugged, Plugged in, Needs Allow, Debugging off, Download mode, No driver.
- **Model:** pick from a list.
- **Make it go wrong:** a signed-in Google account, demo firmware, the download fails, the install fails with a USB timeout, a dead battery.
- **Speed:** to skip waiting.

After the install step the simulated phone reboots, so click **Plugged in** to "turn USB debugging back on". Dev data lives in `~/.relist-dev`; add `--fresh` to wipe it. Nothing touches a real phone or Samsung's servers.

## Credits

- [samloader-rs](https://github.com/topjohnwu/samloader-rs) by John Wu, Apache-2.0. It's derived from [Heimdall](https://git.sr.ht/~grimler/Heimdall).
- Android platform-tools by Google.

This project is MIT licensed. It's provided as-is: flashing firmware always carries some risk, so use it on phones you own.

# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
Primary today: the owner (and possibly a helper) at a bench working through batches of ex-store / display Samsung phones bought at auction (current batch: 36 mixed Galaxy A, S and Z models), turning them into phones that can be resold. Not a phone technician; comfortable following clear steps.
Later: other resellers and phone repair shops with the same problem, typically non-technical, who will install it themselves from one command.

## Product Purpose
Take an ex-store Samsung phone from "plugged in" to "ready to sell" with as little expertise as possible: identify it, check it isn't blacklisted or locked, download and install official Samsung firmware (which wipes the store software), verify the result, and record it. Success = a phone that passes every check and a clear record of which phones must go back to the seller and why.

## Positioning
One window that runs the whole refurb ritual end to end and explains every failure in plain language, built on official Samsung firmware and the open-source samloader-rs flasher; it never bypasses Knox, Google or Samsung account locks, and says so.

## Operating Context
- Windows 10/11 PC at a workbench; phones connected by USB one at a time (priority). Several phones at once through a USB hub is a wanted, later capability.
- The app runs locally and opens in its own window (Edge app mode); long unattended stretches (5–12 GB firmware downloads, 5–10 min installs) while the person handles other phones or tasks.
- The person must physically act on the phone at points: allow USB debugging, remove accounts, go through setup, dial *#06#, test a SIM.
- Output is an inventory spreadsheet (inventory.csv) and per-phone logs, used when listing phones for sale or returning them to the seller.

## Capabilities and Constraints
- 10-step process: connect, read details, IMEI and blacklist check, accounts and store locks, get firmware, install and wipe, first start-up, reconnect, final checks, fresh reset. Plus a "final checks only" mode.
- Detects: USB debugging, Download mode, Samsung USB device with debugging off, missing Samsung driver.
- Diagnoses failures (download, flash, locks, verification) with cause, fix and log lines; Retry / Odin / Stop.
- History of all phones with Ready / Return / Needs attention.
- Cannot remove Knox enrollment, FRP or Samsung Reactivation locks and must never imply it can.
- Multi-phone (USB hub) is not built yet.

## Brand Commitments
- Name: being renamed from "Galaxy Refurb" (uses Samsung's trademark). Proposed name: **Relist** (pending owner approval). Must not use Samsung's or Google's names or logos as its own branding.
- The owner explicitly requested: a phone that lies flat while waiting, flips upright to the centre when a phone connects, and pulses while connected; checks that appear and tick off as they pass.
- Standing design preference (owner, 2026-12-03): sit alongside Spokenly, Willow and NordVPN desktop apps — calm native-app conventions at their craft level. The owner rejected the previous navy + neon cyan + glow look as generic, and declined alternative visual worlds.

## Evidence on Hand
- Real Samsung firmware lookups verified for SM-S921B, SM-S928B, SM-S936B, SM-A155F, SM-A356B, SM-S711B, SM-F956B (region EUX).
- No customers, testimonials, pricing or success-rate figures exist; none may be invented.

## Product Principles
1. The person should never wonder what's happening: every long step shows live progress and time.
2. When it needs a human, ask for one physical action at a time, then notice it's done.
3. Every failure explains what, why and what to do, with the evidence.
4. Honest about locks: return-to-seller is a first-class outcome, not an error.
5. Fast for repeat use: the next phone should take zero navigation.

## Accessibility & Inclusion
Keyboard operable cards (Enter on the primary action); screen-reader announcements of step changes; respects reduced motion. No further standard set.

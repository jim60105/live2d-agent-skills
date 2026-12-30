# Private runtime

## Prepare a trusted workspace

Obtain permission as described in SKILL.md before any access. Use an unsynced, trusted project directory owned by the user outside the installation and source export. Keep `.local-runtime/` out of version control, builds and archives. Verify the ignore rules first. Use a private local filesystem with working file locks. Trust the local account, system packages and approved release files. The sandbox separates application state from the desktop. Do not use it to analyze untrusted binaries or hostile projects.

Use a merged `/usr` Linux system with Python 3.11+, unprivileged Bubblewrap (`bwrap` with user, PID, IPC and network namespaces), D-Bus `dbus-run-session`, KWin Wayland with a virtual backend, rootful Xwayland with `-shm`, Mesa software rendering, Wine with `wineboot` and `wineserver`, X11 and Xtst libraries, `setxkbmap`, and ImageMagick `import` with X support. Use system tools under `/usr/bin` inside the sandbox. Allow space for both the cached files and a full temporary copy plus prefix in `/var/tmp`. The helper attempts filesystem reflinks before copying.

Set `tool` to the absolute path of this skill's `scripts/vts.py`. Set `install` to the approved VTube Studio directory containing `VTube Studio.exe`. Set `export_dir` to one clean model release folder with a single top-level `.model3.json`, its MOC and dependencies, and optionally a prepared `.vtube.json`. Authorize the entire export directory, including subdirectories. Never point it at a personal model library, install, prefix or project root. Use real directories without links.

Run these from the project root **only for first setup**. Replace `avatar` with a distinct profile name. Use letters, digits, dots, underscores and hyphens, starting with a letter or digit.

```sh
python3 -IB "$tool" prepare --approved --source "$install" --app default
python3 -IB "$tool" seed --approved --model "$export_dir" --profile avatar
```

Keep these independent copies under `.local-runtime/vtube-studio/`:

- `apps/default/program/` contains the allowlisted Unity executable, libraries, runtime data and just `Language` and `Effects` from `StreamingAssets`. Treat the program directories as stock. Never copy the whole installation or import live Steam, Workshop, model or config data. Use the file inventory in `vts.py` for the supported build layout. Stop on missing entries and check the version with the user.
- `profiles/avatar/Live2DModels/export/` and `profiles/avatar/Config/` persist model edits, VTS model configuration and application settings. Expect VTS to rewrite these **in place**. Keep original source exports separately. Use one profile per model or experiment. Do not rely on VTS backups or Wine registry preferences surviving.

## Run or reuse

After fresh task approval, use just this command for an existing pair. It does not consult Steam or the original model. Keep stdin open in a terminal or subprocess with pipes. Wait for `ready` after each line. Treat `Error:` as a failed command. The first `ready` means the controller started, so check `shot` until the UI finishes loading.

```sh
python3 -IB "$tool" run --approved --app default --profile avatar
```

Read the printed `Trial:` path. Inspect only this private trial's captures and logs. Use the current 1280×800 image at native resolution, with the origin at top left. Do not hardcode menu positions. Check each startup notice before dismissing it. Stop for user decisions about agreements or changes outside scope. Open the model picker using the avatar icon, select the expected tile, wait for textures, and clear the movement guide.

| Input line | Action |
|---|---|
| `shot` | Replace `screen.png` with a virtual root capture. Read it before the next capture. |
| `trace 8 key Alt_L+3` | Time fresh Unity hotkey and expression records without screenshots through input completion and for 8 more seconds. |
| `burst 10 30 click X Y` | Capture 10 consecutive PNGs with a 30 ms pause between captures. Substitute the observed button coordinates. |
| `log` | Print new matching Unity lines since the previous `log`. Inspect `unity.log` locally during the run for other evidence. |
| `move 950 430`, `click 950 430`, `double 950 430` | Hover, click or double-click at the indicated pixel. Try double-clicking empty background to toggle the menu. Allow time for animation. |
| `drag 640 280 640 500` | Press at the first point and release at the second. Frame the affected region. |
| `focus 640 400`, `status` | Set X input focus inside the observed VTS window without clicking and read its title. Check focus after dialogs. |
| `layout`, `key Alt_L+1` | Inspect XKB layout and send a foreground chord of X keysyms. Use physical unshifted key names and explicit modifiers. Check printed keycodes. |
| `wait 1` | Pause 0 to 60 seconds, for example to let a fade settle. |
| `quit` | Request Alt+F4 and wait for VTS and Wine. Close editors and prompts first. |

The helper runs a dedicated virtual KWin and rootful Xwayland `:55`, with XTest input inside private namespaces. It starts `VTube Studio.exe -nosteam` windowed at 1120×700 under Wine. It clears inherited display settings, creates a fresh HOME and prefix and exposes no host display sockets, networking or hardware input devices. Expect failed online requests. Never run `desktop.py` directly or substitute the host display if a dependency fails.

## Observe an action

Confirm the approved scope, take a baseline `shot`, close menus, focus VTS and check `status`. Use the model's actual binding. Both commands send **one** `key CHORD` (up to four keysyms) or `click X Y` inside VTS. Do not send the action separately. Time zero marks the XTest request for the last key or button press, after modifier or pointer delays. `Input complete` includes controller delays after release. Wait for `ready` before the next command.

- `trace SECONDS` accepts a positive interval up to 60 seconds. Choose a window longer than the expected release. Match the fresh trigger to the same action's automatic release. Subtract their printed monotonic offsets. The observer checks the log about every 10 ms. Buffering may give multiple records one timestamp. Treat indistinguishable events or missing records as inconclusive. The ordinary `log` cursor stays independent, so do not count repeated output twice.
- `burst COUNT GAP_MS` accepts 2–24 frames and a gap of 0–500 ms. Allow up to 20 seconds for the burst. Read the numbered files under the printed `burst-…/` path inside `Trial:` before quitting. Each pair of offsets brackets one capture. Encoding time adds to the gap. Start with a zero gap for a brief gesture. Compare against the baseline and take a final `shot` after recovery. If no frame catches the gesture, check `log` and repeat before drawing conclusions. Use a separate `trace` run for elapsed time because capture can affect playback.

## Compare first selection and restart

Use a fresh profile for first selection. Record framing before moving anything. Drag to an identifiable position, note active expressions and quit cleanly. If approved, read only the agreed settings from the stopped test copy and compare them with the original export. Reopen the same profile without reseeding or moving the model. Compare placement, active expressions and idle settings independently. If the picker opens again, record another manual selection rather than claiming automatic restore.

## Update and clean up

- Compare an **approved** install with `python3 -IB "$tool" check --approved --source "$install" --app default`. The SHA-256 digest checks copy consistency, not publisher authenticity. A cache-only run checks the staged bytes against its local digest and cannot detect Steam updates. Record the build in `unity.log`.
- For an approved update, run `prepare` with a new app tag. Keep the old tag until the new build works. Use the existing profile only with permission for possible VTS settings migrations. Back up the stopped profile privately first if its saved state matters. To test a changed export or reset settings, `seed` a new profile name. Neither operation overwrites an existing name. Never run two writers against one profile.
- Check for `VTS and Wine exited`, a zero exit status and removal of the exact trial directory. Review `kwin.log`, `xwayland.log`, `boot.log`, `wine.log` or `unity.log` while available. Keep logs and captures private. The helper removes session files on exit, including the prefix, backups and screenshots. An interruption may leave partial settings. Recover using a known backup or a fresh name.
- After a crash, identify the specific launcher and confirm its sandbox has stopped before removing only that abandoned trial. Never use broad process kills or path wildcards. For permanent removal, get approval for each exact stopped profile or app tag, check ownership and paths, and delete just those directories. Leave other runtime resources intact.

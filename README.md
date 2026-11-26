# PalworldFXCore

**A CPU scheduling mod for Palworld on older CPUs: about half the stutters at a busy base.**

PalworldFXCore is a small native DLL that loads with the game and changes **how Windows schedules the game's
threads on your CPU**. It doesn't change graphics settings, game files or saves.

It was built and tested on an AMD FX-8350 with a Radeon RX 6600 and adapts to whatever CPU it finds. It is a port of
[Expedition33FXCore](https://github.com/mcirish3/Expedition33FXCore) and
[WindroseFXCore](https://github.com/mcirish3/WindroseFXCore) to Palworld (Unreal Engine 5.1).

## Measured results

Test PC: AMD FX-8350, Radeon RX 6600 8 GB, 32 GB DDR3, Windows 10, 1080p, all settings Epic, TSR, VSync off,
240 FPS limit. Frame times were recorded with PresentMon while standing at a large end-game base with the Pals
working.

The mod switched between stock and modded scheduling every minute *within one session*, so every mode saw the same
base, about 12 minutes each:

| | Stock | With the mod |
|---|---|---|
| Stutters over 50 ms, per minute | 15.8 | **7.2** (about half) |
| 1% low FPS | 15.8 | **17.2** (+9%) |
| Average FPS | 28.9 | 29.5 (no real change) |

**What this means:** the game feels smoother, but the average frame rate doesn't go up. At a busy base Palworld's
main game thread runs at 93–96% of one core in every mode. That thread simulates the world, including every Pal at
the base, and no amount of scheduling can make one core faster. What the mod can do is stop the rest of the game
from getting in that thread's way, which is where the stutters come from.

**Your results will differ.** Newer CPUs have less to gain. Please share yours (see [Reporting results](#reporting-results)).

## What the mod does

| Fix | What it does |
|---|---|
| **Topology-aware thread placement** | GameThread, RenderThread and RHIThread each prefer their own module (AMD FX) or core (SMT CPUs), read from your CPU's real cache layout at launch. |
| **Priority floors** | Frame threads run at least at Above Normal priority. |
| **0.5 ms timer resolution** | Lets the frame limiter and thread waits wake on time. |
| **Power-throttling opt-out** | Stops Windows from applying EcoQoS or timer coalescing to the game. |

Unlike the other FXCore mods, **Palworld's background workers are left free to use every core**. A busy base keeps
them loaded with 1–1.5 cores of work, and fencing them in made the stutters worse in testing.

| CPU family | What applies |
|---|---|
| **AMD FX** (FX-8xxx/9xxx) | Everything. |
| **Intel Core i7 with Hyper-Threading, Ryzen** | Everything. Critical threads stay inside one L3 domain on multi-CCX Ryzen chips. |
| **Intel 12th gen and newer** | Critical threads are placed on P-cores. |
| **Dual cores, or quad cores without SMT** | Thread placement switches itself off. The timer, priority and power fixes still apply. |

There is no audio fix in this one. Palworld plays its sound through Wwise, and on the test PC it had no static to fix.

## Install

1. Download the latest zip from [Nexus Mods](https://www.nexusmods.com/palworld/mods/6135),
   [GameBanana](https://gamebanana.com/mods/745809) or [Releases](../../releases).
2. In Steam, right-click **Palworld → Manage → Browse local files**.
3. Extract the zip into that folder. The files land in `Pal\Binaries\Win64\`, next to
   `Palworld-Win64-Shipping.exe`:
   - `xinput1_3.dll`
   - `PalworldFXCore.ini`
4. Launch the game through Steam as usual.

Tested with the Steam version only. The Game Pass / Microsoft Store version uses different folders and is not
supported.

## Check that it's working

After launching, open `Pal\Binaries\Win64\PalworldFXCore.log`. On an FX-8350 it looks like this:

```
PalworldFXCore 1.0.0 loaded into ...\Palworld-Win64-Shipping.exe
CPU: AMD FX(tm)-8350 Eight-Core Processor
Topology: 8 logical processors, 4 execution groups, 1 L3 domain(s)
Timer resolution: 0.500 ms
Power throttling opt-out: ok (execution speed only)
Process priority: raised
Critical LPs: game 0, render 2, rhi 4, audio 6 | background mask 0xaa (not applied: IsolateBackgroundWorkers=0)
  GameThread       tid ...  prio 1 (game's own: 0)
  RHIThread        tid ...  prio 1 (game's own: 0)
  RenderThread     tid ...  prio 1 (game's own: 0)
```

If there's no log file at all, the DLL isn't loading. Please open an issue.

## Configure

Every fix can be turned off on its own in `PalworldFXCore.ini`. Changes take effect at the next launch.

| Setting | Default | Notes |
|---|---|---|
| `Enabled` | 1 | Master switch |
| `TimerResolution100ns` | 5000 | 0.5 ms. `10000` = 1 ms, `0` = leave alone |
| `DisablePowerThrottling` | 1 | |
| `ProcessPriority` | 1 | 0 Normal, 1 Above Normal, 2 High (not recommended) |
| `PlaceCriticalThreads` | 1 | |
| `IsolateBackgroundWorkers` | 0 | 1 keeps the background workers off the frame threads' cores. Worse in Palworld testing |
| `ExclusiveGameModule` | 0 | Gives the GameThread a whole module or core to itself. Slower in testing |
| `BoostCriticalPriority` | 1 | |
| `BoostAudioPriority`, `AudioMixerPriority`, `PlaceAudioThread` | 1, 15, 1 | Unreal's own audio mixer thread. Palworld's Wwise sound isn't touched |
| `VerboseLog` | 0 | Logs every worker thread too |
| `PerfLogSeconds` | 0 | Diagnostics: every N seconds, logs CPU use of the frame threads and workers (100% = one full core) |
| `ABSeconds` | 0 | Test mode: switches between stock, fx and fxfree scheduling every N seconds and logs each switch |

## Uninstall

Delete `xinput1_3.dll`, `PalworldFXCore.ini` and `PalworldFXCore.log` from `Pal\Binaries\Win64`.

## FAQ

**Is it safe?** The DLL makes no network connections and never touches saves or game files. Palworld has no
anti-cheat files in its install. The mod was only tested in single-player; on dedicated servers it only changes your
own PC's scheduling.

**Does it work with UE4SS and other mods?** Yes. Current UE4SS loads as `dwmapi.dll`, and this mod loads as
`xinput1_3.dll`, so they don't collide. If another mod also installs its own `xinput1_3.dll` (some older loaders
did), only one of the two can be installed at a time.

**What about controllers?** `xinput1_3.dll` passes every call straight through to the real one in `System32`
(or to Windows' built-in `XInput1_4.dll` if that one is missing), so controllers work as before.

**The game won't start after an update.** Delete `xinput1_3.dll` to rule it out, then open an issue with the game version.

## Reporting results

Open an [issue](../../issues) or comment on the mod page with:
- your CPU, GPU and RAM
- your `PalworldFXCore.log`
- what changed for you: stutters, frame rate

To measure it yourself, set `ABSeconds=60` and `PerfLogSeconds=5`, stand at your busiest base for 20 minutes or
more, and record frame times with PresentMon. `test/` has the recorder and the analysis script used for the numbers
above.

## Building from source

The mod is plain C with no dependencies.

```
pip install ziglang
python -m ziglang cc -target x86_64-windows-gnu -O2 -shared -o xinput1_3.dll src/xinput_proxy.c src/fxcore.c src/audiodiag.c src/xinput1_3.def -ladvapi32 -s
```
Or run `build.bat`. `python package.py <version>` makes the release zip.

**How it loads:** Palworld's exe links `XInput1_3.dll`, so the game loads it from its own folder first.
`src/xinput_proxy.c` forwards all 12 XInput 1.3 exports (unchanged since 2010, the same on Windows 10 and 11) to
the real DLL, and `src/fxcore.c` starts one background thread that does the work. It only activates inside an
executable whose name contains `Shipping`, so the crash reporter and other tools are never affected.
`src/audiodiag.c` is an optional XAudio2 dropout counter (`AudioDiag=1`) kept from Expedition33FXCore; it is off.

## License

MIT. See [LICENSE](LICENSE).

Created by Patrick McCoy, with Claude (Anthropic).

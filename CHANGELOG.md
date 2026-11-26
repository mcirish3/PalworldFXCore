# Changelog

## 1.0.0 - 2026-11-25

First public release. Port of Expedition33FXCore / WindroseFXCore to Palworld (Unreal Engine 5.1).

- Loads as `xinput1_3.dll`, which Palworld's exe links directly. XInput 1.3's 12 exports are forwarded unchanged to
  the real DLL (or to Windows' `XInput1_4.dll` if it is missing). This doesn't clash with UE4SS, which loads as
  `dwmapi.dll`.
- Thread placement, priority floors, 0.5 ms timer resolution and the power-throttling opt-out, as in the other
  FXCore mods.
- `IsolateBackgroundWorkers` is **off** by default here. A busy base keeps Unreal's background workers loaded, and
  letting them use every core worked best.
- Measured on an FX-8350 with an RX 6600 at a busy end-game base (PresentMon, stock and modded scheduling alternated
  every minute for about 40 minutes): stutters over 50 ms down from 15.8 to 7.2 a minute, 1% lows up 9%
  (15.8 to 17.2 FPS), average FPS unchanged (28.9 to 29.5). The game thread runs at 93–96% of one core in every mode.
- No audio buffer fix: Palworld plays its sound through Wwise, which doesn't read Unreal's audio settings, and it had
  no static on the test PC.
- `ABSeconds` test mode now switches between stock, fx (workers isolated) and fxfree (workers free).
- `test/` has the PresentMon recorder and the analysis script used for the numbers above.

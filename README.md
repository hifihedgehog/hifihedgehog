<p align="center">
  <a href="https://padforge.org/"><picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/hero.webp">
    <img src="assets/hero-motion.webp" width="100%" alt="I make controllers that aren’t there. Windows and your games take them for real ones. The picture shows a DualSense. Its left half is solid, its right half is only a line drawing, and a seam of molten metal runs between them.">
  </picture></a>
</p>

<p align="center">
  <a href="https://hidmaestro.org/">HIDMaestro</a> creates them. <a href="https://padforge.org/">PadForge</a> puts them to work. Both are free, and their source is public.<br>
  I write C# and C for Windows, from the window on your screen to the driver under it.
</p>

<p align="center">
  <a href="https://padforge.org/">padforge.org</a> · <a href="https://hidmaestro.org/">hidmaestro.org</a> · <a href="https://discord.gg/qawTZHVhNH">Discord</a> · <a href="https://x.com/hifihedgehog">X</a>
</p>

<picture>
  <source media="(max-width: 600px)" srcset="assets/numbers-phone.svg">
  <img src="assets/numbers.svg" width="100%" alt="63,000+ downloads, 168 releases in 2026, 62 projects on HIDMaestro, 1 maintainer">
</picture>

## PadForge

### Any input. Any controller. Any screen.

<a href="https://padforge.org/"><img src="assets/four-screens.webp" width="100%" alt="A dark room with snow outside the window. The same racing game runs on a phone, a tablet and a laptop on the table, and on the TV behind them."></a>

Use the controller you own as the one your game expects, then play that game on your phone, your tablet or another PC. Plug in a steering wheel and the game sees a PlayStation pad. A tab on your phone becomes a gamepad.

PadForge knows more than 2,700 devices by name, runs up to 16 virtual controllers at once and speaks more than 100 languages. It is one file with no installer, and it has no account, no ads and no telemetry. Softpedia’s editor gave it [5 out of 5](https://www.softpedia.com/get/Gaming-Related/PadForge.shtml) and an Editor’s Pick.

**[Download](https://github.com/hifihedgehog/PadForge/releases/latest)** · [Documentation](https://padforge.org/docs/) · [Watch the film](https://padforge.org/press/#film)

## HIDMaestro

### Virtual controllers with real identity.

DirectInput, XInput, SDL3, browsers and Windows.Gaming.Input all read the same device, down to its name, its report descriptor and its&nbsp;bus.

```csharp
using var ctx = new HMContext();
ctx.LoadDefaultProfiles();
ctx.InstallDriver();
using var ctrl = ctx.CreateController(ctx.GetProfile("xbox-360-wired")!);
ctrl.SubmitState(new HMGamepadState { Buttons = HMButton.A });
```

Five lines, and Windows has an Xbox 360 controller with A held down. There are more than 340 profiles to pick from, keyboards and mice included, or you clone a device you own. HIDMaestro has no kernel driver of its own, and the median press arrives in about [82&nbsp;microseconds](https://hidmaestro.org/performance.html).

<a href="https://hidmaestro.org/"><img src="assets/twelve-controllers.webp" width="100%" alt="Twelve virtual controllers in three rows: PlayStation, Xbox and Nintendo pads in black, white, pink, blue, green, yellow and purple"></a>

[foundation-sunshine](https://github.com/AlkaidLab/foundation-sunshine), [Vibepollo](https://github.com/Nonary/Vibepollo), [JoystickGremlinEx](https://github.com/muchimi/JoystickGremlinEx) and [HandHeld Legend’s own app](https://github.com/HandHeldLegend/hhl-gamepad-link) are among the [public projects](https://hidmaestro.org/specs.html#adopters) that have adopted it. More than 100 test scenarios run on every change.

**[Get started](https://hidmaestro.org/docs/)** · [Source](https://github.com/hifihedgehog/HIDMaestro) · [How it works](https://github.com/hifihedgehog/HIDMaestro/blob/HEAD/docs/INTERNALS.md)

## PadForge Embedded

### PadForge on a Pi. Nothing on your PC.

<a href="https://padforge.org/embedded/"><img src="assets/one-cable.webp" width="100%" alt="An Xbox controller and a DualSense plugged into a Raspberry Pi 400. One glowing USB-C cable runs from the Pi to a laptop with a racing game on its screen."></a>

Your controllers plug into a Raspberry Pi, and one USB-C cable runs to the PC. Windows finds an Xbox, PlayStation or Nintendo controller there, with nothing installed. It came out on December&nbsp;25, 2026.

**[Get the image](https://github.com/hifihedgehog/PadForge-Embedded/releases/latest)** · [See how it works](https://padforge.org/embedded/)

## Found the hard way

Some of what HIDMaestro does is hard to find written down anywhere. These came out of a decompiler and a stopwatch.

- **XInput keeps a seat empty.** A controller that shares the PC’s own container ID counts as built in, and XInput then leaves slot 1 open. The check sits in `xinput1_4.dll`, and the fix is [one different API call](https://github.com/hifihedgehog/HIDMaestro/blob/HEAD/docs/INTERNALS.md#swd-migration-the-xinput-slot-1-skip-fix).
- **Windows.Gaming.Input goes by a name.** A device outside its four setup classes still gets in if the word `xinputhid` stands among its filters. The filter [never has to load](https://github.com/hifihedgehog/HIDMaestro/blob/HEAD/docs/INTERNALS.md#xinputhid-upperfilter-tripwire).
- **Windows 11 swallowed a mouse’s left clicks** for about 0.7 seconds after a typed letter, on a laptop with a precision touchpad. The virtual mouse sat in the PC’s own container. In [a container of its own](https://github.com/hifihedgehog/HIDMaestro/blob/HEAD/docs/INTERNALS.md#keyboards-and-mice), every click arrived.
- **Four characters hide a controller.** With `&IG_` in its device path, Chrome’s raw input and HIDAPI pass it over and SDL3 [still finds it](https://github.com/hifihedgehog/HIDMaestro/blob/HEAD/docs/INTERNALS.md#ig_-enumerator-trick), so Chrome doesn’t list one pad twice.
- **DirectInput has no slot for velocity.** So the triggers travel as velocities. An old game finds the five axes of a real Xbox 360 controller, and a browser finds [two separate triggers](https://github.com/hifihedgehog/HIDMaestro/blob/HEAD/docs/INTERNALS.md#velocity-usage-descriptor-trick).

<picture>
  <source media="(max-width: 600px)" srcset="assets/releases-phone.svg">
  <img src="assets/releases.svg" width="100%" alt="Every dot is a release, from February 2026 on. PadForge stands above the line with 61 releases, from 1.0 on February 23 to 7.0 on December 25. HIDMaestro hangs below it with 106, 32 of them in one week of April.">
</picture>

PadForge started as a fork of [x360ce](https://github.com/x360ce/x360ce), with its first commit on February&nbsp;22, 2026. HIDMaestro started five weeks later, from nothing. The newest releases are orange.

## Also mine

- [Captain Guild](https://github.com/hifihedgehog/CaptainGuild) is a Discord bot you host yourself, with a dashboard. It does the work of ten hosted ones.
- [AltWarden](https://github.com/hifihedgehog/AltWarden) checks new Discord members for alt accounts and raids, and it keeps no readable IP address.
- [ScamGuard](https://github.com/hifihedgehog/ScamGuard) takes scam posts off a Discord server, along with the accounts that post them.
- [Open Sacred Music](https://github.com/hifihedgehog/open-sacred-music) brings the hymns of The Church of Jesus Christ of Latter-day Saints to a Windows PC, with an accompanist that plays them.
- [Windows11LBFO](https://github.com/hifihedgehog/Windows11LBFO) brings network card teaming to Windows 11, which ships without it.

---

<p align="center">
  <i>“And we talk of Christ, we rejoice in Christ, we preach of Christ, we prophesy of Christ, and we write according to our prophecies, that our children may know to what source they may look for a remission of their sins.”</i><br>
  2 Nephi 25:26
</p>

<p align="center">
  <i>Glory, honor, and praise to the Lord Jesus Christ, the source of all joy, truth, and salvation, forever and ever.</i><br>
  You are warmly invited to visit <a href="https://www.comeuntochrist.org">ComeUntoChrist.org</a> and learn more about Him.
</p>

<p align="center"><sub>The controllers in the pictures are 3D models by hado and 3doverstock, through CGTrader. All product names and designs belong to their owners, none of whom makes or endorses these projects.</sub></p>

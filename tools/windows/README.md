# MathMine for Windows

For the family PCs, transfer only the generated file named **MathMine-Setup.exe** from the releases folder. It includes CPython, Pygame, the game code and runtime artwork. Keep one copy of the installer for both computers. No Python installation, network connection or account registration is required to play.

1. Sign in on each PC using the Windows account that will play.
2. Run the installer and confirm the username in its dialog. Wait for the ready message.
3. Double-click MathMine on the desktop. Move with arrows or click the stones, then click the bridge and choose Build. Escape opens the menu during exploration.

This is an unsigned personal build for conventional 64-bit Windows 10/11 PCs with .NET Framework 4.8. Managed PCs or Windows S mode may block it. It creates a desktop shortcut, with no sign-in startup task. The installer does not connect to other PCs or copy existing family saves.

## Saves and updates

Each Windows user has local player profiles, each with its own crossing and Classic save. Back up **%LOCALAPPDATA%\MathMine\saves** before moving PCs. There is no cloud sync. Close the game before installing an updated build. Run setup again from the same Windows account. Setup points the icon at the new version and keeps saves separate. Older builds remain in **%LOCALAPPDATA%\MathMine\versions**.

To remove the game while keeping progress, close it, remove the MathMine desktop shortcut and remove only the versions folder inside **%LOCALAPPDATA%\MathMine**. To repair a damaged build, rename the versions folder and rerun setup. If the launcher detects an error, look for **%LOCALAPPDATA%\MathMine\startup-error.txt**.

## Developer handoff

**Release cadence** — Test from source during development. Leave the last verified installer intact between changes. Batch changes into one build when Gabe is ready to distribute an update, for example at a session boundary. Do not run setup on the family PCs from development tests.

From the project root on Windows x64 with CPython 3.13, Pygame 2.6.1 and .NET Framework's C# compiler available, run:

```powershell
python -B tools/windows/build.py
powershell.exe -NoProfile -NonInteractive -File .\tools\windows\verify.ps1
```

Build outputs and scratch files are ignored by Git. The packager includes an explicit list of game packages, the standard library and Pygame. Review that list before adding dependencies. Local saves, audit files, environment configuration and other site packages stay out of the distribution.

Verification calls the install method with a temporary desktop and home, inspects the shortcut, restricts PATH to Windows, uses the bundled interpreter to run the packaged entry point with dummy audio and video, completes the deck, loads Classic, checks both save paths and reruns installation. It does not install on the developer's desktop. Manual review on each destination PC is still needed for the installer dialogs, display, controls and speakers.

<p align="center">
  <img src="setup/art/logo.png" width="480" alt="The Simpsons Game Old-Gen PC">
</p>

<p align="center">
  The second-best version of The Simpsons Game comes to PC!
</p>

<p align="center">
  <a href="#download">Download</a> ·
  <a href="#first-startup">First startup</a> ·
  <a href="#editions">Editions</a> ·
  <a href="#controls">Controls</a> ·
  <a href="https://github.com/NoiserMars/TSGDecompOG">Decompilation</a>
</p>

---

TSGOG PC is not a fancy emulator or recomp. It runs the game's own code, rebuilt from the
[decompilation](https://github.com/NoiserMars/TSGDecompOG), natively with a PC layer standing in for the
Wii's SDK (graphics, sound, movies, discs, saves and controllers). It contains no game data, so you'll need your own copy of
the game. Currently all version of the game are supported:

| Region | Serial | Language |
|---|---|---|
| USA | RSNE69 | English |
| UK | RSNP69 | English |
| Europe | RSNX69 | Italian, Spanish |
| France | RSNF69 | French |
| Germany | RSND69 | German |

## Features

- Proper controls with controller support
- 60 FPS
- Up to four players can play: players 3 and 4 play characters the episode doesn't have
- The new-gen powers option for each character.
- Improved AI Behaviors
- New-gen Buddha Flick option that replaces the Buddha Smash
- And more coming soon...


## WIP Features

- Springfield 
- Time Challenges
- Online versus mode
- Better UI animations
- more...



## Download

Get the latest build from [Releases](https://github.com/NoiserMars/TSGOG-PC/releases/latest).


## First startup

Run `TSGOG-Setup.exe` (the game opens it by itself if it can't find its files). Choose your Wii disc image (`.iso`,
`.wbfs`, `.rvz` or `.wia`) with *Disc...*, drop it on the window, or choose a folder of extracted files with
*Folder...*. The setup shows which version it is, copies the files the game uses into a `game` folder beside the
program and makes the few game files TSGOG PC changes from your own copies. An extracted folder is used
where it is. Then press *Play*.

Run the setup again after updating to a new release, so it can remake the changed files.

### Data folder

Settings, saves and logs are kept in `%APPDATA%\TSGOG-PC\`. To keep them beside the program instead,
put an empty file named `portable.txt` next to the `.exe`; they then go to a `run` folder there.

## Editions

The package holds two programs, and the setup's *Edition* button picks the one *Play* starts. Both use the same
settings and saves folder.

| Edition | Program | What it is |
|---|---|---|
| Improvement | `TSGOG-PC.exe` | TSGOG PC with new changes and improvements|
| Vanilla | `TSGOG-PC-Vanilla.exe` | The base game, with only changed controls|

## Controls
`keyboard controls are WIP because I don't gaf about keyboard`

| Action | Gamepad | Keyboard |
|---|---|---|
| Move | Left stick | W A S D |
| Camera / reset camera | Right stick / click it | Arrow keys / C |
| Jump | A/Cross | Space |
| Attack | X/Square | J |
| Special Attack / Charged Attack (hold) | B/Circle | K |
| Action | Y/Triangle | E |
| Target | LT/L2 | Left Shift |
| Homerball toggle, Bartman glide, Hand of Buddha Grab| RT/R2 | F |
| Gummi Homer Toggle | RB/R1 | R |
| Switch character | D-pad | 1 2 3 4 |
| Pause | Start | Enter/Escape |
| To-Do List | Back | Tab |

For Wii Moments, Bart Wings moves with the left stick, B boosts, and clicking the right stick straightens. Bite Night has two game modes, Fat and the Furious has you press LT/RT alternatively to eat, press B to discard food, and press A to burp at your opponent. Quick and the Starved has you press LT to eat food on your left and RT to eat food on your right.

## Notes 

TSGOG PC is a fan project. It is not affiliated with or endorsed by Electronic Arts or Rebellion.

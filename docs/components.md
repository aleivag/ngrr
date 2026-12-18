# Guitar Rig components available to ngrr

Knobs take 0..1, "NN%" or a clock position ("2:00"; 7:00 = min, 12:00 = half, 5:00 = max). Switches take whole numbers (0, 1, 2 ...). `enabled = true/false` turns a unit on or off (the On/Off parameter). Baseline = the value used when a parameter is left out.

Components in **Amplifiers**: Gratifier, High White, Hot Solo+
Components in **Cabinets & Mics**: Control Room, Matched Cabinet Pro
Components in **Delay**: Delay Man, Replika GR, Tape Echo, Twin Delay
Components in **Distortion**: Big Fuzz, Skreamer, Treble Booster
Components in **Dynamics**: Tube Compressor
Components in **Modulation**: Phaser Nine, Rotator
Components in **Reverb**: Studio Reverb

## Big Fuzz

*Distortion*: Thick, sustaining fuzz modeled on the Electro-Harmonix Big Muff. Gilmour-style lead fuzz.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Volume | knob | 0.301 |
| Sustain | knob | 0.350 |
| Tone | knob | 0.370 |
| Bass | knob | 0.295 |
| Treble | knob | 0.500 |

## Control Room

*Cabinets & Mics*: Cabinet and microphone mixing room: blend up to 8 cab/mic channels with gain, pan, mute and solo per channel.

| Parameter | Kind | Baseline |
|---|---|---|
| Volume | knob | 0.671 |
| Gain 1 | knob | 0.000 |
| Gain 2 | knob | 0.000 |
| Gain 3 | knob | 0.000 |
| Gain 4 | knob | 0.000 |
| Gain 5 | knob | 1.000 |
| Gain 6 | knob | 1.000 |
| Gain 7 | knob | 1.000 |
| Gain 8 | knob | 0.732 |
| Pan 1 | knob | 0.500 |
| Pan 2 | knob | 0.500 |
| Pan 3 | knob | 0.500 |
| Pan 4 | knob | 0.500 |
| Pan 5 | knob | 0.500 |
| Pan 6 | knob | 0.500 |
| Pan 7 | knob | 0.500 |
| Pan 8 | knob | 1.000 |
| Mute 1 | switch | 1 |
| Mute 2 | switch | 1 |
| Mute 3 | switch | 1 |
| Mute 4 | switch | 1 |
| Mute 5 | switch | 0 |
| Mute 6 | switch | 0 |
| Mute 7 | switch | 0 |
| Mute 8 | switch | 0 |
| Solo 1 | switch | 0 |
| Solo 2 | switch | 0 |
| Solo 3 | switch | 0 |
| Solo 4 | switch | 0 |
| Solo 5 | switch | 0 |
| Solo 6 | switch | 0 |
| Solo 7 | switch | 0 |
| Solo 8 | switch | 0 |
| Setup | switch | 0 |
| Stereo | switch | 0 |
| Air | knob | 0.000 |
| Bass | knob | 0.500 |
| Treble | knob | 0.500 |

## Delay Man

*Delay*: Analog bucket-brigade delay with chorus/vibrato, modeled on the Electro-Harmonix Deluxe Memory Man.

| Parameter | Kind | Baseline |
|---|---|---|
| Sync | switch | 0 |
| Rate Sync | switch | 0 |
| Input | knob | 0.604 |
| Feedback | knob | 0.307 |
| Mix | knob | 0.292 |
| Time | knob | 0.412 |
| Depth | knob | 0.056 |
| Mode | switch | 0 |
| Treble | knob | 0.443 |
| Bass | knob | 0.647 |
| Acceleration | knob | 0.508 |
| Chorus Rate | knob | 0.189 |
| Vibrato Rate | knob | 0.500 |
| Mute | switch | 0 |

## Gratifier

*Amplifiers*: High-gain modern amp modeled on the Mesa/Boogie Dual Rectifier.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Master | knob | 0.612 |
| Gain | knob | 0.596 |
| Bass | knob | 0.500 |
| Mid | knob | 1.000 |
| Treble | knob | 0.500 |
| Presence | knob | 0.500 |
| VAC | knob | 0.500 |
| Sag | knob | 0.500 |
| Response | knob | 0.000 |
| Mode | switch | 0 |
| Bias | knob | 1.000 |
| Power | switch | 0 |

## High White

*Amplifiers*: Loud, clean-headroom British amp modeled on the Hiwatt DR103 (Normal and Brilliant channels). Classic David Gilmour / Pete Townshend amp.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Master | knob | 1.000 |
| Normal | knob | 0.347 |
| Brilliant | knob | 0.618 |
| Bass | knob | 0.427 |
| Mid | knob | 0.655 |
| Treble | knob | 0.490 |
| Presence | knob | 0.605 |
| Power | switch | 0 |
| VAC | knob | 0.746 |
| Sag | knob | 0.049 |
| Response | knob | 0.073 |
| Bias | knob | 1.000 |

## Hot Solo+

*Amplifiers*: Hot-rodded lead amp modeled on the Soldano SLO-100. Channel 0 = Normal, 1 = Overdrive.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Normal | knob | 0.739 |
| Overdrive | knob | 0.716 |
| Channel | switch | 1 |
| Bass | knob | 0.577 |
| Mid | knob | 0.445 |
| Treble | knob | 0.691 |
| Master | knob | 0.658 |
| Presence | knob | 0.895 |
| Depth | knob | 0.575 |
| Power | switch | 0 |
| VAC | knob | 0.500 |
| Sag | knob | 0.500 |
| Response | knob | 0.500 |
| Bias | knob | 0.500 |

## Matched Cabinet Pro

*Cabinets & Mics*: Cabinet that can be matched to each amp. Use "template" with the amp name to load the matching cab.

Known setups (`template = "..."`): `High White`, `Hot Solo+`

| Parameter | Kind | Baseline |
|---|---|---|
| Volume | knob | 0.615 |
| X-Fade | knob | 0.470 |
| Cabinet | switch | 5 |
| Cab A/B | switch | 0 |
| Stereo | switch | 0 |

## Phaser Nine

*Modulation*: Classic phaser modeled on the MXR Phase 90 family, with extra controls.

| Parameter | Kind | Baseline |
|---|---|---|
| Sync | switch | 0 |
| Rate | knob | 0.310 |
| Notches | switch | 7 |
| Color | knob | 0.000 |
| Invert | switch | 0 |
| Rotate | knob | 0.500 |
| Mix | knob | 0.500 |
| Depth | knob | 0.170 |
| Freq | knob | 0.476 |

## Replika GR

*Delay*: Native Instruments' Replika delay: modern, analog (BBD), tape, diffusion and vintage-digital styles.

| Parameter | Kind | Baseline |
|---|---|---|
| Mix | knob | 0.250 |
| Input | knob | 0.762 |
| Output | knob | 0.762 |
| Pan Dry | knob | 0.500 |
| Pan Wet | knob | 0.500 |
| Stereo Width | knob | 0.500 |
| Stereo Mode | switch | 1 |
| Time Mode | switch | 2 |
| Time | knob | 0.430 |
| Feedback | knob | 0.383 |
| Style | switch | 0 |
| Analog BBD Type | switch | 3 |
| Modern Saturation | knob | 0.000 |
| Modern Depth | knob | 0.000 |
| Modern Rate | knob | 0.150 |
| Modern Stereo | switch | 1 |
| Diffusion Amount | knob | 0.500 |
| Diffusion Size | knob | 0.500 |
| Diffusion Movement | knob | 0.500 |
| Diffusion Dense | switch | 1 |
| Analog Depth | knob | 0.000 |
| Analog Rate | knob | 0.000 |
| Analog Stereo | switch | 1 |
| Tape Sat | knob | 0.000 |
| Tape Age | knob | 0.000 |
| Tape Wow/Flutter | knob | 0.000 |
| Tape Noise | switch | 0 |
| VD Quality | switch | 3 |
| VD Depth | knob | 0.000 |
| VD Rate | knob | 0.000 |
| VD Stereo | switch | 1 |
| Lo Cut | knob | 0.000 |
| Hi Cut | knob | 0.905 |
| Ducking Amount | knob | 0.000 |
| Ducking Sensitivity | knob | 0.000 |
| Ducking Release | knob | 0.000 |
| Ducking Gain | knob | 0.000 |

## Rotator

*Modulation*: Rotating speaker (Leslie) simulation. Speed switch selects slow/fast.

| Parameter | Kind | Baseline |
|---|---|---|
| Speed | switch | 0 |
| Balance | knob | 0.500 |
| Pan | knob | 0.500 |
| Distance | knob | 0.500 |
| T Slow | knob | 0.500 |
| T Fast | knob | 0.500 |
| T Accel | knob | 0.500 |
| T Spread | knob | 0.500 |
| B Slow | knob | 0.500 |
| B Fast | knob | 0.500 |
| B Accel | knob | 0.500 |
| B Spread | knob | 0.500 |
| Cab | switch | 1 |
| Mix | knob | 0.235 |

## Skreamer

*Distortion*: Mid-boosting overdrive modeled on the Ibanez Tube Screamer. Often used as a clean boost in front of an amp.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Volume | knob | 0.257 |
| Tone | knob | 0.718 |
| Drive | knob | 0.775 |
| Bass | knob | 0.500 |
| Clean | knob | 0.500 |
| Bright | knob | 0.500 |

## Studio Reverb

*Reverb*: Studio-quality algorithmic reverb (rooms, halls, plates).

Known setups (`template = "..."`): `Jazzy`

| Parameter | Kind | Baseline |
|---|---|---|
| Mix | knob | 0.297 |
| Predelay | knob | 0.544 |
| Size | knob | 0.781 |
| Bright | knob | 0.500 |
| Treble | knob | 0.380 |
| Stereo | knob | 0.810 |
| Mute | switch | 0 |

## Tape Echo

*Delay*: Tape echo with two playback heads, wow/flutter, and a built-in spring reverb.

| Parameter | Kind | Baseline |
|---|---|---|
| Sync | switch | 1 |
| Head A | switch | 4 |
| Head B | switch | 3 |
| Speed | knob | 0.417 |
| Feedback | knob | 0.460 |
| Rev Bass | knob | 0.500 |
| Rev Treble | knob | 0.500 |
| Echo Volume | knob | 0.427 |
| Rev Volume | knob | 0.000 |
| Input Mute | switch | 0 |
| Dry Mute | switch | 0 |
| Echo Bass | knob | 0.418 |
| Echo Treble | knob | 0.443 |
| Dropouts | knob | 0.000 |
| Noise | knob | 0.000 |
| Warble | knob | 0.631 |
| Headroom | knob | 0.500 |
| Acceleration | knob | 0.500 |
| Head Mix | knob | 1.000 |
| Stereo | knob | 0.500 |
| Rev Time | knob | 0.500 |
| Spring Length | knob | 0.500 |

## Treble Booster

*Distortion*: Germanium treble booster modeled on the Dallas Rangemaster. Pushes the amp and brightens the tone.

| Parameter | Kind | Baseline |
|---|---|---|
| Boost | knob | 0.140 |
| Bright | knob | 0.823 |

## Tube Compressor

*Dynamics*: Tube-style compressor for sustain and evening out dynamics.

| Parameter | Kind | Baseline |
|---|---|---|
| Saturation | knob | 0.590 |
| Input | knob | 0.285 |
| Threshold | knob | 0.687 |
| Ratio | knob | 0.835 |
| Knee | knob | 0.540 |
| Dynamic | knob | 0.250 |
| Attack | knob | 0.240 |
| Release | knob | 0.122 |
| Output | knob | 0.667 |
| Sidechain | switch | 0 |

## Twin Delay

*Delay*: Stereo delay with independent left/right time, level and feedback.

| Parameter | Kind | Baseline |
|---|---|---|
| Sync | switch | 0 |
| Sync Pre | switch | 0 |
| Time L | knob | 0.316 |
| Time R | knob | 0.282 |
| Level L | knob | 0.500 |
| Level R | knob | 0.500 |
| Feedback L | knob | 0.500 |
| Feedback R | knob | 0.500 |
| Predelay L | knob | 0.000 |
| Predelay R | knob | 0.000 |
| X-FB | knob | 0.000 |
| Stereo Width | knob | 1.000 |
| Mix | knob | 0.347 |
| Mute | switch | 0 |


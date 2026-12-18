# Guitar Rig components available to ngrr

Knobs take 0..1, "NN%" or a clock position ("2:00"; 7:00 = min, 12:00 = half, 5:00 = max). Switches take whole numbers (0, 1, 2 ...). `enabled = true/false` turns a unit on or off (the On/Off parameter). Baseline = the value used when a parameter is left out.

Components in **Amplifiers**: AC Box, AC Box XV, Bass Invader, Bass Pro, Bass Rage, Chicago, Citrus, Cool Plex, Fire Breather, Fire Seeker, Gratifier, High White, Hot Plex, Hot Solo+, Jazz Amp, Jump, Lead 800, Plex, Rammfire, Reverb Delight, Super Fast 100, Twang Reverb, Tweed Delight, Tweedman, Ultrasonic, Van 51
Components in **Cabinets**: Cabinet IR Loader, Control Room, Control Room Pro, Matched Cabinet, Matched Cabinet Pro
Components in **Delay / Echo**: Delay Man, PsycheDelay, Quad Delay, Replika GR, Tape Echo, Traktor Delay, Twin Delay
Components in **Distortion**: Big Fuzz, Bite, Cat, Chainsaw, Demon, Digital LoFi, Dirt, Distortion, Fuzz, Gain Booster, Ivp Stomp, Kolor, MeZone, Mulholland Drive, Red Fuzz, Seattle Fuzz, Skreamer, Skreamer Deluxe, Sledgehammer, TransAmp, Treble Booster
Components in **Dynamics**: Fast Comp, Limiter, Maximizer, Noise Gate, Noise Reduction, Solid Buscomp, Solid Dynamics, Stomp Compressor, Supercharger, Supercharger GT, Transient Master, Tube Compressor, VC 160, VC 2A, VC 76, Volume Pedal
Components in **EQ**: Custom EQ, EQ Graphic, EQ Parametric, EQ Shelving, Solid EQ
Components in **Filters**: AutoFilter, Cry Wah, Doppel-Filter, Driver, Filterbank, Formant Filter, Peak Filter, Pro-Filter, Real Wah, Talk Wah, Wahwah
Components in **Legacy**: Cabinets & Mics, CabPanel
Components in **Modifiers**: Analog Sequencer, Envelope, Input Level, LFO, Step Sequencer
Components in **Modulation**: Choral, Electric Lady, Ensemble, Flair, Flanger, Freak, Phaser Nine, Phasis, Rotator, Stereo Tune, Stoned Phaser, Tape Wobble, Tremolo, Vintage Vibrato
Components in **Pitch**: Harmonic Synthesizer, Oktaver, Pitch Pedal, Resochord, Transpose Stretch
Components in **Reverb**: IceVerb, Little Reflektor, Octaverb, Raum, RC 24, RC 48, Reflektor, Replika Shimmer, Spring Reverb, Studio Reverb, Traktor Reverb, Vintage Verb
Components in **Routing**: Container, CrossOver, CrossOver B, CrossOver Mix, Split, Split B, Split Mix, SplitMS, SplitMS B, SplitMS Mix
Components in **Special FX**: Beat Slicer, Beatmasher, Gater, Grain Delay, Noise Machine, Reverse Grain, Ring Modulator, Ringmod

## AC Box

*Amplifiers*: British-style amp with a Normal channel and a Brilliant top-boost channel, plus tremolo. In the style of a Vox AC30.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| N Volume | knob | 0.330 |
| B Volume | knob | 0.795 |
| Treble | knob | 0.615 |
| Bass | knob | 0.984 |
| Tone Cut | knob | 0.350 |
| Speed | knob | 0.500 |
| Depth | knob | 0.655 |
| Power | switch | 0 |
| VAC | knob | 1.000 |
| Sag | knob | 0.500 |
| Response | knob | 0.320 |
| Bias | knob | 0.960 |
| GR5 Mode | switch | 0 |

## AC Box XV (shown in Guitar Rig as "AC BOX XV")

*Amplifiers*: Hand-wired British-style tube amp with switchable vibrato or tremolo.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Volume | knob | 1.000 |
| Tone Cut | knob | 0.840 |
| Depth | knob | 0.375 |
| Brilliance Freq | knob | 1.000 |
| Vibrato Speed | knob | 0.500 |
| Tremolo Speed | knob | 0.220 |
| Brilliance | switch | 1 |
| Effect Selector | switch | 0 |
| Tempo Sync | switch | 0 |

## Analog Sequencer

*Modifiers*: Modifier: moves parameters of other components over time. Its links to other components can't be set from a sheet yet, so on its own it does nothing.

| Parameter | Kind | Baseline |
|---|---|---|
| Step 1 | knob | 0.995 |
| Step 2 | knob | 1.000 |
| Step 3 | knob | 1.000 |
| Step 4 | knob | 1.000 |
| Step 5 | knob | 1.000 |
| Step 6 | knob | 0.262 |
| Step 7 | knob | 1.000 |
| Step 8 | knob | 0.262 |
| Step 9 | knob | 1.000 |
| Step 10 | knob | 1.000 |
| Step 11 | knob | 1.000 |
| Step 12 | knob | 1.000 |
| Step 13 | knob | 1.000 |
| Step 14 | knob | 0.212 |
| Step 15 | knob | 1.000 |
| Step 16 | knob | 0.262 |
| Slide | knob | 0.500 |
| Tempo | knob | 0.000 |
| Steps | switch | 16 |
| Inc Steps | switch | 0 |
| Dec Steps | switch | 0 |
| Mod Depth 1 | knob | 1.000 |
| Mod Depth 2 | knob | 0.500 |
| Mod Depth 3 | knob | 0.500 |
| Mod Depth 4 | knob | 0.500 |

## AutoFilter (shown in Guitar Rig as "Auto Filter")

*Filters*: Envelope filter: a multimode filter that follows your playing dynamics (auto-wah).

| Parameter | Kind | Baseline |
|---|---|---|
| Sens | knob | 0.252 |
| Direction | switch | 0 |
| Range | knob | 0.201 |
| Res | knob | 0.747 |
| Mode | knob | 0.395 |
| Attack | knob | 0.677 |
| Release | knob | 0.435 |
| Offset | knob | 0.180 |
| Mix | knob | 0.700 |
| Sidechain | switch | 0 |

## Bass Invader

*Amplifiers*: Bass amp in a 1980s-90s style: sweet clean tones that can be pushed into distortion.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Volume | knob | 0.575 |
| Treble | knob | 0.715 |
| Hi Mid | knob | 0.560 |
| Lo Mid | knob | 0.420 |
| Bass | knob | 0.470 |
| Boost | knob | 0.250 |
| Master | knob | 0.275 |
| Lo Cut | switch | 0 |
| Mid Contour | switch | 1 |
| Hi Boost | switch | 0 |

## Bass Pro

*Amplifiers*: Gritty bass amp with a graphic EQ and Ultra Lo / Ultra Hi boosts. In the style of an Ampeg SVT.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Master | knob | 0.487 |
| Gain | knob | 0.314 |
| Drive | knob | 0.523 |
| Bass | knob | 0.456 |
| Mid | knob | 0.338 |
| Mid Freq | knob | 0.719 |
| Treble | knob | 0.415 |
| Ultra Lo | switch | 0 |
| Bright | switch | 0 |
| Ultra Hi | switch | 1 |
| Graphic EQ | switch | 1 |
| 40 Hz | knob | 0.635 |
| 90 Hz | knob | 0.591 |
| 180 Hz | knob | 0.660 |
| 300 Hz | knob | 0.466 |
| 500 Hz | knob | 0.614 |
| 1 kHz | knob | 0.558 |
| 2 kHz | knob | 0.532 |
| 4 kHz | knob | 0.578 |
| 10 kHz | knob | 0.000 |
| EQ Volume | knob | 0.500 |
| GR4 Mode | switch | 0 |

## Bass Rage

*Amplifiers*: Powerful 300-watt tube bass amp; can be used as a preamp or a power amp.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Gain | knob | 0.545 |
| Ultra Low | switch | 0 |
| Ultra High | switch | 0 |
| Bass | knob | 0.555 |
| Midrange | knob | 0.675 |
| Frequency | switch | 2 |
| Treble | knob | 0.095 |
| Volume | knob | 0.390 |
| Output Selector | switch | 1 |

## Beat Slicer (shown in Guitar Rig as "Traktor's Beat Slicer")

*Special FX*: Captures a loop and replays its slices in rhythmic patterns.

| Parameter | Kind | Baseline |
|---|---|---|
| Pattern | knob | 0.168 |
| Style | knob | 0.096 |
| Buzz | knob | 1.000 |
| Mix | knob | 1.000 |
| Bar | switch | 0 |
| Gate | switch | 0 |

## Beatmasher (shown in Guitar Rig as "Traktor's Beat Masher")

*Special FX*: Captures a loop and rearranges it live: stutter, gate, repeat, reverse.

| Parameter | Kind | Baseline |
|---|---|---|
| Length | knob | 0.500 |
| Rotate | knob | 0.975 |
| Gate | knob | 0.728 |
| Mix | knob | 0.855 |
| Reverse | switch | 0 |
| Wrap | switch | 1 |

## Big Fuzz

*Distortion*: Thick, sustaining 1970s fuzz. In the style of an Electro-Harmonix Big Muff (Gilmour's lead fuzz).

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Volume | knob | 0.301 |
| Sustain | knob | 0.350 |
| Tone | knob | 0.370 |
| Bass | knob | 0.295 |
| Treble | knob | 0.500 |

## Bite

*Distortion*: Bit-depth and sample-rate reduction for lo-fi, old-sampler or video-game textures.

| Parameter | Kind | Baseline |
|---|---|---|
| Freq | knob | 1.000 |
| Jitter | knob | 0.710 |
| Pre Flt | knob | 0.358 |
| Post Flt | knob | 0.529 |
| Bit Depth | switch | 16 |
| Crunch | knob | 0.160 |
| Dither | knob | 0.000 |
| Expand | knob | 0.010 |
| DC | switch | 0 |
| HP | switch | 1 |
| Saturation | knob | 0.121 |
| Mix | knob | 0.625 |

## Cabinet IR Loader

*Cabinets*: Loads your own impulse responses (cabinets or rooms), up to four, with mixing and EQ.

| Parameter | Kind | Baseline |
|---|---|---|
| Volume | knob | 0.831 |
| Gain 1 | knob | 0.535 |
| Gain 2 | knob | 0.500 |
| Gain 3 | knob | 0.500 |
| Gain 4 | knob | 0.500 |
| Pan 1 | knob | 0.315 |
| Pan 2 | knob | 0.660 |
| Pan 3 | knob | 0.500 |
| Pan 4 | knob | 0.500 |
| Mute 1 | switch | 0 |
| Mute 2 | switch | 0 |
| Mute 3 | switch | 0 |
| Mute 4 | switch | 0 |
| Solo 1 | switch | 0 |
| Solo 2 | switch | 0 |
| Solo 3 | switch | 0 |
| Solo 4 | switch | 0 |
| Invert 1 | switch | 0 |
| Invert 2 | switch | 0 |
| Invert 3 | switch | 0 |
| Invert 4 | switch | 0 |
| Delay 1 | knob | 0.005 |
| Delay 2 | knob | 0.000 |
| Delay 3 | knob | 0.000 |
| Delay 4 | knob | 0.000 |
| EQ On 1 | switch | 0 |
| EQ On 2 | switch | 0 |
| EQ On 3 | switch | 0 |
| EQ On 4 | switch | 0 |
| Low Cut 1 | knob | 0.000 |
| Low Cut 2 | knob | 0.000 |
| Low Cut 3 | knob | 0.000 |
| Low Cut 4 | knob | 0.000 |
| High Cut 1 | knob | 1.000 |
| High Cut 2 | knob | 1.000 |
| High Cut 3 | knob | 1.000 |
| High Cut 4 | knob | 1.000 |
| Low Shelf 1 | knob | 0.500 |
| Low Shelf 2 | knob | 0.500 |
| Low Shelf 3 | knob | 0.500 |
| Low Shelf 4 | knob | 0.500 |
| High Shelf 1 | knob | 0.500 |
| High Shelf 2 | knob | 0.500 |
| High Shelf 3 | knob | 0.500 |
| High Shelf 4 | knob | 0.500 |
| Mid Gain 1 | knob | 0.500 |
| Mid Gain 2 | knob | 0.500 |
| Mid Gain 3 | knob | 0.500 |
| Mid Gain 4 | knob | 0.500 |
| Mid Freq 1 | knob | 0.500 |
| Mid Freq 2 | knob | 0.500 |
| Mid Freq 3 | knob | 0.500 |
| Mid Freq 4 | knob | 0.500 |
| Mid Q 1 | knob | 0.500 |
| Mid Q 2 | knob | 0.500 |
| Mid Q 3 | knob | 0.500 |
| Mid Q 4 | knob | 0.500 |
| EQ Out 1 | knob | 0.500 |
| EQ Out 2 | knob | 0.500 |
| EQ Out 3 | knob | 0.500 |
| EQ Out 4 | knob | 0.500 |
| Stereo | switch | 0 |
| Air | knob | 0.220 |
| Bass | knob | 0.500 |
| Treble | knob | 0.500 |
| Auto Align | switch | 1 |

## Cabinets & Mics

*Legacy*: Old cabinet, microphone and room emulation, kept for compatibility with older presets. Prefer Matched Cabinet Pro or Control Room Pro.

| Parameter | Kind | Baseline |
|---|---|---|
| Volume | knob | 0.306 |

## CabPanel

*Legacy*: Guitar Rig 4-era cabinet panel, kept for old presets. Prefer Matched Cabinet Pro or Control Room Pro.

| Parameter | Kind | Baseline |
|---|---|---|
| Volume | knob | 0.594 |
| Pan | knob | 0.500 |
| Air | knob | 0.000 |
| Distance | knob | 0.000 |
| Bass | knob | 0.500 |
| Treble | knob | 0.500 |
| Size | knob | 0.500 |
| Cabinet | switch | 27 |
| Phase | switch | 0 |
| Mic | switch | 0 |
| Mic Pos | switch | 0 |

## Cat

*Distortion*: Dynamic, responsive distortion for blues and rock, rhythm or lead. In the style of a ProCo RAT.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 1 |
| Volume | knob | 0.554 |
| Distortion | knob | 0.616 |
| Filter | knob | 0.414 |
| Bass | knob | 0.500 |
| Balls | knob | 0.500 |
| Treble | knob | 0.500 |
| Tone | knob | 0.500 |

## Chainsaw

*Distortion*: Buzzing, aggressive 1980s distortion pedal voiced to sound like a British amp stack.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Distortion | knob | 1.000 |
| Low | knob | 1.000 |
| High | knob | 1.000 |
| Volume | knob | 0.355 |

## Chicago

*Amplifiers*: Dirty, fuzzy 1950s-style amp for early rock and roll, or for roughing up other sounds.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Volume | knob | 0.360 |
| Tone | knob | 0.485 |
| Bright | switch | 1 |
| Mod | switch | 1 |

## Choral

*Modulation*: Chorus with four modes, from lush to clean, after 1970s-80s synth and rack choruses.

| Parameter | Kind | Baseline |
|---|---|---|
| Mode | switch | 0 |
| Voices | knob | 0.175 |
| Delay | knob | 0.380 |
| Feedback | knob | 0.000 |
| Rate | knob | 0.000 |
| Amount | knob | 0.535 |
| Width | knob | 1.000 |
| Mix | knob | 1.000 |
| Scatter | switch | 1 |
| Invert | switch | 0 |

## Citrus

*Amplifiers*: 120-watt British amp from clean to gritty distortion. In the style of an Orange head.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Lo Cut | knob | 0.000 |
| Bass | knob | 0.477 |
| Treble | knob | 0.796 |
| Presence | knob | 0.688 |
| Gain | knob | 0.465 |
| Master | knob | 0.415 |
| Power | switch | 0 |
| VAC | knob | 0.500 |
| Sag | knob | 0.500 |
| Response | knob | 0.000 |
| Bias | knob | 1.000 |
| Bright | switch | 0 |

## Container

*Routing*: Part of a split rack or container. Recorded for completeness; can't be built from a sheet yet.

Contains nested components; only its top-level parameters can be set.

| Parameter | Kind | Baseline |
|---|---|---|
| Control 1 | knob | 1.000 |
| Control 2 | knob | 0.000 |
| Control 3 | knob | 0.000 |
| Control 4 | knob | 0.255 |
| Control 5 | knob | 0.000 |
| Control 6 | knob | 0.000 |
| Control 7 | knob | 0.500 |
| Control 8 | knob | 0.500 |
| Control 9 | knob | 0.500 |
| Control 10 | knob | 0.500 |
| Control 11 | knob | 0.500 |
| Control 12 | knob | 0.500 |
| Control 13 | knob | 0.500 |
| Control 14 | knob | 0.500 |
| Control 15 | knob | 0.500 |
| Control 16 | knob | 0.500 |

## Control Room

*Cabinets*: Cabinet recorded with eight classic microphones at different positions, mixed and phase-aligned.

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

## Control Room Pro

*Cabinets*: Custom recording setup: up to eight channels, each with its own cabinet, microphone and position.

| Parameter | Kind | Baseline |
|---|---|---|
| Volume | knob | 0.954 |
| Gain 1 | knob | 0.468 |
| Gain 2 | knob | 0.505 |
| Gain 3 | knob | 0.520 |
| Gain 4 | knob | 0.500 |
| Gain 5 | knob | 0.500 |
| Gain 6 | knob | 0.500 |
| Gain 7 | knob | 0.500 |
| Gain 8 | knob | 0.000 |
| Pan 1 | knob | 0.500 |
| Pan 2 | knob | 0.500 |
| Pan 3 | knob | 0.500 |
| Pan 4 | knob | 0.500 |
| Pan 5 | knob | 0.500 |
| Pan 6 | knob | 0.500 |
| Pan 7 | knob | 0.500 |
| Pan 8 | knob | 0.500 |
| Mute 1 | switch | 0 |
| Mute 2 | switch | 0 |
| Mute 3 | switch | 0 |
| Mute 4 | switch | 0 |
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
| Invert 1 | switch | 0 |
| Invert 2 | switch | 0 |
| Invert 3 | switch | 0 |
| Invert 4 | switch | 0 |
| Invert 5 | switch | 0 |
| Invert 6 | switch | 0 |
| Invert 7 | switch | 0 |
| Invert 8 | switch | 0 |
| Phase 1 | knob | 0.580 |
| Phase 2 | knob | 0.780 |
| Phase 3 | knob | 0.000 |
| Phase 4 | knob | 0.000 |
| Phase 5 | knob | 0.000 |
| Phase 6 | knob | 0.000 |
| Phase 7 | knob | 0.000 |
| Phase 8 | knob | 0.000 |
| Room 1 | knob | 0.445 |
| Room 2 | knob | 0.005 |
| Room 3 | knob | 0.000 |
| Room 4 | knob | 0.000 |
| Room 5 | knob | 0.000 |
| Room 6 | knob | 0.000 |
| Room 7 | knob | 0.000 |
| Room 8 | knob | 0.000 |
| Room Mute 1 | switch | 0 |
| Room Mute 2 | switch | 0 |
| Room Mute 3 | switch | 0 |
| Room Mute 4 | switch | 0 |
| Room Mute 5 | switch | 0 |
| Room Mute 6 | switch | 0 |
| Room Mute 7 | switch | 0 |
| Room Mute 8 | switch | 0 |
| Stereo | switch | 0 |
| Air | knob | 0.320 |
| Bass | knob | 0.500 |
| Treble | knob | 0.450 |
| Cabinet 1 | switch | 12 |
| Mic 1 | switch | 1 |
| Mic Pos 1 | switch | 0 |
| Cabinet 2 | switch | 4 |
| Mic 2 | switch | 3 |
| Mic Pos 2 | switch | 0 |
| Cabinet 3 | switch | 0 |
| Mic 3 | switch | 0 |
| Mic Pos 3 | switch | 0 |
| Cabinet 4 | switch | 1 |
| Mic 4 | switch | 0 |
| Mic Pos 4 | switch | 0 |
| Cabinet 5 | switch | 1 |
| Mic 5 | switch | 0 |
| Mic Pos 5 | switch | 0 |
| Cabinet 6 | switch | 1 |
| Mic 6 | switch | 0 |
| Mic Pos 6 | switch | 0 |
| Cabinet 7 | switch | 1 |
| Mic 7 | switch | 0 |
| Mic Pos 7 | switch | 0 |
| Cabinet 8 | switch | 12 |
| Mic 8 | switch | 0 |
| Mic Pos 8 | switch | 0 |

## Cool Plex

*Amplifiers*: Clean, slightly saturated vintage British amp with two blendable channels. In the style of a Marshall Plexi.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 1 |
| Bright Volume | knob | 0.235 |
| Warm Volume | knob | 0.805 |
| Bass | knob | 0.565 |
| Mid | knob | 0.625 |
| Treble | knob | 0.880 |
| Presence | knob | 0.795 |
| Power | switch | 1 |
| Variac | knob | 0.738 |
| Sag | knob | 0.304 |
| Response | knob | 1.000 |
| Bias | knob | 0.689 |

## CrossOver

*Routing*: Part of a split rack or container. Recorded for completeness; can't be built from a sheet yet.

| Parameter | Kind | Baseline |
|---|---|---|

## CrossOver B

*Routing*: Part of a split rack or container. Recorded for completeness; can't be built from a sheet yet.

| Parameter | Kind | Baseline |
|---|---|---|

## CrossOver Mix

*Routing*: Part of a split rack or container. Recorded for completeness; can't be built from a sheet yet.

| Parameter | Kind | Baseline |
|---|---|---|
| Pan Low | knob | 0.500 |
| Pan High | knob | 0.500 |
| X-Fade | knob | 0.495 |
| Freq | knob | 0.500 |
| Invert | switch | 0 |

## Cry Wah

*Filters*: Classic wah pedal. In the style of a Dunlop Cry Baby.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Wah | knob | 1.000 |

## Custom EQ

*EQ*: Warm three-control EQ with a mid-scoop, after a popular vintage equalizer.

| Parameter | Kind | Baseline |
|---|---|---|
| Tone | knob | 0.365 |
| Output | knob | 0.555 |
| Freq | knob | 0.866 |
| Scoop | knob | 0.235 |

## Delay Man

*Delay / Echo*: Warm analog-style delay with built-in chorus and vibrato. In the style of an Electro-Harmonix Deluxe Memory Man.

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

## Demon (shown in Guitar Rig as "Demon Distortion")

*Distortion*: Sustaining, sharp hard-rock distortion pedal with a mid-scoop control.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 1 |
| Volume | knob | 0.406 |
| Gain | knob | 0.663 |
| Bass | knob | 0.516 |
| Mid | knob | 0.290 |
| Treble | knob | 0.295 |
| Scoop | switch | 0 |
| Bottom | knob | 0.746 |
| Boost | knob | 0.631 |
| Bass Freq | knob | 0.500 |
| Mid Freq | knob | 0.352 |
| Treble Freq | knob | 0.500 |
| Bright | knob | 0.394 |

## Digital LoFi (shown in Guitar Rig as "Traktor's Digital LoFi")

*Distortion*: Degrades the signal by lowering sample rate and bit depth.

| Parameter | Kind | Baseline |
|---|---|---|
| S-Rate | knob | 0.185 |
| Smooth | knob | 0.500 |
| Crush | knob | 0.145 |
| Mix | knob | 0.760 |
| Spread | switch | 1 |

## Dirt

*Distortion*: Two diode-clipping distortion stages with selectable modes, routing and wave folding.

| Parameter | Kind | Baseline |
|---|---|---|
| Mode A | switch | 1 |
| Amount A | knob | 0.500 |
| Safety A | switch | 1 |
| Drive A | knob | 0.450 |
| Bias A | knob | 0.250 |
| Tilt A | knob | 0.500 |
| Mode B | switch | 1 |
| Amount B | knob | 0.500 |
| Safety B | switch | 1 |
| Drive B | knob | 0.475 |
| Bias B | knob | 0.170 |
| Tilt B | knob | 0.500 |
| FX Trim | knob | 0.750 |
| Routing | switch | 0 |
| Mix | knob | 0.705 |
| Blend | knob | 0.500 |

## Distortion

*Distortion*: Classic distortion pedal with tone controls. In the style of a Boss DS-1.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Tone | knob | 0.375 |
| Volume | knob | 0.538 |
| Distortion | knob | 0.345 |
| Bass | knob | 0.557 |
| Mid | knob | 0.705 |
| Treble | knob | 0.492 |

## Doppel-Filter

*Filters*: Dual stereo synth filter with morphing modes, self-oscillation and FM.

| Parameter | Kind | Baseline |
|---|---|---|
| Cutoff A | knob | 0.620 |
| Resonance A | knob | 0.120 |
| Drive A | knob | 0.000 |
| Spread A | knob | 0.500 |
| Mode A | knob | 0.000 |
| Cutoff B | knob | 0.515 |
| Resonance B | knob | 0.250 |
| Drive B | knob | 0.000 |
| Spread B | knob | 0.500 |
| Mode B | knob | 1.000 |
| Mix | knob | 0.475 |
| Routing | switch | 1 |
| Safety | switch | 0 |
| FM Amount A | knob | 0.000 |
| FM Amount B | knob | 0.000 |
| FM Sidechain | switch | 0 |

## Driver

*Filters*: Distortion plus a state-variable filter with envelope and audio-rate modulation, for unusual tones.

| Parameter | Kind | Baseline |
|---|---|---|
| Input | knob | 0.500 |
| Resonance | knob | 0.325 |
| Frequency | knob | 0.750 |
| Distortion | knob | 0.505 |
| Color | knob | 0.850 |
| Filter Type | switch | 0 |
| Output | knob | 0.500 |
| ENV.Input | switch | 0 |
| Smooth | knob | 0.000 |
| Release | knob | 0.230 |
| F.ENV Modulation | knob | 0.000 |
| F.ENV Polarity | switch | 0 |
| D.ENV Polarity | switch | 0 |
| D.ENV Modulation | knob | 0.000 |
| AM.Mode | switch | 0 |
| AM.Input | switch | 0 |
| Clip Cut | knob | 0.590 |
| Lag | knob | 0.740 |
| AM.ENV Modulation | knob | 0.500 |
| Rate | knob | 0.260 |
| Range | switch | 0 |
| F.AM Modulation | knob | 0.000 |
| D.AM Modulation | knob | 0.000 |

## Electric Lady

*Modulation*: Flanger from subtle to jet-plane sweeps, with a static filter mode. In the style of an Electro-Harmonix Electric Mistress.

| Parameter | Kind | Baseline |
|---|---|---|
| Sync | switch | 0 |
| Color | knob | 0.240 |
| Depth | knob | 0.215 |
| Rate | knob | 0.500 |
| Static | switch | 0 |
| Invert | switch | 0 |
| Rotate | knob | 0.500 |
| Mix | knob | 0.255 |

## Ensemble

*Modulation*: Rich chorus and vibrato with detuned voices, after a classic chorus unit.

| Parameter | Kind | Baseline |
|---|---|---|
| Sync | switch | 0 |
| Volume | knob | 0.435 |
| Mode | switch | 0 |
| Intensity | knob | 0.385 |
| Depth | knob | 0.500 |
| Rate | knob | 0.500 |
| Bass | knob | 0.500 |
| Mid | knob | 0.500 |
| Treble | knob | 0.500 |
| Mix | knob | 0.500 |
| Delay | knob | 0.500 |
| Stereo | knob | 0.500 |

## Envelope

*Modifiers*: Modifier: moves parameters of other components over time. Its links to other components can't be set from a sheet yet, so on its own it does nothing.

| Parameter | Kind | Baseline |
|---|---|---|
| Sync | switch | 1 |
| Loop | switch | 0 |
| Release | switch | 0 |
| Auto | switch | 1 |
| Mod Depth 1 | knob | 1.000 |
| Mod Depth 2 | knob | 0.500 |
| Mod Depth 3 | knob | 0.500 |
| Mod Depth 4 | knob | 0.500 |
| Sidechain | switch | 0 |

## EQ Graphic (shown in Guitar Rig as "Equalizer Graphic")

*EQ*: Eight-band graphic EQ with adjustable range and frequencies.

| Parameter | Kind | Baseline |
|---|---|---|
| Output | knob | 0.500 |
| Min Freq | knob | 0.500 |
| Max Freq | knob | 0.500 |
| Gain Range | knob | 0.500 |
| Band 1 | knob | 0.500 |
| Band 2 | knob | 0.603 |
| Band 3 | knob | 0.500 |
| Band 4 | knob | 0.500 |
| Band 5 | knob | 0.621 |
| Band 6 | knob | 0.500 |
| Band 7 | knob | 0.500 |
| Band 8 | knob | 0.534 |

## EQ Parametric (shown in Guitar Rig as "Equalizer Parametric")

*EQ*: Two-band parametric EQ (frequency, gain, Q).

| Parameter | Kind | Baseline |
|---|---|---|
| Output | knob | 0.500 |
| Freq 1 | knob | 0.400 |
| Gain 1 | knob | 0.500 |
| Q 1 | knob | 0.500 |
| Freq 2 | knob | 0.750 |
| Gain 2 | knob | 0.435 |
| Q 2 | knob | 0.500 |

## EQ Shelving (shown in Guitar Rig as "Equalizer Shelving")

*EQ*: Two-band shelving EQ for low and high boost or cut.

| Parameter | Kind | Baseline |
|---|---|---|
| Output | knob | 0.500 |
| Lo Freq | knob | 0.290 |
| Lo Gain | knob | 0.362 |
| Hi Freq | knob | 0.600 |
| Hi Gain | knob | 0.500 |

## Fast Comp

*Dynamics*: Fast-reacting compressor for percussive, transient-heavy playing.

| Parameter | Kind | Baseline |
|---|---|---|
| Input | knob | 0.220 |
| Makeup | knob | 0.500 |
| Attack | knob | 0.245 |
| Sidechain | switch | 0 |

## Filterbank

*Filters*: Eight pairs of resonant band-pass filters for sculpting the spectrum.

| Parameter | Kind | Baseline |
|---|---|---|
| Shift | knob | 0.680 |
| Stretch | knob | 0.855 |
| Res | knob | 0.508 |
| Band Split | knob | 0.000 |
| LR Split | knob | 0.500 |
| Mix | knob | 1.000 |
| Stereo | switch | 1 |
| Band1 | knob | 0.490 |
| Band2 | knob | 0.305 |
| Band3 | knob | 0.495 |
| Band4 | knob | 0.475 |
| Band5 | knob | 0.695 |
| Band6 | knob | 0.745 |
| Band7 | knob | 0.670 |
| Band8 | knob | 0.505 |

## Fire Breather

*Amplifiers*: Modern amp with a tight, clear low end; covers blues to metal.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Gain | knob | 0.775 |
| Low | knob | 0.525 |
| Mid | knob | 1.000 |
| Treble | knob | 0.385 |
| Master | knob | 1.000 |
| Gain Mode | switch | 2 |

## Fire Seeker

*Amplifiers*: Hand-wired American boutique amp, companion to the Fire Breather, with a similar range.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Master | knob | 0.145 |
| Gain | knob | 0.630 |
| Gain Mode | switch | 0 |
| Low | knob | 0.350 |
| Mid | knob | 0.500 |
| Treble | knob | 0.390 |

## Flair

*Modulation*: Flanger with standard, through-zero and scan modes.

| Parameter | Kind | Baseline |
|---|---|---|
| Pitch | switch | 31 |
| Feedback | knob | 0.400 |
| Chord | switch | 23 |
| Voices | knob | 0.725 |
| Detune | knob | 0.305 |
| Damping | knob | 0.265 |
| Width | knob | 0.500 |
| Mix | knob | 0.500 |
| Invert | switch | 0 |
| Mode | switch | 1 |
| Offset | knob | 0.000 |
| Scan Mode | switch | 0 |
| LFO Sync | switch | 0 |
| Sync Mode | switch | 0 |
| Rate | knob | 0.360 |
| Numerator | switch | 1 |
| Denominator | switch | 2 |
| Amount | knob | 0.635 |

## Flanger (shown in Guitar Rig as "Flanger Chorus")

*Modulation*: Delay-based chorus, vibrato and flanger.

| Parameter | Kind | Baseline |
|---|---|---|
| Sync | switch | 0 |
| Mode | switch | 0 |
| Rate | knob | 0.500 |
| Intensity | knob | 0.720 |
| Width | knob | 0.500 |
| Spread | switch | 1 |

## Formant Filter (shown in Guitar Rig as "Traktor's Formant Filter")

*Filters*: Adds vowel-like formant characters to the sound.

| Parameter | Kind | Baseline |
|---|---|---|
| Talk | knob | 0.700 |
| Size | knob | 0.295 |
| Sharp | knob | 0.169 |
| Mix | knob | 0.605 |
| Color | switch | 1 |

## Freak

*Modulation*: Ring and amplitude modulation with frequency shifting, for metallic or tremolo textures.

| Parameter | Kind | Baseline |
|---|---|---|
| Demod | switch | 0 |
| Tuning | knob | 0.500 |
| Carrier | knob | 1.000 |
| Width | knob | 0.500 |
| Gate | switch | 1 |
| Range | switch | 1 |
| Freq | knob | 0.540 |
| Antifold | knob | 0.000 |
| Stereo | knob | 0.500 |
| BP Filter | switch | 0 |
| BP Freq | knob | 0.500 |
| Contour | knob | 0.500 |
| Release | knob | 0.500 |
| Ext. SC | switch | 0 |
| Type | knob | 0.520 |
| Harmonics | knob | 0.400 |
| Feedback | knob | 0.000 |
| Mix | knob | 1.000 |
| FX Mode | switch | 1 |

## Fuzz

*Distortion*: Harmonically rich 1960s fuzz for lead and vintage rhythm. In the style of a Fuzz Face.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Volume | knob | 0.665 |
| Fuzz | knob | 0.000 |
| Bass | knob | 0.500 |
| Treble | knob | 0.607 |

## Gain Booster

*Distortion*: Simple clean boost: push an amp into overdrive or lift a weak signal anywhere in the rack.

| Parameter | Kind | Baseline |
|---|---|---|
| Boost | knob | 0.215 |

## Gater (shown in Guitar Rig as "Traktor's Gater")

*Special FX*: Rhythmically mutes the sound (gating); can also generate rhythmic noise.

| Parameter | Kind | Baseline |
|---|---|---|
| Rate | knob | 0.832 |
| Shape | knob | 0.900 |
| Noise | knob | 0.000 |
| Mix | knob | 1.000 |
| Stutter | switch | 0 |
| Wet | switch | 0 |
| Gate | switch | 0 |
| Free | switch | 0 |

## Grain Delay

*Special FX*: Granular delay that slices the sound into grains, pitch-shifts and stretches them.

| Parameter | Kind | Baseline |
|---|---|---|
| Sync | switch | 0 |
| Pitch | knob | 0.495 |
| Fine | knob | 0.543 |
| Size | knob | 0.025 |
| Jitter | knob | 0.147 |
| Reverse | switch | 0 |
| Freeze | switch | 0 |
| Space | knob | 0.417 |
| Density | knob | 0.165 |
| Mod | knob | 0.285 |
| Stereo | knob | 0.500 |
| Mix | knob | 0.519 |
| Lo Cut | knob | 0.000 |
| Hi Cut | knob | 1.000 |
| Drive | knob | 0.161 |
| Mute | switch | 0 |

## Gratifier

*Amplifiers*: Four-channel American high-gain head, clean to heavy. In the style of a Mesa/Boogie Dual Rectifier.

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

## Harmonic Synthesizer

*Pitch*: Tracks your pitch and adds synth-like voices controlled by your playing.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 1 |
| Trig | knob | 0.000 |
| Sub | knob | 0.935 |
| Dry | knob | 0.620 |
| Octave | knob | 0.000 |
| Square | knob | 0.000 |
| Delay | knob | 0.010 |
| Res | knob | 0.000 |
| Start Freq | knob | 1.000 |
| Stop Freq | knob | 0.995 |
| Rate | knob | 0.000 |
| Mode | switch | 0 |
| Thresh | knob | 0.148 |

## High White

*Amplifiers*: Loud British amp with a clean Normal and an aggressive Brilliant channel; lots of clean headroom. In the style of a Hiwatt DR103 (David Gilmour, Pete Townshend).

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

## Hot Plex

*Amplifiers*: Vintage British amp with extra gain for strong distortion; two blendable channels. A hotter Plexi style.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Volume I | knob | 0.435 |
| Volume II | knob | 0.590 |
| Bass | knob | 0.448 |
| Mid | knob | 0.572 |
| Treble | knob | 0.556 |
| Presence | knob | 0.470 |
| Power | switch | 0 |
| VAC | knob | 0.500 |
| Sag | knob | 0.500 |
| Response | knob | 0.000 |
| Bias | knob | 0.886 |

## Hot Solo+

*Amplifiers*: Two-channel lead amp: low-gain Normal and high-gain Overdrive (Channel 0/1) for modern rock. In the style of a Soldano SLO-100.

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

## IceVerb (shown in Guitar Rig as "Iceverb")

*Reverb*: Colorful reverb with a resonant pre-filter and freeze.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Color | knob | 0.742 |
| Ice | knob | 0.275 |
| Size | knob | 0.750 |
| Mix | knob | 0.255 |
| Mute | switch | 0 |
| Freeze | switch | 0 |

## Input Level

*Modifiers*: Modifier: moves parameters of other components over time. Its links to other components can't be set from a sheet yet, so on its own it does nothing.

| Parameter | Kind | Baseline |
|---|---|---|
| Level | knob | 0.500 |
| Offset | knob | 0.500 |
| Attack | knob | 0.500 |
| Decay | knob | 0.500 |
| Mod Depth 1 | knob | 0.985 |
| Mod Depth 2 | knob | 1.000 |
| Mod Depth 3 | knob | 0.623 |
| Mod Depth 4 | knob | 0.500 |
| Sidechain | switch | 0 |

## Ivp Stomp (shown in Guitar Rig as "IVP Stomp")

*Distortion*: Saturated preamp-style distortion with bass and treble, after a classic rack preamp.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Gain | knob | 1.000 |
| Bass | knob | 0.595 |
| Treble | knob | 0.500 |
| Volume | knob | 0.370 |

## Jazz Amp

*Amplifiers*: Warm, very clean amp with built-in vibrato or chorus. In the style of a Roland JC-120.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 1 |
| Volume | knob | 0.553 |
| Bass | knob | 0.553 |
| Mid | knob | 0.580 |
| Treble | knob | 0.412 |
| Bright | switch | 0 |
| Rate | knob | 0.500 |
| Depth | knob | 0.500 |
| FX Mode | switch | 0 |

## Jump

*Amplifiers*: Early-1980s British amp, a smoother variant of the Lead 800 with two gain modes.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 1 |
| Preamp | knob | 0.645 |
| Master | knob | 0.475 |
| Bass | knob | 0.535 |
| Mid | knob | 0.550 |
| Treble | knob | 0.550 |
| Presence | knob | 0.645 |
| Power | switch | 0 |
| VAC | knob | 0.500 |
| Sag | knob | 0.500 |
| Response | knob | 0.024 |
| Bias | knob | 1.000 |
| Gain Mode | switch | 1 |

## Kolor

*Distortion*: Ten distortion and saturation algorithms with a flexible EQ and a bass saver.

| Parameter | Kind | Baseline |
|---|---|---|
| Algorithm | switch | 3 |
| Boost Level | knob | 0.250 |
| Gain Boost | switch | 0 |
| Drive | knob | 0.200 |
| Bass Saver | knob | 0.000 |
| Volume | knob | 0.480 |
| Mix | knob | 1.000 |
| LP | knob | 1.000 |
| HP | knob | 0.000 |
| Bass | knob | 0.500 |
| Mid | knob | 0.500 |
| Mid F | knob | 0.500 |
| Mid Q | knob | 0.500 |
| Treble | knob | 0.500 |

## Lead 800

*Amplifiers*: Vintage British amp for bright, edgy rock and lead tones. In the style of a Marshall JCM800.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Preamp | knob | 0.640 |
| Master | knob | 0.585 |
| Bass | knob | 0.450 |
| Mid | knob | 0.370 |
| Treble | knob | 0.665 |
| Presence | knob | 0.690 |
| Power | switch | 0 |
| VAC | knob | 0.680 |
| Sag | knob | 0.525 |
| Response | knob | 0.000 |
| Bias | knob | 0.976 |
| Boost | switch | 1 |
| GR4 Mode | switch | 0 |

## LFO

*Modifiers*: Modifier: moves parameters of other components over time. Its links to other components can't be set from a sheet yet, so on its own it does nothing.

| Parameter | Kind | Baseline |
|---|---|---|
| Sync | switch | 0 |
| Waveform | switch | 0 |
| Rate | knob | 0.000 |
| Phase Offset | knob | 0.500 |
| Amp Offset | knob | 0.500 |
| Auto Trig | switch | 0 |
| Mod Depth 1 | knob | 0.637 |
| Mod Depth 2 | knob | 0.445 |
| Mod Depth 3 | knob | 0.500 |
| Mod Depth 4 | knob | 0.500 |
| Sidechain | switch | 0 |

## Limiter

*Dynamics*: Fast, high-ratio limiter to stop clipping or to squash the sound.

| Parameter | Kind | Baseline |
|---|---|---|
| Limit | knob | 0.500 |
| Release | knob | 0.500 |
| Hold | knob | 0.500 |
| Input | knob | 0.500 |

## Little Reflektor

*Reverb*: Zero-latency convolution reverb with eight spaces.

| Parameter | Kind | Baseline |
|---|---|---|
| Mix | knob | 0.000 |
| Decay | knob | 0.664 |
| Low Cut | knob | 0.000 |
| Mute | switch | 0 |
| IR Selector | knob | 0.857 |

## Matched Cabinet

*Cabinets*: Cabinet matched to the amps, with an A/B microphone blend and room control.

| Parameter | Kind | Baseline |
|---|---|---|
| Volume | knob | 0.484 |
| X-Fade | knob | 0.568 |
| Air | knob | 0.420 |
| Cabinet | switch | 13 |
| Stereo | switch | 0 |

## Matched Cabinet Pro

*Cabinets*: Cabinet matched to the amps, with a virtual room and a cabinet/room blend. Set Cabinet to the number listed for your amp (see the Cabinet note).

| Parameter | Kind | Baseline |
|---|---|---|
| Volume | knob | 0.615 |
| X-Fade | knob | 0.470 |
| Cabinet (matching cab per amp: AC Box = 2, AC Box XV = 2, Bass Invader = 19, Bass Pro = 1, Chicago = 18, Citrus = 2, Cool Plex = 3, Fire Breather = 20, Fire Seeker = 5, Gratifier = 4, High White = 5, Hot Plex = 6, Hot Solo+ = 7, Jazz Amp = 8, Jump = 24, Lead 800 = 10, Plex = 11, Rammfire = 10, Reverb Delight = 24, Super Fast 100 = 22, Twang Reverb = 13, Tweed Delight = 14, Ultrasonic = 16, Van 51 = 17) | switch | 5 |
| Cab A/B | switch | 0 |
| Stereo | switch | 0 |

## Maximizer

*Dynamics*: Transparent loudness limiter for peak control (iZotope IRC).

| Parameter | Kind | Baseline |
|---|---|---|
| Input | knob | 0.500 |
| Threshold | knob | -4.000 |
| Ceiling | knob | -0.500 |
| Character | knob | 2.000 |
| Link Ceiling Threshold | switch | 0 |

## MeZone (shown in Guitar Rig as "Mezone")

*Distortion*: Metal distortion with pre and post tone controls. In the style of a Boss Metal Zone.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Volume | knob | 0.578 |
| Bass | knob | 0.000 |
| Mid | knob | 0.495 |
| Mid Freq | knob | 0.871 |
| Treble | knob | 0.684 |
| Distortion | knob | 0.315 |
| Pre Bass | knob | 0.500 |
| Pre Mid-Q | knob | 0.484 |
| Pre Mid Freq | knob | 0.320 |
| Pre Treble | knob | 0.311 |

## Mulholland Drive (shown in Guitar Rig as "Traktor's Mulholland Drive")

*Distortion*: Two overdrive stages with feedback, which can turn into a sound generator.

| Parameter | Kind | Baseline |
|---|---|---|
| Drive | knob | 0.935 |
| Feedback | knob | 0.300 |
| Tone | knob | 0.380 |
| Mix | knob | 0.595 |
| FB (-) | switch | 1 |
| Gate | switch | 1 |

## Noise Gate

*Dynamics*: Silences the signal when you're not playing.

| Parameter | Kind | Baseline |
|---|---|---|
| Threshold | knob | 0.425 |
| Hold | knob | 0.000 |
| Attack | knob | 0.000 |
| Release | knob | 0.565 |

## Noise Machine

*Special FX*: Adds looped lo-fi noise and hum (tape, VHS, vinyl, mains hum).

| Parameter | Kind | Baseline |
|---|---|---|
| Output | knob | 0.500 |
| Dry | knob | 0.500 |
| Wet | knob | 0.260 |
| Noise | knob | 0.500 |
| Hum | knob | 0.275 |
| Noise Type | switch | 3 |
| Hum Type | switch | 4 |
| Noise Active | switch | 1 |
| Hum Active | switch | 1 |
| Noise Width | knob | 0.760 |
| Tilt EQ | knob | 0.515 |
| Dynamics | knob | 0.395 |
| Trigger | switch | 1 |
| Release | knob | 0.210 |
| Threshold | knob | 0.000 |

## Noise Reduction

*Dynamics*: Reduces hiss and noise, filtering more when the instrument is quiet.

| Parameter | Kind | Baseline |
|---|---|---|
| Threshold | knob | 0.421 |
| De-Hiss | knob | 0.500 |
| Release | knob | 0.607 |

## Octaverb

*Reverb*: Reverb built from the early reflections of eight room shapes.

| Parameter | Kind | Baseline |
|---|---|---|
| EQ | knob | 0.500 |
| Bass Trap | knob | 0.465 |
| Damp | knob | 0.230 |
| Size | knob | 0.875 |
| Wet | knob | 0.500 |
| Freeze | switch | 0 |
| Mix | knob | 0.330 |
| Source | knob | 0.500 |
| Mute | switch | 0 |
| Width | knob | 0.500 |
| Mode | switch | 4 |

## Oktaver

*Pitch*: Adds one and two octaves below what you play.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 1 |
| Dry | knob | 0.340 |
| Octave 1 | knob | 0.545 |
| Octave 2 | knob | 0.185 |
| Freq 1 | knob | 0.500 |
| Res 1 | knob | 0.500 |
| Freq 2 | knob | 0.500 |
| Res 2 | knob | 0.500 |

## Peak Filter (shown in Guitar Rig as "Traktor's Peak Filter")

*Filters*: Boosts or notches a frequency band with resonance and limiting.

| Parameter | Kind | Baseline |
|---|---|---|
| Freq | knob | 0.275 |
| Edge | knob | 0.000 |
| Pump | knob | 0.125 |
| Mix | knob | 1.000 |
| Kill | switch | 0 |

## Phaser Nine (shown in Guitar Rig as "Phaser 9")

*Modulation*: Classic phaser. In the style of an MXR Phase 90.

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

## Phasis

*Modulation*: Phaser with scalable all-pass filters for dramatic peaks and notches.

| Parameter | Kind | Baseline |
|---|---|---|
| Notches | switch | 2 |
| Rate | knob | 0.236 |
| Numerator | switch | 1 |
| Denominator | switch | 0 |
| Sync Mode | switch | 0 |
| Mode | switch | 0 |
| Invert | switch | 0 |
| LFO Sync | switch | 0 |
| Spread Mod Polarity | switch | 0 |
| Mix | knob | 0.230 |
| Amount | knob | 0.385 |
| Mod Mix | knob | 0.000 |
| Stereo | knob | 0.505 |
| Center | knob | 0.345 |
| Spread | knob | 0.335 |
| Feedback | knob | 0.211 |

## Pitch Pedal

*Pitch*: Pitch shifting for transposing, harmonies and manual pitch bends (whammy-style).

| Parameter | Kind | Baseline |
|---|---|---|
| Mix | knob | 0.645 |
| Pitch | knob | 1.000 |
| Delay | knob | 0.496 |
| Min Shift | knob | 0.500 |
| Max Shift | knob | 0.250 |
| Min Detune | knob | 0.500 |
| Max Detune | knob | 0.500 |
| Feedback | knob | 0.000 |

## Plex

*Amplifiers*: Vintage British amp with two blendable channels; classic rock crunch when pushed. In the style of a Marshall Plexi.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Volume I | knob | 0.302 |
| Volume II | knob | 0.000 |
| Bass | knob | 0.280 |
| Mid | knob | 0.636 |
| Treble | knob | 0.835 |
| Presence | knob | 1.000 |
| Power | switch | 0 |
| VAC | knob | 0.500 |
| Sag | knob | 0.500 |
| Response | knob | 0.000 |
| Bias | knob | 1.000 |
| GR4 Mode | switch | 0 |

## Pro-Filter

*Filters*: Rich synth-style filter, after the filter of NI's Pro-53.

| Parameter | Kind | Baseline |
|---|---|---|
| Freq | knob | 0.100 |
| Res | knob | 0.315 |
| Slope | knob | 0.745 |
| Mode | knob | 1.000 |

## PsycheDelay (shown in Guitar Rig as "Psyche Delay")

*Delay / Echo*: Stereo delay for ambient echoes and 1960s-style reverse (backwards tape) effects.

| Parameter | Kind | Baseline |
|---|---|---|
| Sync | switch | 1 |
| Mix | knob | 0.265 |
| Time | knob | 0.328 |
| Reverse | switch | 0 |
| Detune | knob | 0.735 |
| Feedback | knob | 0.146 |
| Stereo Time | knob | 0.610 |
| Stereo Reverse | switch | 0 |
| Stereo Detune | switch | 0 |
| X-FB | knob | 1.000 |
| Pitch | knob | 0.510 |
| Mute | switch | 0 |

## Quad Delay

*Delay / Echo*: Four stereo delay stages with modulation for lively, complex echoes.

| Parameter | Kind | Baseline |
|---|---|---|
| Sync | switch | 0 |
| Sync Delays | switch | 0 |
| Time | knob | 0.455 |
| Mix | knob | 0.320 |
| Feedback | knob | 0.805 |
| Diffusion | knob | 0.000 |
| Invert | switch | 0 |
| Treble | knob | 0.590 |
| Bass | knob | 0.500 |
| Rate | knob | 0.000 |
| Depth | knob | 0.530 |
| Mute | switch | 0 |

## Rammfire

*Amplifiers*: Four-channel high-gain head with a tube power amp, from Richard Z. Kruspe's (Rammstein) rig.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Master | knob | 0.306 |
| Gain | knob | 0.760 |
| Bass | knob | 0.265 |
| Mid | knob | 0.390 |
| Treble | knob | 1.000 |
| Presence | knob | 1.000 |
| VAC | knob | 0.500 |
| Sag | knob | 0.500 |
| Response | knob | 0.500 |
| Mode | switch | 3 |
| Bias | knob | 0.500 |
| Power | switch | 1 |

## Raum

*Reverb*: Modern reverb with three algorithms, predelay feedback, freeze and modulation.

| Parameter | Kind | Baseline |
|---|---|---|
| Mode | switch | 1 |
| Density | switch | 0 |
| Freeze | switch | 0 |
| Sync | switch | 0 |
| Numerator | switch | 0 |
| Denom. | switch | 2 |
| Sync Mode | switch | 0 |
| Predelay | knob | 0.000 |
| Feedback | knob | 0.000 |
| High Cut | knob | 0.440 |
| Low Cut | knob | 0.000 |
| Size | knob | 0.500 |
| Diffusion | knob | 0.250 |
| Decay | knob | 0.420 |
| Damp | knob | 0.250 |
| Modulation | knob | 0.250 |
| Mix | knob | 0.235 |
| Rate | knob | 0.250 |
| Reverb | knob | 1.000 |

## RC 24

*Reverb*: Warm vintage digital reverb with modulation. In the style of a Lexicon 224.

| Parameter | Kind | Baseline |
|---|---|---|
| Predelay | knob | 0.270 |
| Depth | knob | 0.324 |
| Intensity | knob | 0.000 |
| Modulation | switch | 2 |
| Bass | knob | 0.500 |
| Mid | knob | 0.420 |
| X-Over | knob | 0.690 |
| Hi Cut | knob | 0.660 |
| Algorithm | switch | 1 |
| Bright | knob | 0.000 |
| Mix | knob | 0.000 |
| Input | knob | 0.500 |
| Output | knob | 0.500 |
| Quantization Noise | switch | 0 |

## RC 48

*Reverb*: Vintage digital hall and room reverb with echo shaping. In the style of a Lexicon 480L.

| Parameter | Kind | Baseline |
|---|---|---|
| Predelay | knob | 0.046 |
| Shape | knob | 0.376 |
| Spread | knob | 0.310 |
| Size | knob | 0.468 |
| Bass | knob | 0.499 |
| Mid | knob | 0.573 |
| X-Over | knob | 0.717 |
| Hi Cut | knob | 0.479 |
| Algorithm | switch | 0 |
| Size Mode | switch | 0 |
| Mix | knob | 0.285 |
| Diffusion | knob | 0.995 |
| Rev Damp | knob | 0.450 |
| Spin | knob | 0.896 |
| Wander | knob | 0.427 |
| Echo L1 | knob | 0.000 |
| Echo D1 | knob | 0.023 |
| Echo L2 | knob | 0.000 |
| Echo D2 | knob | 0.035 |
| Echo L3 | knob | 0.000 |
| Echo D3 | knob | 0.086 |
| Echo L4 | knob | 0.000 |
| Echo D4 | knob | 0.071 |
| Echo L5 | knob | 0.000 |
| Echo D5 | knob | 0.141 |
| Echo L6 | knob | 0.000 |
| Echo D6 | knob | 0.102 |
| Input | knob | 0.500 |
| Output | knob | 0.500 |
| Shelf | knob | 0.000 |

## Real Wah

*Filters*: Wah pedal after a custom late-1990s design.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 1 |
| Wah | knob | 0.503 |

## Red Fuzz

*Distortion*: Classic fuzz with three flavors, from broken-circuit sputter to modern fuzz.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Volume | knob | 0.825 |
| Fuzz | knob | 0.000 |
| Mode | switch | 0 |

## Reflektor

*Reverb*: Convolution reverb with hundreds of real spaces and reverse options.

| Parameter | Kind | Baseline |
|---|---|---|
| Wet | knob | 0.545 |
| Size | knob | 0.203 |
| Start | knob | 0.000 |
| High Gain | knob | 0.980 |
| Depth | knob | 0.500 |
| Reverse | switch | 0 |
| Sync | switch | 0 |
| Dry | knob | 1.000 |
| Decay | knob | 0.359 |
| Predelay | knob | 0.000 |
| Low Gain | knob | 0.195 |
| Pan | knob | 0.500 |
| Mute | switch | 0 |
| R Pos | knob | 0.000 |
| Low Freq | knob | 0.769 |
| High Freq | knob | 0.637 |
| Width | knob | 0.985 |
| Peak Freq | knob | 0.645 |
| Peak Gain | knob | 0.680 |
| Peak Q | knob | 0.500 |

## Replika GR

*Delay / Echo*: Versatile delay with five styles: Modern, Analog (bucket brigade), Vintage Digital, Tape and Diffusion.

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

## Replika Shimmer

*Reverb*: Delay with pitch shifting and diffusion for shimmer reverb sounds.

| Parameter | Kind | Baseline |
|---|---|---|
| Input | knob | 0.762 |
| Output | knob | 0.762 |
| Mix | knob | 0.095 |
| Time | knob | 0.365 |
| Feedback | knob | 0.120 |
| Shimmer | knob | 0.650 |
| Shimmer FB | switch | 1 |
| Interval | knob | 1.000 |
| Diffusion | knob | 0.630 |
| Size | knob | 0.500 |
| Movement | knob | 0.000 |
| Hi Cut | knob | 1.000 |
| Lo Cut | knob | 0.000 |
| Amount | knob | 0.000 |
| Sensitivity | knob | 0.500 |
| Release | knob | 0.500 |
| Meter | knob | 0.000 |

## Resochord

*Pitch*: Six tuned comb filters for resonances, chords and chorusing.

| Parameter | Kind | Baseline |
|---|---|---|
| Mode | switch | 0 |
| Style | knob | 0.225 |
| Chord | knob | 0.255 |
| Spread | knob | 0.440 |
| Key | knob | 0.500 |
| Bright | knob | 0.750 |
| Feedback | knob | 0.565 |
| Decay | knob | 0.200 |
| Mix | knob | 0.420 |
| Input | knob | 0.695 |
| Mute | switch | 0 |

## Reverb Delight

*Amplifiers*: Hand-wired Californian amp with spring reverb and tremolo; clear and versatile.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Volume | knob | 0.250 |
| Bright | switch | 0 |
| Treble | knob | 0.000 |
| Bass | knob | 0.500 |
| Reverb Intensity | knob | 0.385 |
| Reverb On | switch | 1 |
| Reverb Mode | switch | 1 |
| Speed | knob | 0.055 |
| Intensity | knob | 0.555 |
| Tremolo On | switch | 1 |
| Tremolo Sag | knob | 0.675 |
| Tempo Sync | switch | 0 |

## Reverse Grain (shown in Guitar Rig as "Traktor's Reverse Grain")

*Special FX*: Captures a loop and plays it back granularly: reverse, pitch, grain size, speed.

| Parameter | Kind | Baseline |
|---|---|---|
| Speed | knob | 0.024 |
| Grain | knob | 1.000 |
| Pitch | knob | 0.303 |
| Mix | knob | 0.088 |
| Fwd | switch | 1 |
| Inv | switch | 0 |

## Ring Modulator

*Special FX*: Ring and phase modulation for metallic sidebands or tremolo.

| Parameter | Kind | Baseline |
|---|---|---|
| Sync | switch | 0 |
| Ring | knob | 0.140 |
| FM | knob | 0.100 |
| Mode | switch | 0 |
| Freq | knob | 0.000 |
| Amount | knob | 0.000 |
| Waveform | switch | 0 |
| Rate | knob | 0.371 |
| Edge | knob | 0.500 |

## Ringmod (shown in Guitar Rig as "Traktor's Ringmod")

*Special FX*: Modulates the sound with an oscillator, from soft AM to harsh, metallic ring modulation.

| Parameter | Kind | Baseline |
|---|---|---|
| Pitch | knob | 0.452 |
| Raw | knob | 0.271 |
| AMRM | knob | 0.000 |
| DW | knob | 0.000 |

## Rotator

*Modulation*: Rotating speaker (Leslie) for organ-style tremolo and Doppler swirl. Speed switch: slow/fast.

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

## Seattle Fuzz

*Distortion*: Intense fuzz with an optional diode clipping stage.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 1 |
| Harmonics | knob | 0.095 |
| Volume | knob | 0.500 |
| Diodes | switch | 1 |

## Skreamer

*Distortion*: Mid-focused overdrive for rhythm and smooth leads, often used as a boost in front of an amp. In the style of an Ibanez Tube Screamer.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Volume | knob | 0.257 |
| Tone | knob | 0.718 |
| Drive | knob | 0.775 |
| Bass | knob | 0.500 |
| Clean | knob | 0.500 |
| Bright | knob | 0.500 |

## Skreamer Deluxe

*Distortion*: Mid-boosted overdrive with Classic, LED and EQ modes, the kind popularized by Stevie Ray Vaughan.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 1 |
| Overdrive | knob | 0.500 |
| Bass | knob | 0.820 |
| Mid | knob | 0.500 |
| Treble | knob | 0.635 |
| Tone | knob | 0.500 |
| Volume | knob | 0.500 |
| Mode | switch | 2 |

## Sledgehammer

*Distortion*: Intense overdrive or distortion that cuts through a mix.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 1 |
| Gain | knob | 0.781 |
| Volume | knob | 0.331 |
| Bass | knob | 0.120 |
| Treble | knob | 0.741 |
| Contour | knob | 0.556 |
| Freq | knob | 0.323 |
| Mode | switch | 0 |

## Solid Buscomp (shown in Guitar Rig as "Solid Bus Comp")

*Dynamics*: Stereo bus compressor with parallel mix. In the style of an SSL bus compressor.

| Parameter | Kind | Baseline |
|---|---|---|
| Threshold | knob | 0.675 |
| Makeup | knob | 0.289 |
| Attack | switch | 5 |
| Release | switch | 0 |
| Ratio | switch | 2 |
| Link | knob | 1.000 |
| Sidechain | knob | 0.000 |
| Dry | knob | 0.000 |
| Output | knob | 1.000 |

## Solid Dynamics

*Dynamics*: Channel compressor plus gate/expander with parallel mix. In the style of an SSL channel strip.

| Parameter | Kind | Baseline |
|---|---|---|
| Ratio | knob | 0.624 |
| Knee | knob | 0.500 |
| Thresh Cmp | knob | 0.920 |
| Rel Type Cmp | knob | 0.400 |
| Fast Atk Cmp | knob | 0.500 |
| Rel Cmp | knob | 0.295 |
| Range | knob | 0.000 |
| Thresh Gate | knob | 0.750 |
| Mode | knob | 0.500 |
| Fast Atk Gate | knob | 0.500 |
| Rel Gate | knob | 0.500 |
| Link | knob | 1.000 |
| Sidechain | knob | 0.500 |
| Wet | knob | 0.888 |
| Output | knob | 0.000 |
| Boost | knob | 0.500 |

## Solid EQ

*EQ*: Console channel EQ with four bands and high/low-pass filters. In the style of an SSL channel EQ.

| Parameter | Kind | Baseline |
|---|---|---|
| HF Gain | knob | 0.325 |
| HF Freq | knob | 0.705 |
| HF Bell | knob | 0.500 |
| HMF Gain | knob | 0.500 |
| HMF Freq | knob | 0.500 |
| HMF Q | knob | 0.500 |
| LMF Gain | knob | 0.500 |
| LMF Freq | knob | 0.500 |
| LMF Q | knob | 0.500 |
| LF Gain | knob | 0.385 |
| LF Freq | knob | 0.790 |
| LF Bell | knob | 0.500 |
| HP Freq | knob | 0.485 |
| LP Freq | knob | 0.005 |
| Mode | knob | 1.000 |
| Output | knob | 0.500 |

## Split

*Routing*: Part of a split rack or container. Recorded for completeness; can't be built from a sheet yet.

| Parameter | Kind | Baseline |
|---|---|---|

## Split B

*Routing*: Part of a split rack or container. Recorded for completeness; can't be built from a sheet yet.

| Parameter | Kind | Baseline |
|---|---|---|

## Split Mix

*Routing*: Part of a split rack or container. Recorded for completeness; can't be built from a sheet yet.

| Parameter | Kind | Baseline |
|---|---|---|
| Pan A | knob | 0.500 |
| Pan B | knob | 0.500 |
| X-Fade | knob | 0.695 |
| Dual Mono | switch | 0 |
| Invert | switch | 0 |

## SplitMS

*Routing*: Part of a split rack or container. Recorded for completeness; can't be built from a sheet yet.

| Parameter | Kind | Baseline |
|---|---|---|

## SplitMS B

*Routing*: Part of a split rack or container. Recorded for completeness; can't be built from a sheet yet.

| Parameter | Kind | Baseline |
|---|---|---|

## SplitMS Mix

*Routing*: Part of a split rack or container. Recorded for completeness; can't be built from a sheet yet.

| Parameter | Kind | Baseline |
|---|---|---|
| Mid Solo | switch | 0 |
| Side Solo | switch | 0 |
| X-Fade | knob | 0.500 |
| Range | knob | 1.000 |

## Spring Reverb

*Reverb*: Spring reverb with the sound of a vintage guitar amp's springs.

| Parameter | Kind | Baseline |
|---|---|---|
| Size | knob | 0.360 |
| Mix | knob | 0.347 |
| Spring Length | knob | 0.500 |
| Bass | knob | 0.500 |
| Low Damp | knob | 0.500 |
| High Damp | knob | 0.500 |
| Mute | switch | 0 |

## Step Sequencer

*Modifiers*: Modifier: moves parameters of other components over time. Its links to other components can't be set from a sheet yet, so on its own it does nothing.

| Parameter | Kind | Baseline |
|---|---|---|
| Step 1 | switch | 1 |
| Step 2 | switch | 0 |
| Step 3 | switch | 0 |
| Step 4 | switch | 1 |
| Step 5 | switch | 1 |
| Step 6 | switch | 0 |
| Step 7 | switch | 0 |
| Step 8 | switch | 1 |
| Step 9 | switch | 1 |
| Step 10 | switch | 0 |
| Step 11 | switch | 0 |
| Step 12 | switch | 1 |
| Step 13 | switch | 1 |
| Step 14 | switch | 0 |
| Step 15 | switch | 0 |
| Step 16 | switch | 1 |
| Width | knob | 0.500 |
| Attack | knob | 0.000 |
| Decay | knob | 0.130 |
| Offset | knob | 0.500 |
| Legato | switch | 0 |
| Tempo | knob | 0.250 |
| Steps | switch | 16 |
| Inc Steps | switch | 0 |
| Dec Steps | switch | 0 |
| Mod Depth 1 | knob | 1.000 |
| Mod Depth 2 | knob | 0.500 |
| Mod Depth 3 | knob | 0.500 |
| Mod Depth 4 | knob | 0.500 |

## Stereo Tune

*Modulation*: Stereo widener that slightly detunes left and right for a broad image.

| Parameter | Kind | Baseline |
|---|---|---|
| Mix | knob | 0.235 |
| Drift | knob | 0.500 |
| Split | knob | 0.000 |
| Spread | knob | 1.000 |

## Stomp Compressor

*Dynamics*: Clean compressor pedal that evens out dynamics without changing the tone.

| Parameter | Kind | Baseline |
|---|---|---|
| Output | knob | 0.265 |
| Sustain | knob | 0.447 |
| Attack | knob | 0.730 |
| Release | knob | 0.795 |
| Threshold | knob | 0.885 |
| Sidechain | switch | 0 |

## Stoned Phaser

*Modulation*: Swirling, psychedelic 1970s phaser. In the style of an Electro-Harmonix Small Stone.

| Parameter | Kind | Baseline |
|---|---|---|
| Sync | switch | 0 |
| Notches | switch | 2 |
| Rate | knob | 0.481 |
| Color | switch | 0 |
| Mode | knob | 0.400 |
| Mix | knob | 0.500 |
| Sweep Min | knob | 0.500 |
| Sweep Max | knob | 0.500 |
| Rotate | knob | 0.000 |
| Invert | switch | 0 |

## Studio Reverb

*Reverb*: Straightforward studio reverb for natural rooms, halls and plates.

| Parameter | Kind | Baseline |
|---|---|---|
| Mix | knob | 0.297 |
| Predelay | knob | 0.544 |
| Size | knob | 0.781 |
| Bright | knob | 0.500 |
| Treble | knob | 0.380 |
| Stereo | knob | 0.810 |
| Mute | switch | 0 |

## Super Fast 100

*Amplifiers*: Hand-built American tube amp with high-gain and clean channels for rock and metal.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Channel | switch | 1 |
| Normal Mode | switch | 1 |
| Bright | switch | 0 |
| Normal | knob | 0.300 |
| Overdrive | knob | 0.675 |
| Bass | knob | 0.500 |
| Middle | knob | 0.580 |
| Treble | knob | 0.500 |
| Master | knob | 0.500 |
| Presence | knob | 0.500 |
| Depth | knob | 0.500 |

## Supercharger

*Dynamics*: Strong, easy compressor with saturation and punch.

| Parameter | Kind | Baseline |
|---|---|---|
| Input Trim | knob | 0.433 |
| Sidechain | knob | 0.000 |
| Compress | knob | 0.444 |
| Punch | knob | 0.000 |
| Dirt | knob | 0.000 |
| Mix | knob | 0.000 |
| Output | knob | 0.500 |

## Supercharger GT

*Dynamics*: Advanced tube-style compressor with saturation and character modes.

| Parameter | Kind | Baseline |
|---|---|---|
| Input Trim | knob | 0.433 |
| Detector HP | switch | 2 |
| Sidechain | knob | 0.000 |
| Saturation | knob | 0.000 |
| Saturation Mode | switch | 2 |
| Compress | knob | 0.267 |
| Attack | knob | 0.367 |
| Release | knob | 0.444 |
| Character | knob | 0.000 |
| Character Mode | switch | 2 |
| Mix | knob | 0.000 |
| Stereo Mode | switch | 2 |
| Output | knob | 0.500 |

## Talk Wah

*Filters*: Vowel-like wah that imitates a talk box.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Wah | knob | 0.455 |
| Size | knob | 0.490 |
| Output | knob | 0.500 |
| Bright | switch | 0 |

## Tape Echo

*Delay / Echo*: Tape delay with two playback heads, wow and flutter, and a built-in spring reverb.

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

## Tape Wobble

*Modulation*: Lo-fi tape emulation: wow, flutter, saturation and hiss.

| Parameter | Kind | Baseline |
|---|---|---|
| Flutter | knob | 0.195 |
| Wow | knob | 0.415 |
| Scrape | knob | 0.085 |
| Tape Speed | knob | 0.215 |
| Stereo | knob | 0.105 |
| Tape Age | knob | 0.680 |
| Saturation | knob | 0.150 |
| Mix | knob | 1.000 |

## Traktor Delay (shown in Guitar Rig as "Traktor's Delay")

*Delay / Echo*: Simple delay with freeze, tempo sync and stereo spread.

| Parameter | Kind | Baseline |
|---|---|---|
| Time | knob | 0.635 |
| Feedback | knob | 0.690 |
| Filter | knob | 0.500 |
| Mix | knob | 0.295 |
| Free | switch | 0 |
| Freeze | switch | 0 |
| Mute | switch | 0 |
| Spread | switch | 1 |

## Traktor Reverb (shown in Guitar Rig as "Traktor's Reverb")

*Reverb*: Reverb with freeze, extra-large sizes and low/high-pass filters.

| Parameter | Kind | Baseline |
|---|---|---|
| Size | knob | 0.490 |
| LP | knob | 0.465 |
| HP | knob | 0.395 |
| Mix | knob | 0.500 |
| Freeze | switch | 0 |
| Mute | switch | 0 |

## TransAmp

*Distortion*: Overdrive with selectable amp voicings and optional cabinet/mic emulation. In the style of a Tech 21 SansAmp.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Volume | knob | 0.180 |
| Treble | knob | 0.673 |
| Bass | knob | 0.985 |
| Drive | knob | 0.271 |
| Amp | knob | 1.000 |
| Clean | switch | 0 |
| Cab &amp; Mic | switch | 1 |
| Mic Pos | knob | 0.500 |
| Hot | knob | 0.139 |

## Transient Master

*Dynamics*: Shapes attack and sustain independently of level.

| Parameter | Kind | Baseline |
|---|---|---|
| Attack | knob | 0.725 |
| Sustain | knob | 0.695 |
| Gain | knob | 0.555 |
| Clip | knob | 1.000 |
| Smooth | knob | 0.500 |

## Transpose Stretch (shown in Guitar Rig as "Traktor's Transpose Stretch")

*Pitch*: Granular effect that pitch-shifts and time-stretches a captured loop.

| Parameter | Kind | Baseline |
|---|---|---|
| Key | knob | 0.400 |
| Size | knob | 0.505 |
| Amount | knob | 0.605 |
| Mix | knob | 0.000 |
| Bar | switch | 1 |
| Grain | switch | 1 |

## Treble Booster

*Distortion*: Treble booster that tightens the low end and pushes the amp (Brian May, Eric Clapton). In the style of a Dallas Rangemaster.

| Parameter | Kind | Baseline |
|---|---|---|
| Boost | knob | 0.140 |
| Bright | knob | 0.823 |

## Tremolo

*Modulation*: Tremolo: pulsing volume or stereo panning.

| Parameter | Kind | Baseline |
|---|---|---|
| Sync | switch | 0 |
| Width | knob | 0.500 |
| Rate | knob | 0.845 |
| Stereo | switch | 0 |
| Intensity | knob | 0.840 |
| Down | knob | 0.500 |
| Up | knob | 0.500 |

## Tube Compressor

*Dynamics*: Warm compressor with tube saturation, for sustain and smoother dynamics.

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

## Twang Reverb

*Amplifiers*: 1960s American tube amp with reverb and vibrato: sparkling cleans and crunchy rhythm. In the style of a Fender Twin Reverb.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Volume | knob | 0.658 |
| Bright | switch | 1 |
| Bass | knob | 0.316 |
| Mid | knob | 0.668 |
| Treble | knob | 0.500 |
| Variac | knob | 0.500 |
| Sag | knob | 0.500 |
| Response | knob | 0.000 |
| Bias | knob | 1.000 |
| Power | switch | 0 |
| Reverb Volume | knob | 0.048 |
| Reverb On | switch | 0 |
| Reverb Time | knob | 0.467 |
| Reverb Size | knob | 0.352 |
| Vibrato Intensity | knob | 0.589 |
| Vibrato Speed | knob | 0.437 |
| Vibrato | switch | 0 |

## Tweed Delight

*Amplifiers*: Simple three-knob American amp, thick cleans to blues overdrive. In the style of a Fender Tweed Deluxe.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 1 |
| Bright | knob | 0.251 |
| Normal | knob | 0.400 |
| Tone | knob | 0.775 |
| Power | switch | 1 |
| VAC | knob | 0.746 |
| Sag | knob | 0.516 |
| Response | knob | 0.164 |
| Bias | knob | 0.787 |

## Tweedman

*Amplifiers*: Two-channel 1950s American amp originally meant for bass, raw vintage sound. In the style of a Fender Bassman.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Bright | knob | 0.612 |
| Normal | knob | 0.575 |
| Bass | knob | 0.329 |
| Mid | knob | 0.430 |
| Treble | knob | 0.610 |
| Presence | knob | 0.823 |
| Power | switch | 0 |
| VAC | knob | 1.000 |
| Sag | knob | 0.623 |
| Response | knob | 0.000 |
| Bias | knob | 1.000 |
| GR4 Mode | switch | 0 |

## Twin Delay

*Delay / Echo*: Two parallel delays, one per stereo side, for ping-pong style echoes.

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

## Ultrasonic

*Amplifiers*: Modern boutique high-gain amp covering a wide range of contemporary tones.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 1 |
| Channel | switch | 0 |
| Gain | knob | 0.465 |
| Bass | knob | 0.250 |
| Mid | knob | 0.165 |
| Treble | knob | 0.623 |
| Presence | knob | 0.355 |
| Volume | knob | 0.570 |
| Master | knob | 0.660 |
| Power | switch | 0 |
| VAC | knob | 0.828 |
| Sag | knob | 0.320 |
| Response | knob | 0.000 |
| Bias | knob | 1.000 |

## Van 51

*Amplifiers*: High-gain amp with raw, edgy tones for heavy music. In the style of a Peavey 5150.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Rhythm | knob | 0.324 |
| Lead | knob | 0.385 |
| Bass | knob | 0.779 |
| Mid | knob | 0.500 |
| Treble | knob | 0.954 |
| Post Gain | knob | 0.325 |
| Resonance | knob | 0.620 |
| Presence | knob | 0.582 |
| Power | switch | 0 |
| VAC | knob | 0.500 |
| Sag | knob | 0.500 |
| Response | knob | 0.500 |
| Bias | knob | 0.500 |
| Channel | switch | 1 |
| Hi Gain | switch | 0 |
| Bright | switch | 1 |
| Crunch | switch | 1 |

## VC 160

*Dynamics*: Simple three-knob 1970s compressor with parallel mix. In the style of a dbx 160.

| Parameter | Kind | Baseline |
|---|---|---|
| Threshold | knob | 0.315 |
| Compression | knob | 0.490 |
| Output | knob | 0.665 |
| Dry | knob | 0.000 |
| Detector HP | knob | 0.000 |
| Sidechain | knob | 0.000 |
| VUMode | switch | 1 |

## VC 2A

*Dynamics*: Smooth two-knob 1960s optical compressor with Comp and Limit modes. In the style of a Teletronix LA-2A.

| Parameter | Kind | Baseline |
|---|---|---|
| Gain | knob | 0.604 |
| Peak Red | knob | 0.762 |
| Mode | knob | 0.500 |
| Dry | knob | 0.000 |
| Detector HP | knob | 0.000 |
| Sidechain | knob | 0.000 |
| VUMode | switch | 1 |

## VC 76

*Dynamics*: Fast 1960s FET compressor with ratio buttons, including 'all buttons in'. In the style of a UREI 1176.

| Parameter | Kind | Baseline |
|---|---|---|
| Input | knob | 0.995 |
| Ratio | switch | 1 |
| Attack | knob | 0.500 |
| Release | knob | 0.896 |
| Output | knob | 0.282 |
| Dry | knob | 0.180 |
| Sidechain | knob | 0.000 |
| VUMode | switch | 1 |

## Vintage Verb

*Reverb*: Eight classic plate and spring reverb presets.

| Parameter | Kind | Baseline |
|---|---|---|
| Mode | switch | 6 |
| Mix | knob | 0.515 |
| Mute | switch | 0 |

## Vintage Vibrato

*Modulation*: Organ-style vibrato and chorus (scanner vibrato).

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Blend | knob | 1.000 |
| Mode | switch | 0 |
| Rate | knob | 0.600 |
| Spread | switch | 0 |
| Color | switch | 0 |
| Width | knob | 0.250 |
| Mix | knob | 1.000 |

## Volume Pedal (shown in Guitar Rig as "Volume")

*Dynamics*: Volume control for boosting or cutting level anywhere in the rack, or for swells.

| Parameter | Kind | Baseline |
|---|---|---|
| Gain | knob | 1.000 |
| Volume | knob | 0.625 |
| Min | knob | 0.500 |
| Half | knob | 0.500 |

## Wahwah (shown in Guitar Rig as "Wah Wah")

*Filters*: Wah pedal with detailed tuning of its sweep and resonance.

| Parameter | Kind | Baseline |
|---|---|---|
| Stereo | switch | 0 |
| Wah | knob | 0.020 |
| Mode | knob | 0.555 |
| Dry | knob | 0.910 |
| Freq Min | knob | 0.150 |
| Freq Mid | knob | 0.570 |
| Freq Max | knob | 0.603 |
| Res Min | knob | 0.780 |
| Res Mid | knob | 0.500 |
| Res Max | knob | 0.810 |
| Level Min | knob | 0.651 |
| Level Mid | knob | 0.494 |
| Level Max | knob | 0.850 |


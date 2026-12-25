# audacity-delta-eq
A python script for calculating the spectral difference between 2 audio tracks to generate an EQ curve that matches the base audio to the target.

Intended to use with Audacity's Frequency Analysis tool, but accepts any frequency-level points, and generates an Audacity EQ Filter Curve.

To see script help and all arguments:
```
python3 delta-eq.py -h
```

## Usage
### 1. Get track spectra

Get spectrum plots from Frequency Analysis: click `Analyze > Plot Spectrum... > Export`. Do this for the base track you want to EQ, and (optionally) a target track to match to. If no target spectrum is provided, a default target level will be used (`--target 0`)

Larger size will make a more detailed plot.

#### Manual Input
The spectrum plot needs to be of the following format:
```txt
Frequency (Hz)	Level (dB)
1.345825	-50.247345
2.691650	-48.946930
4.037476	-46.724041
```

One frequency-level pair per line, separated by `\t`

### 2. Generate EQ curve

```bash
python3 delta-eq.py base_spectrum.txt <target_spectrum.txt>
```

you can specify output filename with `--output new_curve.txt`

### 3. Import Filter Curve into Audacity
In Audacity, select the track you want to apply EQ to, then go `Effect > EQ and Filters > Filter Curve EQ > Presets & settings > Import...`

You can preview the changed track with `Preview` button, and `Apply` changes.

If you want to modify the target track instead of the base, you can click `Invert` to flip the curve. 

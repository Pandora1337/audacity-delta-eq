import argparse
import numpy

#region Args
parser = argparse.ArgumentParser(
    description="Calculate the spectral difference between 2 audio tracks to generate an EQ curve that matches the base audio to the target."
)

parser.add_argument(
    "base_spectrum",
    help="Path to the base spectrum file (.txt)"
)

parser.add_argument(
    "target_spectrum",
    nargs="?",
    default=None,
    help="Path to the target spectrum file (.txt). If not specified, will use --target value instead"
)

parser.add_argument(
    "--target",
    "-t",
    default=0,
    help="Target value to diff base to, if target-spectrum is missing (default: %(default)s)",
)

parser.add_argument(
    "--output",
    "-o",
    default="delta_eq.txt",
    help="Output filename (default: %(default)s)",
)

# EQ Curve settings
parser.add_argument(
    "--filter-length",
    "-f",
    default=8191,
    help="FilterLength (default: %(default)s)",
)

parser.add_argument(
    "--interpolate-lin",
    "-l",
    default=0,
    help="InterpolateLin (default: %(default)s)",
)

parser.add_argument(
    "--interpolation-method",
    "-m",
    default="B-spline",
    choices=["B-spline", "Cosine", "Cubic"],
    help="InterpolationMethod (default: %(default)s)",
)

# Curve points settings
parser.add_argument(
    "--points",
    "-p",
    default=200,
    help="Number of points in the eq curve (default: %(default)s)",
)

parser.add_argument(
    "--min",
    default=20,
    help="Lowest frequency of the eq curve, in Hz (default: %(default)s)",
)

parser.add_argument(
    "--max",
    default=20000,
    help="Largest frequency of the eq curve, in Hz (default: %(default)s)",
)

args = parser.parse_args()
#endregion

def read_spectrum_plot(path):
    # if not provided, None is checked later for target value diff instead
    if path is None:
        return None

    dict = {}
    try:
        with open(path, "r", encoding="utf-8") as file:
            for line in file:
                kvp = line.strip().split("\t")
                dict[kvp[0]] = kvp[1]
    except FileNotFoundError:
        print(f"Error: The file '{path}' was not found.")
        exit(2)
    except Exception as e:
        print(f"An error occurred: {e}")
        exit(1)
    return dict

def downsample_frequency_data(freq_vol_dict, num_points, f_min, f_max):
    # Extract and sort the original frequencies and their corresponding volumes
    orig_freqs = numpy.array(sorted(freq_vol_dict.keys()))
    orig_vols = numpy.array([freq_vol_dict[f] for f in orig_freqs])
    
    # Generate target logarithmically spaced frequencies from f_min to f_max
    target_freqs = numpy.logspace(numpy.log10(f_min), numpy.log10(f_max), num_points)
    
    # Interpolate the volumes at the new logarithmic frequencies.
    # This provides a smoother response for eq data.
    target_vols = numpy.interp(numpy.log10(target_freqs), numpy.log10(orig_freqs), orig_vols)
    
    downsampled_dict = {}
    for f, v in zip(target_freqs, target_vols):
        downsampled_dict[float(f)] = float(v)

    return downsampled_dict

# Load spectrum data into dictionaries
base_dict = read_spectrum_plot(args.base_spectrum)
target_dict = read_spectrum_plot(args.target_spectrum)

if target_dict is None:
    print(f"Target spectrum not specified, using '{args.target}' as target value...")

# Calculate db delta for all matching frequencies:
out_dict = {}
for freq, db in list(base_dict.items()):
    # exclude any non-numbers
    try:
        value = float(db)
        target_value = args.target if target_dict is None else float(target_dict[freq])
        diff = target_value - value
        out_dict[float(freq)] = diff
    except:
        continue

del target_dict, base_dict
out_dict = downsample_frequency_data(out_dict, args.points, args.min, args.max)

# Create curve preset with formating:
# FilterCurve:f0="20.0" f1="1000.0" ... v0="-12.0" v1="0.0" ... FilterLength="8191" InterpolateLin="0" InterpolationMethod="B-spline"
data = "FilterCurve:"

# Add curve points on x-axis (freq)
for index, (key, value) in enumerate(out_dict.items()):
    data += f"f{index}=\"{key}\" "

# Add curve options
data += f"FilterLength=\"{args.filter_length}\" InterpolateLin=\"{args.interpolate_lin}\" InterpolationMethod=\"{args.interpolation_method}\" "

# Add curve points on y-axis (db)
for index, (key, value) in enumerate(out_dict.items()):
    data += f"v{index}=\"{value}\" "

# Write output data
output = open(args.output, "w")
output.write(data)
output.close()

print(f"New EQ Filter Curve generated as '{args.output}'!")
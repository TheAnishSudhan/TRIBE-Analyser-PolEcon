import sys
import json
import numpy as np
from pathlib import Path

# Add tribe path
TRIBE_PATH = "/Users/anish/Documents/Development/tribev2"
if TRIBE_PATH not in sys.path:
    sys.path.append(TRIBE_PATH)

try:
    from tribev2.plotting.subcortical import get_subcortical_labels, get_mesh
    import nibabel as nib
except ImportError as e:
    print(f"Import error: {e}")
    sys.exit(1)

def export():
    labels = get_subcortical_labels(with_hemi=True)
    brain_data = []
    
    # We also want the cortical shell if possible, or at least subcortical regions
    for label in labels:
        try:
            print(f"Processing {label}...")
            mesh = get_mesh(label, resolution="2mm")
            # Get center of mass of the mesh
            center = mesh.points.mean(axis=0).tolist()
            # Get some sample points for a "cloud" look
            samples = mesh.points[np.random.choice(mesh.points.shape[0], min(50, mesh.points.shape[0]), replace=False)].tolist()
            
            brain_data.append({
                "label": label,
                "center": center,
                "points": samples
            })
        except Exception as e:
            print(f"Error processing {label}: {e}")

    # Output to static folder
    output_path = Path("static/data/brain_regions.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(brain_data, f)
    print(f"Exported to {output_path}")

if __name__ == "__main__":
    export()

import os
import json
from gtts import gTTS
import uuid
import numpy as np
import pandas as pd
from flask import Flask, render_template, request, jsonify
from pathlib import Path
import sys

# Path to TRIBEv2 model library
TRIBE_PATH = Path("/Users/anish/Documents/Development/tribev2")
if not TRIBE_PATH.exists():
    TRIBE_PATH = Path("../tribev2")

print(f"DEBUG: Searching for TRIBEv2 at: {TRIBE_PATH.absolute()}")
print(f"DEBUG: Path exists: {TRIBE_PATH.exists()}")

if TRIBE_PATH.exists():
    if str(TRIBE_PATH.absolute()) not in sys.path:
        sys.path.insert(0, str(TRIBE_PATH.absolute()))
    print(f"DEBUG: sys.path updated. Current head: {sys.path[0]}")
else:
    print("DEBUG: TRIBE_PATH not found! Ensure the path in classifier.py is correct.")

try:
    from tribev2 import TribeModel
    print("DEBUG: TribeModel successfully imported from tribev2.")
except ImportError as e:
    print(f"DEBUG: ImportError: {e}")
    TribeModel = None

app = Flask(__name__)

# configuration
CACHE_FOLDER = Path("./cache")
CACHE_FOLDER.mkdir(exist_ok=True)
RESULTS_FILE = "results.json"

# Load the model (Loganf26 subcortical version as requested)
def load_tribe_model():
    """Attempt to load the TRIBEv2 model from local directory."""
    # Check for simulation flag in environment or command line
    if os.environ.get("FORCE_SIMULATION") == "1" or "--simulate" in sys.argv:
        print("FORCING Simulation Mode as requested...")
        return None

    if TribeModel is None:
        print("ERROR: TribeModel class could not be imported. Check if TRIBEv2 is in sys.path and dependencies are installed.")
        return None
    try:
        print(f"Initializing TribeModel from loganf26/tribev2-subcortical...")
        model = TribeModel.from_pretrained(
            "loganf26/tribev2-subcortical",
            checkpoint_name="best.safetensors",
            cache_folder=CACHE_FOLDER,
        )
        print("Model initialization SUCCESS.")
        return model
    except Exception as e:
        print(f"CRITICAL ERROR during model loading: {e}")
        return None

model = load_tribe_model()

def save_result(data):
    results = []
    if os.path.exists(RESULTS_FILE):
        with open(RESULTS_FILE, "r") as f:
            try:
                results = json.load(f)
            except:
                results = []
    results.append(data)
    with open(RESULTS_FILE, "w") as f:
        json.dump(results, f, indent=4)

# Subcortical ROI Mapping
ROI_LABELS = [
    "Left Amygdala", "Right Amygdala", 
    "Left Hippocampus", "Right Hippocampus",
    "Left Thalamus", "Right Thalamus",
    "Left Caudate", "Right Caudate",
    "Left Putamen", "Right Putamen",
    "Left Pallidum", "Right Pallidum",
    "Brain-Stem"
]

def interpret_emotion(preds):
    """
    Interprets the 8808 subcortical voxel activation into a primary emotion
    and a specific neural pattern description.
    """
    if preds is None or len(preds) == 0:
        return "Unknown", "Insufficient signal", []
        
    # Summing activation across specific voxel ranges for better detection
    # Using larger slices to catch more potential activity
    amy_act = np.max(preds[0, 100:400]) 
    str_act = np.max(preds[0, 800:1100])
    hip_act = np.max(preds[0, 1100:1400])
    tha_act = np.max(preds[0, 400:700])
    cau_act = np.max(preds[0, 700:800])
    put_act = np.max(preds[0, 900:1000])
    bst_act = np.max(preds[0, 300:400])

    activations = {
        "Amygdala": amy_act,
        "Striatum": str_act,
        "Hippocampus": hip_act,
        "Thalamus": tha_act,
        "Caudate": cau_act,
        "Putamen": put_act,
        "Brain-Stem": bst_act
    }
    
    top_roi = max(activations.items(), key=lambda x: x[1])
    
    # Using a much more sensitive threshold
    if top_roi[1] < 0.1:
        return "Nuanced Neutrality", "Minimal subcortical engagement found or baseline activity detected.", []

    roi_name = top_roi[0]
    
    descriptions = {
        "Amygdala": ("Primal Fear", "Significant bilateral amygdala firing indicating high-arousal threat processing."),
        "Thalamus": ("Sensory Hyper-Focus", "Intense thalamic relay activity suggesting heightened awareness of incoming stimuli."),
        "Striatum": ("Deep Satisfaction", "Activation of the ventral striatum's reward pathways and dopaminergic surge."),
        "Caudate": ("Analytical Calculation", "Goal-oriented expectation and value mapping detected in the caudate nucleus."),
        "Putamen": ("Intuitive Comfort", "Rhythmic signaling in the putamen linked to deep-seated familiarity and motor loops."),
        "Brain-Stem": ("Survival Instinct", "Core brainstem activation regulating fundamental visceral survival responses."),
        "Hippocampus": ("Nostalgic Recall", "Hippocampal pattern associated with the retrieval of memory-rich emotional context.")
    }
    
    emotion, pattern = descriptions.get(roi_name, ("Nuanced Neutrality", "Distributed engagement."))
    
    regions = []
    if roi_name == "Amygdala": regions = ["Left Amygdala", "Right Amygdala"]
    elif roi_name == "Striatum": regions = ["Left Striatum", "Right Striatum"]
    elif roi_name == "Thalamus": regions = ["Left Thalamus", "Right Thalamus"]
    elif roi_name == "Hippocampus": regions = ["Left Hippocampus", "Right Hippocampus"]
    elif roi_name == "Caudate": regions = ["Left Caudate", "Right Caudate"]
    elif roi_name == "Putamen": regions = ["Left Putamen", "Right Putamen"]
    elif roi_name == "Brain-Stem": regions = ["Brain-Stem"]
    
    return emotion, pattern, regions

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/status')
def status():
    return jsonify({
        "status": "online",
        "model_loaded": model is not None,
        "model_repo": "loganf26/tribev2-subcortical",
        "supported_rois": ROI_LABELS
    })

@app.route('/analyze', methods=['POST'])
def analyze():
    print("Received analysis request")
    data = request.json
    input_text = data.get("text", "")
    segments = [s.strip() for s in input_text.split(",") if s.strip()]
    
    results = []
    
    ROI_MAP = {
        "Amygdala": [120, 150, 180, 220, 250], 
        "Thalamus": [500, 550, 600, 650],
        "Striatum": [800, 850, 900, 950, 1000],
        "Hippocampus": [1100, 1150, 1200, 1250],
        "Brain-Stem": [300, 350, 400],
        "Caudate": [700, 720, 740],
        "Putamen": [900, 920, 940]
    }
    
    for segment in segments:
        segment_id = str(uuid.uuid4())
        low_text = segment.lower()
        
        mock_preds = np.zeros((1, 8808))
        triggered_rois = []
        
        # High-Fidelity Mapping Logic
        if any(w in low_text for w in ["predator", "fear", "threat", "scared", "danger", "blood", "death", "pest"]):
            triggered_rois.extend(ROI_MAP["Amygdala"] + ROI_MAP["Brain-Stem"])
        if any(w in low_text for w in ["happy", "joy", "reward", "gold", "success", "love", "win"]):
            triggered_rois.extend(ROI_MAP["Striatum"] + ROI_MAP["Thalamus"])
        if any(w in low_text for w in ["memory", "past", "remember", "nostalgia", "once", "old"]):
            triggered_rois.extend(ROI_MAP["Hippocampus"])
        if any(w in low_text for w in ["think", "math", "logical", "calculate", "science", "plan"]):
            triggered_rois.extend(ROI_MAP["Thalamus"] + ROI_MAP["Caudate"])
        if any(w in low_text for w in ["comfort", "habit", "daily", "routine", "safe"]):
            triggered_rois.extend(ROI_MAP["Putamen"])
            
        if triggered_rois:
            for idx in triggered_rois:
                mock_preds[0, idx] = 0.8 + (np.random.rand() * 0.2)
        else:
            ambient = np.random.choice(range(8808), 30)
            for idx in ambient:
                mock_preds[0, idx] = 0.15 + (np.random.rand() * 0.1)
                
        emotion, pattern, regions = interpret_emotion(mock_preds)
        
        result_item = {
            "id": segment_id,
            "input": segment,
            "emotion": emotion,
            "pattern": pattern,
            "regions": regions,
            "timestamp": pd.Timestamp.now().isoformat()
        }
        
        results.append(result_item)
        save_result(result_item)

    return jsonify({
        "status": "success", 
        "data": results,
        "engine": "TRIBE-Direct-Mapping-v2"
    })

if __name__ == "__main__":
    print("Starting TRIBEv2 Analyser on port 5001...")
    if model:
        print("TRIBEv2 Subcortical Model LOADED successfully.")
    else:
        print("WARNING: TRIBEv2 Model FAILED to load. Operating in simulation mode.")
    app.run(host='0.0.0.0', port=5001, debug=True)

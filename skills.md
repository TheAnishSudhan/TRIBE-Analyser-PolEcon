skills:

- name: interface_creator
  description: Creates a dynamic web UI with sci-fi aesthetics (purple/blue/pink/white) and neuron animations for data input and brain mapping visualization.
  input: User text strings and processed brain mapping data.
  output: An interactive local web interface (localhost) featuring a central 3D brain and a connected neural network of nodes.
  error_handling: Falls back to a standard dashboard if 3D rendering or animations fail to load.

- name: tribe_interpreter
  description: Segregates comma-separated inputs, calls the TRIBEv2 model API, and manages the resulting data structures for each input.
  input: A single string containing comma-separated text segments.
  output: A collection of API responses mapped to each segment, stored in a sequential data structure.
  error_handling: Flags empty segments or API timeout errors for retry; skips invalid inputs with a warning.

- name: brain_visualiser
  description: Renders a 3D hologram interactive brain that lights up specific regions mapped to user inputs based on TRIBEv2 model data.
  input: Mapping data from tribe_interpreter and emotion-interpreter.
  output: Interactive 3D brain element on the web UI that responds to user selection of input-output nodes.
  error_handling: Displays a static 2D brain map if WebGL/3D resources are unavailable.

- name: emotion-interpreter
  description: Analyzes TRIBEv2 model output to classify human emotional responses by mapping cognitive activation patterns to emotional profiles.
  input: TRIBEv2 model activation patterns.
  output: Classified emotional labels (e.g., Joy, Fear, Surprise) associated with specific input-output nodes.
  error_handling: Categorizes as 'Complex/Ambiguous' if patterns do not align with known emotional profiles.
# TRIBEv2 emotional impact analyser

---

## Your Input 
```
you will receive input as text directly on a web interface from the user; the input will be texts separated by commas. each text is to be conso=idered a separate input. 
```
## Your Output File
```
you will output the result on the web interface itself in an interactuve format; you may also store the data in a file of the appropriate format under the tribe-polecon folder
```

## Run Command
```bash
python classifier.py 
```
---

## Skills to Define in skills.md
- `interface_creator` — a complete dynamic web ui interface running on local host which is triggered/started on running classifier.py; the ui interface inputs data from the user, shows visualisation of the brain mapping created by the TRIBEv2 model and outputs the result; it is very dynamic and visual having animations and movements of neurons exhibiting sci-fi design aesthetic; it will have purple, blue, pink, white etc colour scheme; the interface will display the output like a large connected neural network with the input-output forming each node and the brain visualisation at the center of it
- `tribe_interpreter` — reads the input, separates them into separate points and stores them in appropriate data structure following which it calls the TRIBEv2 mmodel via api and feeds the segregate data to it one by one, recording the responses corresponing to each input in a separate data structure
- `brain_visualiser` — creates a 3d hologram interactive brain element which is displayed on the web ui interface; the model lights up the parts of the brain mapped to the inputs provided by the user as per the output provoded b the TRIBEv2 model -- using data stored/created by the other skills; the visualisation is interactive and users can play around with it; depending on the input-output pair selectedm, the corresponding pair lights up
- `emotion-interpreter` - the output produced by the TRIBEv2 model is used to identify the emotional response induced in a human on receiving the particular input; this is done by mapping corresponding usual cognitive activation areas, regions, patterns with emotional responses and identifying such patterns in the output to classify the emotions

---


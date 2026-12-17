# EOG-based control interface for a prosthetic hand
This project implements eye movement detection based on an electrooculography (EOG) signal recorded with the Neurobit Optima+ 4 BLE. The detected movements are translated into hand gesture commands intended for prosthetic hand control.
1. The acquisition program (C) reads two EOG channels from a Neurobit Optima+ 4 BLE amplifier.
2. Samples are passed through a pipe to the Python application.
3. The signal is band-pass filtered (2nd order Butterworth, 0.05–15 Hz).
4. Eye movements are detected by amplitude thresholding.
5. Recognized commands are highlighted in the GUI, next to a live signal plot with adjustable thresholds.
   
## Required libraries
to do 

## Neurobit API (not included)
To build and run the project, the Neurobit Systems API is needed. These files are not part of this repository because their license does not allow redistribution. Obtain them from the manufacturer.

Required files:

- `api.h`, `common.h`, `dev_info.h`, `param.h` (API headers)
- `NeurobitDrv64.dll` (device driver library)

## Running
to do
## Acknowledgements
to do 

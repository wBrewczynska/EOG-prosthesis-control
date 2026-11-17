Simple example of console application interoperating with portable 
biofeedback devices by Neurobit Systems. ANSI C source code for 
Microsoft Windows 2000/XP/2003 Server/Vista/7/8/10/11.

The application enables to configure device and measurement session,
test electrode-skin impedance / input circuit continuity (for devices 
supporting the tests controlled by a computer), next launches measurement 
and dumps physiological signal samples on the screen (Tab Separated 
Values format).
NOTE: This version of console dump application shows asynchronous 
(non-blocking) usage of NdStartMeasurement function.

REMARK! Fast console output may significantly burden processor and
limit effective data link throughput. In order to avoid link failure
states use this example only with low sample rates, with small console
window or with stdout redirected to disk file.

The application uses NeurobitDrv.DLL API driver. Its functions are 
defined in api.h file. Especially, NdCreateDevWindow() function is used
to open device configuration and test window.

The project for Visual Studio is included. 

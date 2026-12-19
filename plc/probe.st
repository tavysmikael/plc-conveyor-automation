PROGRAM probe
VAR
  simulated_input AT %MW0 : UINT;
  simulated_output AT %QX0.0 : BOOL;
END_VAR
simulated_output := simulated_input = 1;
END_PROGRAM
CONFIGURATION Config0
RESOURCE Res0 ON PLC
TASK Main(INTERVAL := T#20ms, PRIORITY := 0);
PROGRAM Inst0 WITH Main : probe;
END_RESOURCE
END_CONFIGURATION

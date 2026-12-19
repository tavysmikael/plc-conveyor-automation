FUNCTION_BLOCK PermissivesLD
  VAR_INPUT
    EmergencyHealthy : BOOL;
    HeartbeatHealthy : BOOL;
  END_VAR
  VAR_OUTPUT
    Permit : BOOL;
  END_VAR

  Permit := HeartbeatHealthy AND EmergencyHealthy;
END_FUNCTION_BLOCK

FUNCTION_BLOCK OutputsLD
  VAR_INPUT
    Permit : BOOL;
    Running : BOOL;
    NoFault : BOOL;
    MotorRequest : BOOL;
    DiverterRequest : BOOL;
    DiverterWindow : BOOL;
  END_VAR
  VAR_OUTPUT
    Motor : BOOL;
    Diverter : BOOL;
  END_VAR

  Motor := MotorRequest AND NoFault AND Running AND Permit;
  Diverter := DiverterRequest AND DiverterWindow AND NoFault AND Running AND Permit;
END_FUNCTION_BLOCK

PROGRAM Conveyor
  VAR
    HbOK : BOOL;
    HbSeen : BOOL;
    MotorRequest : BOOL;
    DiverterRequest : BOOL;
    DiverterWindow : BOOL;
    Start : BOOL;
    Stop : BOOL;
    Reset : BOOL;
    WasEntry : BOOL;
    WasExitA : BOOL;
    WasExitB : BOOL;
    EdgeEntry : BOOL;
    EdgeA : BOOL;
    EdgeB : BOOL;
    Clean : BOOL;
    PositionOK : BOOL;
    Booted : BOOL;
    LastHeartbeat : UINT := 0;
    NewFault : UINT := 0;
    Perm : PermissivesLD;
    Gate : OutputsLD;
    HbTimer : TON;
    ClassTimer : TON;
    ExitTimer : TON;
    ActTimer : TON;
    ClearTimer : TON;
    HomeTimer : TON;
  END_VAR
  VAR
    Entry AT %MW0 : UINT := 0;
    ClassPresence AT %MW1 : UINT := 0;
    TypeB AT %MW2 : UINT := 0;
    ExitA AT %MW3 : UINT := 0;
    ExitB AT %MW4 : UINT := 0;
    AtB AT %MW5 : UINT := 0;
    AtHome AT %MW6 : UINT := 0;
    EStopSim AT %MW7 : UINT := 0;
    Empty AT %MW8 : UINT := 0;
    Heartbeat AT %MW9 : UINT := 0;
    StartCmd AT %MW16 : UINT := 0;
    StopCmd AT %MW17 : UINT := 0;
    ResetCmd AT %MW18 : UINT := 0;
    Line AT %MW32 : UINT := 0;
    PieceStep AT %MW33 : UINT := 0;
    Alarm AT %MW34 : UINT := 0;
    CountA AT %MW35 : UINT := 0;
    CountB AT %MW36 : UINT := 0;
    Total AT %MW37 : UINT := 0;
    Ready AT %MW38 : UINT := 0;
    Destination AT %MW39 : UINT := 0;
    HeartbeatEcho AT %MW40 : UINT := 0;
    ScanCounter AT %MW41 : UINT := 0;
    Recovery AT %MW42 : UINT := 0;
    MotorStatus AT %MW43 : UINT := 0;
    DiverterStatus AT %MW44 : UINT := 0;
    PermitStatus AT %MW45 : UINT := 0;
    HeartbeatStatus AT %MW46 : UINT := 0;
    Motor AT %QX0.0 : BOOL := FALSE;
    Diverter AT %QX0.1 : BOOL := FALSE;
  END_VAR

  (* All command mailboxes are consumed in this scan, including rejected commands. *)
  Start := StartCmd <> 0; Stop := StopCmd <> 0; Reset := ResetCmd <> 0;
  StartCmd := 0; StopCmd := 0; ResetCmd := 0;
  ScanCounter := ScanCounter + 1;
  IF Heartbeat <> LastHeartbeat THEN HbSeen := TRUE; END_IF;
  HbTimer(IN := Heartbeat = LastHeartbeat, PT := T#1200ms);
  LastHeartbeat := Heartbeat;
  HbOK := HbSeen AND NOT HbTimer.Q;
  HeartbeatEcho := Heartbeat;
  Perm(EmergencyHealthy := EStopSim = 0, HeartbeatHealthy := HbOK);
  EdgeEntry := (Entry <> 0) AND NOT WasEntry;
  EdgeA := (ExitA <> 0) AND NOT WasExitA;
  EdgeB := (ExitB <> 0) AND NOT WasExitB;
  Clean := (Empty = 1) AND (Entry = 0) AND (ClassPresence = 0) AND
           (ExitA = 0) AND (ExitB = 0) AND (AtHome = 1) AND (AtB = 0);

  (* Timers use IEC time, not a count of communications updates. *)
  ClassTimer(IN := (Line = 1) AND (PieceStep = 10), PT := T#3500ms);
  ActTimer(IN := (Line = 1) AND (PieceStep = 20), PT := T#1200ms);
  ExitTimer(IN := (Line = 1) AND (PieceStep = 30), PT := T#4500ms);
  ClearTimer(IN := (Line = 1) AND (PieceStep = 40), PT := T#1800ms);
  HomeTimer(IN := (Line = 1) AND (PieceStep = 50), PT := T#1200ms);
  NewFault := 0;
  IF NOT Booted THEN
    Line := 0; PieceStep := 0; Alarm := 0; Recovery := 1; Booted := TRUE;
    Start := FALSE; Reset := FALSE;
  END_IF;

  (* First cause priority: emergency, heartbeat, sensor/sequence, supervision. *)
  IF EStopSim <> 0 THEN NewFault := 1;
  ELSIF (Line = 1) AND NOT HbOK THEN NewFault := 2;
  ELSIF (Line = 1) AND (AtB <> 0) AND (AtHome <> 0) THEN NewFault := 10;
  ELSIF (Line = 1) AND EdgeEntry AND (PieceStep <> 0) THEN NewFault := 3;
  ELSIF (Line = 1) AND (((ExitA <> 0) OR (ExitB <> 0)) AND
        ((PieceStep <> 30) AND (PieceStep <> 40))) THEN NewFault := 7;
  ELSIF (Line = 1) AND ((PieceStep = 30) OR (PieceStep = 40)) AND
        (((Destination = 1) AND (ExitB <> 0)) OR
         ((Destination = 2) AND (ExitA <> 0))) THEN NewFault := 7;
  ELSIF ClassTimer.Q THEN NewFault := 4;
  ELSIF ExitTimer.Q THEN NewFault := 5;
  ELSIF ActTimer.Q THEN NewFault := 6;
  ELSIF ClearTimer.Q THEN NewFault := 9;
  ELSIF HomeTimer.Q THEN NewFault := 8;
  ELSIF (Line = 1) AND (PieceStep = 0) AND (ClassPresence <> 0) THEN NewFault := 3;
  END_IF;

  IF NewFault <> 0 THEN
    IF Alarm = 0 THEN Alarm := NewFault; END_IF;
    Line := 2; Recovery := 1;
  ELSIF Stop THEN
    IF Alarm = 0 THEN Line := 0; END_IF;
    Recovery := 1;
  ELSIF Reset THEN
    IF Perm.Permit AND Clean THEN
      Line := 0; PieceStep := 0; Alarm := 0; Recovery := 0; Destination := 0;
    END_IF;
  ELSIF Start AND (Line = 0) AND (Recovery = 0) AND (Alarm = 0) AND Perm.Permit AND Clean THEN
    Line := 1; PieceStep := 0;
  END_IF;

  IF Line = 1 THEN
    CASE PieceStep OF
      0: IF EdgeEntry THEN
           IF (ExitA = 0) AND (ExitB = 0) AND (AtHome = 1) THEN PieceStep := 10;
           ELSE NewFault := 3; END_IF;
         END_IF;
      10: IF ClassPresence = 1 THEN
            IF TypeB = 0 THEN Destination := 1; ELSE Destination := 2; END_IF;
            PieceStep := 20;
          END_IF;
      20: PositionOK := ((Destination = 1) AND (AtHome = 1) AND (AtB = 0)) OR
                        ((Destination = 2) AND (AtB = 1) AND (AtHome = 0));
          IF PositionOK THEN PieceStep := 30; END_IF;
      30: IF ((Destination = 1) AND EdgeA) OR ((Destination = 2) AND EdgeB) THEN
            IF Total = 65535 THEN NewFault := 11;
            ELSE
              IF Destination = 1 THEN CountA := CountA + 1;
              ELSE CountB := CountB + 1; END_IF;
              Total := Total + 1; PieceStep := 40;
            END_IF;
          END_IF;
      40: IF (Empty = 1) AND (ExitA = 0) AND (ExitB = 0) AND
                 (ClassPresence = 0) AND (Entry = 0) THEN PieceStep := 50; END_IF;
      50: IF (AtHome = 1) AND (AtB = 0) THEN PieceStep := 0; Destination := 0; END_IF;
    END_CASE;
  END_IF;
  IF NewFault <> 0 THEN
    IF Alarm = 0 THEN Alarm := NewFault; END_IF;
    Line := 2; Recovery := 1;
  END_IF;
  (* Loss of required position stops transport in this very scan. *)
  PositionOK := ((Destination = 1) AND (AtHome = 1) AND (AtB = 0)) OR
                ((Destination = 2) AND (AtB = 1) AND (AtHome = 0));
  IF (Line = 1) AND ((PieceStep = 30) OR (PieceStep = 40)) AND NOT PositionOK THEN
    IF Alarm = 0 THEN Alarm := 6; END_IF;
    Line := 2; Recovery := 1;
  END_IF;
  MotorRequest := (PieceStep = 10) OR (PieceStep = 30) OR (PieceStep = 40);
  DiverterRequest := Destination = 2;
  DiverterWindow := (PieceStep = 20) OR (PieceStep = 30) OR (PieceStep = 40);
  Gate(Permit := Perm.Permit, Running := Line = 1, NoFault := Alarm = 0,
       MotorRequest := MotorRequest, DiverterRequest := DiverterRequest,
       DiverterWindow := DiverterWindow, Motor => Motor, Diverter => Diverter);
  IF (Line = 1) AND (PieceStep = 0) AND Clean THEN Ready := 1; ELSE Ready := 0; END_IF;
  IF Motor THEN MotorStatus := 1; ELSE MotorStatus := 0; END_IF;
  IF Diverter THEN DiverterStatus := 1; ELSE DiverterStatus := 0; END_IF;
  IF Perm.Permit THEN PermitStatus := 1; ELSE PermitStatus := 0; END_IF;
  IF HbOK THEN HeartbeatStatus := 1; ELSE HeartbeatStatus := 0; END_IF;
  WasEntry := Entry <> 0; WasExitA := ExitA <> 0; WasExitB := ExitB <> 0;
END_PROGRAM


CONFIGURATION Config0

  RESOURCE Res0 ON PLC
    TASK Main(INTERVAL := T#20ms,PRIORITY := 0);
    PROGRAM Inst0 WITH Main : Conveyor;
  END_RESOURCE
END_CONFIGURATION

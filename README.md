
<div align="center">

# PLC Conveyor Automation

**A reproducible industrial automation laboratory for PLC programming, conveyor sorting, virtual plant simulation, and HMI supervision.**

Design, simulate, control, and validate an industrial conveyor sorting process using IEC 61131-3 programming languages, Modbus TCP communication, and a containerized automation environment.

![OpenPLC](https://img.shields.io/badge/OpenPLC-v3-00599C)
![IEC 61131-3](https://img.shields.io/badge/IEC-61131--3-475569)
![Ladder Logic](https://img.shields.io/badge/PLC-Ladder%20Diagram-0078D4)
![Structured Text](https://img.shields.io/badge/PLC-Structured%20Text-660099)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Modbus TCP](https://img.shields.io/badge/Protocol-Modbus%20TCP-E65100)
![FUXA](https://img.shields.io/badge/HMI-FUXA-009688)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub-Actions-2088FF?logo=githubactions&logoColor=white)
![Pytest](https://img.shields.io/badge/Testing-Pytest-0A9EDC?logo=pytest&logoColor=white)
![Playwright](https://img.shields.io/badge/E2E-Playwright-2EAD33)
![Hardware](https://img.shields.io/badge/Physical%20Hardware-Not%20Required-2EA44F)
![Environment](https://img.shields.io/badge/Environment-Virtual%20Laboratory-475569)

[Architecture and Design](docs/design.md) ·
[I/O Mapping](config/io.csv) ·
[Validation Evidence](evidence/validation.md) ·
[CI Workflow](.github/workflows/ci.yml)

</div>

---

## Overview

PLC Conveyor Automation is an educational engineering project designed to demonstrate the architecture, programming techniques, communication mechanisms, and operational behavior of an industrial conveyor sorting system.

The platform integrates an actual OpenPLC runtime executing Ladder Diagram (LD) and Structured Text (ST), a Python-based virtual physical plant, and a FUXA Human-Machine Interface (HMI).

The laboratory simulates a conveyor responsible for identifying and sorting Type A and Type B products into two different destinations.

The control system manages operational permissives, actuator positioning, product classification, confirmed production counting, fault detection, communication supervision, and controlled recovery.

Unlike a standalone conveyor animation, this project separates industrial control logic from physical plant behavior and supervisory interaction.

The complete environment operates locally without requiring physical PLCs, sensors, actuators, industrial networks, or cloud subscriptions.

### Problem Statement

Industrial automation systems require coordinated interaction between controllers, sensors, actuators, communication networks, and supervisory interfaces.

Developing and validating these systems introduces engineering challenges involving:

- Sequential process control.
- Sensor and actuator coordination.
- Industrial communication.
- Operational permissives.
- Fault detection.
- Product classification.
- Production counting.
- Communication supervision.
- Controlled recovery.
- Human-machine interaction.

Access to industrial automation equipment can be restricted by hardware costs, infrastructure availability, operational constraints, and safety requirements.

This project provides a reproducible virtual laboratory for studying these challenges using actual PLC execution and simulated physical processes.

### Project Scope

The platform is intended for:

- Industrial automation education.
- PLC programming practice.
- IEC 61131-3 programming.
- Industrial communication experimentation.
- Sequential control engineering.
- HMI and supervisory system development.
- Virtual commissioning concepts.
- Fault detection and recovery.
- Systems integration.
- Engineering portfolio development.

> [!IMPORTANT]
> This project is a virtual industrial automation laboratory.
>
> The emergency-stop input is exclusively simulated and explicitly identified in the HMI.
>
> The platform does not control physical equipment or implement a certified industrial safety function.
>
> No production deployment, functional safety certification, or industrial regulatory compliance is claimed.

---

## Table of Contents

- [Key Features](#key-features)
- [Engineering Objectives](#engineering-objectives)
- [Screenshots](#screenshots)
- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [Technical Specifications](#technical-specifications)
- [Quick Start](#quick-start)
- [Industrial Process](#industrial-process)
- [PLC Programming](#plc-programming)
- [State Machine](#state-machine)
- [Virtual Plant Simulation](#virtual-plant-simulation)
- [Industrial Communication](#industrial-communication)
- [I/O Mapping](#io-mapping)
- [HMI and Supervision](#hmi-and-supervision)
- [Fault Detection and Recovery](#fault-detection-and-recovery)
- [Demonstration Scenarios](#demonstration-scenarios)
- [Repository Structure](#repository-structure)
- [Security and Safety Boundaries](#security-and-safety-boundaries)
- [Reliability and Operational Integrity](#reliability-and-operational-integrity)
- [Development and Testing](#development-and-testing)
- [Continuous Integration](#continuous-integration)
- [Performance and Validation](#performance-and-validation)
- [Engineering Decisions](#engineering-decisions)
- [Known Limitations](#known-limitations)
- [Roadmap](#roadmap)
- [Engineering Competencies](#engineering-competencies)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [Responsible Use](#responsible-use)
- [Third-Party Software](#third-party-software)

---

## Key Features

| Feature | Description |
| --- | --- |
| Actual PLC execution | Industrial control logic executed by an OpenPLC runtime. |
| IEC 61131-3 programming | Executable Ladder Diagram and Structured Text. |
| Sequential control | Explicit product-processing state machine. |
| Product classification | Identification and sorting of Type A and Type B products. |
| Virtual physical plant | Python-based simulation of conveyor movement and sensors. |
| Actuator simulation | Physical diverter positioning with configurable delay. |
| Modbus TCP | Industrial communication between PLC, plant, and HMI. |
| HMI supervision | Interactive FUXA operator interface. |
| Operational permissives | PLC-controlled conditions for enabling operation. |
| Confirmed production counting | Products counted only after valid destination confirmation. |
| Independent line state | Separation between line operation and product-processing state. |
| Fault detection | Detection of abnormal process and communication conditions. |
| First-cause indication | Structured fault handling with first-cause information. |
| Heartbeat monitoring | Supervision of communication between plant and controller. |
| Controlled recovery | Explicit fault resolution, plant clearance, reset, and restart. |
| Simulated emergency input | Educational demonstration of operational interruption. |
| Single-piece processing | Controlled processing of one active product at a time. |
| Command acknowledgement | Operator commands consumed and cleared by their designated component. |
| Centralized timing | Process timing parameters maintained in configuration. |
| Reproducible PLC generation | Automated generation and compilation of LD/ST logic. |
| Automated HMI restoration | Native FUXA project imported through the local API. |
| Integration verification | Automated tests against the actual OpenPLC runtime. |
| Browser-based E2E testing | Automated interaction with the FUXA interface. |
| Containerized deployment | Reproducible local infrastructure using Docker Compose. |
| Hardware-independent operation | No physical industrial components required. |

---

## Engineering Objectives

The project explores practical engineering challenges associated with industrial control systems and automated manufacturing processes.

Its primary objectives are to:

- Implement industrial control using IEC 61131-3 languages.
- Combine Ladder Diagram and Structured Text within a PLC application.
- Model a conveyor sorting process using a virtual physical plant.
- Separate physical behavior from industrial control decisions.
- Implement deterministic sequential control logic.
- Establish operational permissives and output authorization.
- Coordinate virtual sensors and actuators.
- Implement industrial communication through Modbus TCP.
- Develop an operator-facing HMI.
- Detect abnormal process conditions.
- Implement communication supervision.
- Prevent unconfirmed production counting.
- Preserve first-cause fault information.
- Require explicit recovery after abnormal conditions.
- Validate PLC behavior through automated integration tests.
- Verify supervisory interactions through browser automation.
- Establish reproducible engineering environments.
- Document technical decisions, assumptions, and limitations.

---

## Screenshots

### Industrial Conveyor HMI

The following screenshot was captured from the actual FUXA interface connected to the OpenPLC runtime and Python virtual plant.

![Industrial conveyor HMI connected to OpenPLC and Python virtual plant](evidence/hmi-aba.png)

The interface provides operator interaction with the simulated conveyor process, including operating commands, product insertion, process status, production counters, and fault scenarios.

This screenshot represents the running laboratory.

It is not a mockup or evidence of a physical industrial installation.

---

## System Architecture

The platform separates industrial control, virtual physical behavior, supervisory interaction, and communication infrastructure.

```mermaid
flowchart LR
    subgraph OPERATOR["Operator Layer"]
        USER["Operator"]
        HMI["FUXA HMI"]
    end

    subgraph CONTROL["Industrial Control Layer"]
        PLC["OpenPLC v3"]
        LD["Ladder Diagram"]
        ST["Structured Text"]
        PLC --- LD
        PLC --- ST
    end

    subgraph PLANT["Virtual Physical Plant"]
        SIM["Python Simulator"]
        CONV["Conveyor"]
        SENSOR["Virtual Sensors"]
        ACT["Virtual Diverter"]
        SIM --- CONV
        SIM --- SENSOR
        SIM --- ACT
    end

    USER <--> HMI

    HMI -->|"Modbus FC16: Commands"| PLC
    PLC -->|"Modbus FC3: Status and Counters"| HMI

    SIM -->|"Modbus FC16: Sensors and Heartbeat"| PLC
    PLC -->|"Modbus FC1: Outputs"| SIM
    PLC -->|"Modbus FC3: Ready"| SIM

    HMI -.->|"Simulation requests through PLC registers"| SIM
```

### Architectural Layers

| Layer | Component | Responsibility |
| --- | --- | --- |
| Operator | Web browser | Human interaction with the laboratory. |
| Supervision | FUXA | Process visualization and explicit operator commands. |
| Control | OpenPLC | Operational state, permissives, outputs, alarms, and counting. |
| Control logic | Ladder Diagram | Permissives and final output authorization. |
| Sequence logic | Structured Text | Process sequencing, supervision, and fault handling. |
| Physical simulation | Python | Geometry, movement, actuator behavior, and virtual sensors. |
| Communication | Modbus TCP | Exchange of process signals and commands. |
| Infrastructure | Docker Compose | Reproducible local service execution. |
| Verification | Pytest and Playwright | Automated functional and integration validation. |

### Separation of Responsibilities

#### OpenPLC

The PLC is the single authority responsible for:

- Operational line state.
- Process sequence.
- Operational permissives.
- Destination selection.
- Motor and diverter outputs.
- Alarm generation.
- Production counting.
- Recovery authorization.

#### Structured Text

Structured Text implements:

- Sequential process logic.
- TON timer supervision.
- Product type capture.
- Process transitions.
- First-cause fault handling.
- Confirmed exit counting.

#### Ladder Diagram

Executable Ladder Diagram networks implement:

- `PermissivesLD`.
- `OutputsLD`.

The Ladder logic participates in the PLC execution cycle and is not merely a documentation representation.

#### Python Virtual Plant

The simulator implements:

- Conveyor geometry.
- Product movement.
- Virtual sensor behavior.
- Diverter positioning.
- Actuator delay.
- Product queue management.
- Synthetic fault conditions.

The simulator does not independently select the product destination.

Routing follows the physical position of the simulated diverter.

#### FUXA

The HMI reads actual process information and writes only explicit operator commands and simulation requests.

It does not directly write PLC-controlled outputs or production counters.

---

## Technology Stack

| Category | Technology | Purpose |
| --- | --- | --- |
| PLC runtime | OpenPLC v3 | Execution of industrial control logic. |
| PLC standard | IEC 61131-3 | Industrial controller programming languages. |
| Graphical programming | Ladder Diagram | Permissives and output authorization. |
| Textual programming | Structured Text | Sequential control and process supervision. |
| PLC editor | OpenPLC Editor | Inspection and editing of PLC projects. |
| PLC compilation | MatIEC | IEC program compilation. |
| Simulation | Python 3.12 | Virtual physical plant implementation. |
| Industrial protocol | Modbus TCP | Process data and command exchange. |
| HMI | FUXA 1.2.9 | Operator interface and process supervision. |
| Configuration | JSON and CSV | Timing parameters, versions, and I/O mapping. |
| Infrastructure | Docker | Containerized service execution. |
| Orchestration | Docker Compose | Local service lifecycle management. |
| Static analysis | Ruff | Python source code linting. |
| Unit testing | Pytest | Automated functional verification. |
| Integration testing | Pytest | Actual PLC runtime verification. |
| Browser automation | Playwright | HMI end-to-end testing. |
| Browser runtime | Chromium | Automated supervisory interface testing. |
| Test tooling | Node.js 24 | Browser test execution. |
| Continuous integration | GitHub Actions | Automated engineering verification. |
| Architecture documentation | Mermaid | System and state diagrams. |
| Version control | Git | Source code and configuration management. |

---

## Technical Specifications

The following values describe the documented laboratory configuration.

They are not certified industrial operating parameters or measured production performance guarantees.

### General Specifications

| Parameter | Configuration |
| --- | --- |
| PLC runtime | OpenPLC v3 |
| PLC task period | 20 ms |
| Plant polling interval | 50 ms |
| Product categories | A and B |
| Product destinations | 2 |
| Active products | 1 |
| Industrial protocol | Modbus TCP |
| HMI | FUXA 1.2.9 |
| Host PLC endpoint | `127.0.0.1:1502` |
| Internal PLC endpoint | `openplc:502` |
| HMI endpoint | `127.0.0.1:1881` |
| Physical hardware | Not required |
| Deployment scope | Local virtual laboratory |
| Production counter type | UINT, 16-bit |
| Counter maximum representable value | 65,535 |
| Counter retention | Non-retentive |

### Physical Plant Parameters

| Parameter | Configured Value |
| --- | --- |
| Conveyor velocity | 0.5 m/s |
| Classification position | 0.9 m |
| Diverter junction | 1.65 m |
| Exit position | 2.2 m |
| Actuator movement time | 250 ms |

### Process Supervision Parameters

| Parameter | Configured Timeout |
| --- | --- |
| Classification | 3,500 ms |
| Exit confirmation | 4,500 ms |
| Actuator positioning | 1,200 ms |
| Actuator return | 1,200 ms |
| Product release | 1,800 ms |
| Heartbeat supervision | 1,200 ms |

Timing parameters are centralized in:

[`config/timing.json`](config/timing.json)

These parameters are based on the virtual plant model and documented polling configuration.

They must not be interpreted as validated timing requirements for physical industrial equipment.

---

## Quick Start

### Prerequisites

The documented Windows environment requires:

- Git.
- Python 3.12.
- Docker Desktop.
- Linux containers.
- WSL2 enabled.
- Internet access for initial dependency retrieval.

Optional development tools:

- OpenPLC Editor, for graphical PLC inspection and editing.
- Node.js 24, for automated browser testing.

Reserve several gigabytes of available storage for the initial build.

No physical PLC, sensor, actuator, or industrial network adapter is required.

### Windows 11

#### 1. Clone the Repository

```powershell
git clone https://github.com/tavysmikael/plc-conveyor-automation.git
cd plc-conveyor-automation
```

If the repository already exists locally, use the existing checkout instead of cloning over local modifications.

#### 2. Create the Python Environment

```powershell
py -3.12 -m venv .venv
```

#### 3. Install Dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

#### 4. Bootstrap the Laboratory

```powershell
.\.venv\Scripts\python.exe scripts/bootstrap.py
```

#### 5. Generate the PLC Program

```powershell
.\.venv\Scripts\python.exe scripts/build_plc.py
```

#### 6. Start the Infrastructure

```powershell
docker compose --profile demo up -d --build
```

The initial build compiles the official OpenPLC runtime, MatIEC, and required Linux dependencies.

#### 7. Restore the HMI

```powershell
.\.venv\Scripts\python.exe scripts/import_hmi.py
```

#### 8. Access the Operator Interface

Open:

**<http://127.0.0.1:1881>**

Wait for the plant communication and PLC online indicators.

Use the following operating sequence:

```text
REARME → PARTIDA → Inserir A / Inserir B
```

The HMI uses Portuguese operator labels.

The conveyor starts in a stopped condition and requires an explicit reset and start command.

The motor remains stopped until a product is available for processing.

### Linux and macOS

```bash
git clone https://github.com/tavysmikael/plc-conveyor-automation.git

cd plc-conveyor-automation

python3 -m venv .venv

.venv/bin/python -m pip install -r requirements.txt

.venv/bin/python scripts/bootstrap.py

.venv/bin/python scripts/build_plc.py

docker compose --profile demo up -d --build

.venv/bin/python scripts/import_hmi.py
```

Open:

**<http://127.0.0.1:1881>**

### Platform Validation Status

| Environment | Status |
| --- | --- |
| macOS ARM64 with Docker Desktop | Execution observed in documented validation. |
| Windows 11 with WSL2 | Equivalent Linux-container procedure documented; not executed in the referenced validation session. |
| Ubuntu 24.04 | Configured CI environment. |
| Python 3.9 / 3.12 | Configured CI test matrix. |

See [Validation Evidence](evidence/validation.md) for actual results and outstanding verification.

### Service Management

Inspect service status:

```bash
docker compose --profile demo ps
```

Inspect simulator logs:

```bash
docker compose --profile demo logs -f simulator
```

Stop the laboratory:

```bash
docker compose --profile demo stop
```

Resume services:

```bash
docker compose --profile demo up -d
```

After restarting services, inspect alarms, clear the plant when necessary, reset the controller, and issue a new start command.

Do not assume that restarting infrastructure authorizes process operation.

### Running the Simulator on the Host

Stop the containerized simulator before starting another simulator instance.

Windows:

```powershell
docker compose --profile demo stop simulator

.\.venv\Scripts\python.exe -m simulator.run --demo
```

Linux/macOS:

```bash
docker compose --profile demo stop simulator

.venv/bin/python -m simulator.run --demo
```

The `--demo` option queues an A/B/A product sequence.

Reset and start commands remain under operator control.

Without `--demo`, products are inserted through the HMI.

> [!WARNING]
> Do not run two simulator instances against the same PLC runtime.
>
> Concurrent simulators may write conflicting plant signals.

---

## Industrial Process

The laboratory represents an automated conveyor sorting process with two product categories and two destinations.

### Process Flow

```mermaid
flowchart TD
    A["Product insertion"]
    B["PLC readiness"]
    C["Conveyor movement"]
    D["Classification sensor"]
    E["Product type capture"]
    F{"Product type"}
    G["Destination A"]
    H["Destination B"]
    I["Diverter positioning"]
    J["Expected exit confirmation"]
    K{"Correct exit?"}
    L["Increment confirmed counter"]
    M["Fault condition"]
    N["Product release"]
    O["Diverter return"]
    P["Ready for next product"]

    A --> B --> C --> D --> E --> F
    F -->|A| G
    F -->|B| H
    G --> I
    H --> I
    I --> J --> K
    K -->|Yes| L --> N --> O --> P
    K -->|No| M
```

### Process Responsibilities

| Stage | Responsibility |
| --- | --- |
| Product insertion | Operator or predefined simulation queue. |
| Product movement | Virtual physical plant. |
| Classification | Virtual sensor signals and PLC logic. |
| Destination selection | PLC control logic. |
| Diverter movement | PLC output and virtual actuator model. |
| Exit confirmation | Virtual exit sensors. |
| Production counting | PLC-controlled confirmed counting. |
| Product release | PLC sequence and physical plant state. |
| Recovery | Explicit operator interaction and PLC authorization. |

### Production Counting

The controller increments production counters only after the expected product exit is confirmed.

The documented counters are:

- `CountA`.
- `CountB`.
- `Total`.

A product that does not reach its confirmed destination must not generate a successful production count.

Production counters are non-retentive and reset when the PLC runtime is restarted.

---

## PLC Programming

The project combines two IEC 61131-3 programming languages.

### Ladder Diagram

Ladder Diagram is used for executable logic associated with operational permissives and output authorization.

| Program Component | Responsibility |
| --- | --- |
| `PermissivesLD` | Evaluate operational conditions and permissives. |
| `OutputsLD` | Authorize final motor and diverter outputs. |

### Structured Text

The `Conveyor` Structured Text program implements the sequential process behavior.

Responsibilities include:

- Product classification.
- Product type capture.
- Process state transitions.
- TON timer supervision.
- First-cause fault handling.
- Expected exit confirmation.
- Production counting.
- Controlled recovery.

### PLC Execution Cycle

```mermaid
flowchart TD
    A["PLC task cycle: 20 ms"]
    B["Read current process signals"]
    C["Execute PermissivesLD"]
    D["Execute ST supervision and sequence"]
    E["Evaluate operational state"]
    F["Execute final LD output authorization"]
    G["Update process outputs and status"]
    H["Next PLC task cycle"]

    A --> B --> C --> D --> E --> F --> G --> H
    H --> A
```

This diagram summarizes the documented execution order.

The configured 20 ms task period is not a measured hard real-time execution guarantee.

### PLC Source Files

| File | Purpose |
| --- | --- |
| [`plc/project.xml`](plc/project.xml) | Versioned PLC project for graphical inspection. |
| [`plc/sequence.st.in`](plc/sequence.st.in) | Structured Text sequence source template. |
| [`plc/generated/conveyor.st`](plc/generated/conveyor.st) | Generated and reviewable PLC program. |
| [`scripts/build_plc.py`](scripts/build_plc.py) | PLC project generation and validation. |
| [`config/timing.json`](config/timing.json) | Centralized timing configuration. |
| [`config/versions.json`](config/versions.json) | Runtime and editor revision information. |

### OpenPLC Editor

Install the official editor:

[OpenPLC Editor](https://github.com/thiagoralves/OpenPLC_Editor)

Open:

```text
plc/project.xml
```

Inspect:

- `PermissivesLD`.
- `OutputsLD`.
- `Conveyor`.
- The 20 ms Main task.

To export the program:

```text
File → Generate Program As...
```

Export to:

```text
plc/generated/conveyor.st
```

The equivalent automated generation procedure is:

```bash
python scripts/build_plc.py
```

The script uses the official parser and PLC generation components and validates the XML project.

### Compilation and Runtime Loading

Restart the PLC service:

```bash
docker compose restart openplc
```

Inspect compilation logs:

```bash
docker compose logs openplc
```

The expected successful compilation message is:

```text
Compilation finished successfully!
```

The runtime invokes the official compilation script, generates C code, and starts the OpenPLC core with an empty hardware layer.

After recompilation:

- The controller starts stopped.
- Outputs remain disabled initially.
- Non-retentive counters reset.
- Explicit reset and start commands are required.

Do not recompile during a demonstration whose current state must be preserved.

### Source Management

The source of authorship is maintained through:

- `plc/sequence.st.in`.
- Ladder networks generated by `scripts/build_plc.py`.
- `config/timing.json`.

Generated XML and Structured Text are versioned for inspection and runtime reproducibility.

Generated C files, compiled binaries, and downloaded dependencies remain outside version control.

Changes made through the graphical editor must be reconciled with the maintained source files.

Regeneration replaces the generated XML and Structured Text.

### Validation Boundary

Graphical import using the Windows OpenPLC Editor was not executed in the referenced validation session.

The documented verification covers the XML parser, official Ladder network generator, compilation, and actual runtime execution.

---

## State Machine

The control architecture separates operational line state from the active product-processing step.

### Line State

The line has three operational conditions:

| State | Meaning |
| --- | --- |
| Stopped | Operation is not authorized. |
| Running | The line is authorized to process products. |
| Fault | An abnormal condition requires controlled recovery. |

### Product Processing State

The product-processing sequence manages classification, positioning, confirmation, release, and return.

```mermaid
stateDiagram-v2
    [*] --> Stopped: Boot / outputs zero / Recovery=1

    Stopped --> Stopped: Plant clear + valid reset
    Stopped --> Ready: New start + permissives

    Ready --> Classification: Entry rising edge
    Classification --> Positioning: Valid presence + type capture
    Positioning --> Confirmation: Expected position confirmed
    Confirmation --> Release: Correct exit / count once
    Release --> Return: Plant empty + sensors clear
    Return --> Ready: Home position confirmed

    Ready --> Stopped: Normal stop
    Classification --> Stopped: Normal stop / product retained

    Classification --> Fault: Classification timeout
    Positioning --> Fault: Actuator timeout
    Confirmation --> Fault: Wrong exit / timeout / invalid position
    Ready --> Fault: Simulated emergency / heartbeat / sequence

    Fault --> Stopped: Cause resolved + plant clear + reset
```

All operational states are subject to stop, simulated emergency, and heartbeat conditions.

Some transitions are omitted from the diagram for readability.

See [Architecture and Design](docs/design.md) for the complete transition table, output behavior, alarm codes, and engineering decisions.

### State Management Principles

The controller follows these operational principles:

- Startup does not authorize automatic movement.
- A valid reset does not replace a start command.
- Product processing requires valid operational permissives.
- Faults remove process outputs.
- Normal stops remove process outputs.
- An interrupted product may remain in the virtual plant.
- Recovery requires explicit resolution of the documented conditions.
- A new start command is required before resuming operation.

---

## Virtual Plant Simulation

The Python simulator represents the physical behavior of the conveyor system.

### Simulated Components

| Component | Responsibility |
| --- | --- |
| Conveyor | Product movement along the virtual process path. |
| Entry sensor | Detect product arrival. |
| Classification sensor | Detect product presence at the classification position. |
| Type signal | Represent Type A or Type B classification. |
| Diverter | Route products according to physical actuator position. |
| Home sensor | Confirm actuator home position. |
| Position B sensor | Confirm actuator position B. |
| Exit A sensor | Confirm passage through destination A. |
| Exit B sensor | Confirm passage through destination B. |
| Heartbeat | Represent simulator communication availability. |
| Product queue | Maintain pending virtual product insertion requests. |

### Physical Model

```mermaid
flowchart LR
    ENTRY["Entry"]
    CLASS["Classification: 0.9 m"]
    DIV["Diverter: 1.65 m"]
    A["Exit A: 2.2 m"]
    B["Exit B: 2.2 m"]

    ENTRY --> CLASS --> DIV
    DIV --> A
    DIV --> B
```

The configured conveyor velocity is 0.5 m/s.

The virtual diverter has a configured movement delay of 250 ms.

### Simulation Independence

The simulator does not reproduce the PLC decision-making logic.

It determines product movement from:

- Motor output.
- Physical position.
- Virtual geometry.
- Diverter output and position.
- Simulated fault conditions.

The product type alone does not determine the route inside the physical plant model.

This separation allows the controller to be evaluated against simulated physical feedback rather than a duplicate implementation of its own decisions.

### Simulation Boundaries

The physical model currently does not establish:

- Mechanical inertia.
- Product slipping.
- Multiple simultaneously active products.
- Deterministic industrial network behavior.
- Physical sensor calibration.
- Validated actuator dynamics.

The product queue and active physical plant state are maintained in process memory.

They are not retained when the simulator process terminates.

---

## Industrial Communication

The laboratory uses Modbus TCP to exchange process information between the PLC, Python simulator, and FUXA.

### Communication Endpoints

| Client | Endpoint | Purpose |
| --- | --- | --- |
| Host Python simulator | `127.0.0.1:1502` | Access the PLC Modbus service. |
| Host integration tests | `127.0.0.1:1502` | Verify actual PLC behavior. |
| Containerized simulator | `openplc:502` | Internal industrial communication. |
| Containerized FUXA | `openplc:502` | HMI communication with the PLC. |
| Operator browser | `http://127.0.0.1:1881` | Local FUXA interface. |

Containers communicate through the internal Compose network using service DNS names.

Do not use `localhost` inside the FUXA or simulator container to reference the OpenPLC service.

### Modbus Function Codes

| Function Code | Operation | Application |
| --- | --- | --- |
| FC1 | Read Coils | Read PLC motor and diverter outputs. |
| FC3 | Read Holding Registers | Read states, counters, alarms, and readiness. |
| FC16 | Write Multiple Registers | Write sensor signals, heartbeat, commands, and simulation requests. |

### Communication Architecture

```mermaid
sequenceDiagram
    participant H as FUXA HMI
    participant P as OpenPLC
    participant S as Python Plant

    S->>P: FC16 - Sensors and heartbeat
    H->>P: FC16 - Operator commands
    P->>P: Execute LD and ST
    S->>P: FC1 - Read outputs
    P-->>S: Motor and diverter
    S->>P: FC3 - Read Ready
    P-->>S: Process readiness
    H->>P: FC3 - Read process status
    P-->>H: States, alarms and counters
```

The diagram represents the logical exchange of information rather than a synchronized network timing guarantee.

### Command Consumption

Operator commands remain asserted until consumed and cleared by the designated component.

This avoids depending on a short button pulse relative to the polling interval.

Rejected commands are also consumed.

Repeated clicks before command consumption may be interpreted as a single request.

Wait for command consumption before repeating an operator action.

---

## I/O Mapping

The complete I/O mapping is maintained in:

[`config/io.csv`](config/io.csv)

The mapping documents:

- Tag name.
- Data type.
- Direction.
- Signal origin.
- IEC address.
- Client index.
- Initial value.
- Description.

### Sensor and Plant Inputs

| Tags | IEC Address | Zero-Based Modbus Index | Writer |
| --- | --- | --- | --- |
| Entry, ClassPresence, TypeB | MW0–2 | Holding 1024–1026 | Python |
| ExitA, ExitB | MW3–4 | Holding 1027–1028 | Python |
| AtB, AtHome | MW5–6 | Holding 1029–1030 | Python |
| EStopSim, Empty, Heartbeat | MW7–9 | Holding 1031–1033 | Python |

### Operator Commands

| Tags | IEC Address | Zero-Based Modbus Index | Consumer |
| --- | --- | --- | --- |
| StartCmd, StopCmd, ResetCmd | MW16–18 | Holding 1040–1042 | PLC |
| InsertA, InsertB | MW20–21 | Holding 1044–1045 | Python |
| JamClass, JamExit, ActuatorFail | MW22–24 | Holding 1046–1048 | Python |
| EStopRequest, WrongExit, HoldExit | MW25–27 | Holding 1049–1051 | Python |
| ClearPlant | MW28 | Holding 1052 | Python |

### Process Status and Counters

| Tags | IEC Address | Zero-Based Modbus Index | Writer |
| --- | --- | --- | --- |
| Line, PieceStep, Alarm | MW32–34 | Holding 1056–1058 | PLC |
| CountA, CountB, Total | MW35–37 | Holding 1059–1061 | PLC |
| Ready, Destination, HeartbeatEcho | MW38–40 | Holding 1062–1064 | PLC |
| ScanCounter, Recovery | MW41–42 | Holding 1065–1066 | PLC |
| MotorStatus, DiverterStatus, PermitStatus | MW43–45 | Holding 1067–1069 | PLC |
| HeartbeatStatus | MW46 | Holding 1070 | PLC |

### Physical Output Representation

| Tag | IEC Address | Modbus Address | Authority |
| --- | --- | --- | --- |
| Motor | QX0.0 | Coil 0 | Final Ladder logic |
| Diverter | QX0.1 | Coil 1 | Final Ladder logic |

### Register Data Types

Holding registers use unsigned 16-bit integer values.

The two physical output representations use BOOL coils.

Registers initialize to zero in the PLC, with documented startup exceptions and subsequent plant updates.

`Recovery` is set to 1 during startup.

`AtHome` and `Empty` become 1 after the initial update from an empty virtual plant.

### Addressing Considerations

The Python client uses zero-based Modbus addressing.

FUXA 1.2.9 uses a driver-specific one-based representation.

For example:

```text
Python holding register: 1024

FUXA:
memaddress = 400000
address = 1025
```

This addressing difference was observed and validated through the actual HMI.

The initial communication evidence is available at:

[`evidence/modbus-probe.json`](evidence/modbus-probe.json)

The documented probe verified that writes of 0/1/0 to MW0 were reflected as 0/1/0 at QX0.0 in the actual runtime.

---

## HMI and Supervision

FUXA provides the operator-facing interface for the virtual conveyor system.

### Operator Capabilities

| Capability | Purpose |
| --- | --- |
| Start | Request process operation. |
| Stop | Request normal process interruption. |
| Reset | Request controlled recovery. |
| Insert A | Queue a Type A product. |
| Insert B | Queue a Type B product. |
| Plant clearance | Remove retained virtual products and clear the queue. |
| Fault activation | Introduce documented synthetic fault conditions. |
| Fault release | Remove selected synthetic fault conditions. |
| Simulated emergency | Demonstrate interruption and recovery behavior. |
| Status monitoring | Observe process and communication conditions. |
| Production counters | Review confirmed product counts. |

### HMI Design Principles

The HMI is a supervisory interface, not the primary process controller.

The interface:

- Reads actual PLC process information.
- Issues explicit operator commands.
- Displays process states and alarms.
- Provides documented simulation requests.
- Does not directly write motor or diverter outputs.
- Does not directly modify production counters.

### Native HMI Project

The versioned FUXA project is available at:

[`hmi/conveyor.fuxap`](hmi/conveyor.fuxap)

It contains the documented Modbus tags, process overview, dynamic widgets, and button events.

### Automated Restoration

```bash
python scripts/import_hmi.py
```

This command restores the project through the local FUXA API.

It replaces the current FUXA project associated with the laboratory.

### Manual Restoration

Within FUXA:

```text
Editor → Open Project
```

Select:

```text
hmi/conveyor.fuxap
```

### HMI Generation

```bash
python scripts/build_hmi.py
```

This command regenerates the exportable HMI project.

### HMI Persistence

FUXA project modifications are maintained in the `fuxa-data` Docker volume.

Export local modifications before reimporting the versioned project if those modifications must be preserved.

---

## Fault Detection and Recovery

Industrial automation systems require explicit handling of abnormal process conditions.

The laboratory implements fault supervision using process signals, timers, communication monitoring, and sequential control logic.

### Fault Scenario Catalog

| Scenario | Detection Objective |
| --- | --- |
| Classification jam | Detect missing classification confirmation. |
| Exit jam | Detect missing expected product exit. |
| Actuator failure | Detect missing actuator position confirmation. |
| Wrong exit | Detect product passage through an unexpected destination. |
| Held exit signal | Evaluate abnormal exit signal behavior. |
| Communication loss | Detect missing simulator heartbeat. |
| Simulated emergency | Demonstrate interruption of virtual operation. |
| Invalid process sequence | Detect documented inconsistent process conditions. |

The complete alarm catalog, including codes 0–11, is maintained in:

[`docs/design.md`](docs/design.md)

Some scenarios are available through the I/O mapping and automated tests rather than dedicated buttons on the main HMI.

### First-Cause Fault Handling

The Structured Text logic preserves first-cause fault information to support investigation of the condition that initiated an abnormal process interruption.

This helps distinguish the initiating condition from subsequent process consequences.

### Communication Supervision

The PLC monitors the heartbeat supplied by the virtual plant.

The configured heartbeat supervision timeout is 1,200 ms.

A communication interruption can remove process outputs and require controlled recovery.

The heartbeat mechanism demonstrates operational communication supervision.

It is not a certified safety communication protocol.

### Recovery Workflow

```mermaid
flowchart TD
    A["Abnormal process condition"]
    B["PLC enters fault state"]
    C["Remove process outputs"]
    D["Inspect alarm and plant status"]
    E["Resolve initiating condition"]
    F{"Plant clear and recovery conditions valid?"}
    G["Remain stopped or faulted"]
    H["Operator requests reset"]
    I["Controller stopped and ready for start"]
    J["Operator issues new start"]
    K["Evaluate permissives"]
    L["Resume authorized operation"]

    A --> B --> C --> D --> E --> F
    F -->|No| G
    G --> D
    F -->|Yes| H --> I --> J --> K --> L
```

### Recovery Principles

The laboratory requires explicit operator participation.

Removing a simulated fault does not automatically authorize movement.

A valid reset does not automatically start the conveyor.

A new start command is required after recovery.

> [!CAUTION]
> The simulated emergency input and operational recovery logic are educational control mechanisms.
>
> They must not be interpreted as a certified emergency-stop circuit, safety PLC, safety relay, or validated machinery safety function.

---

## Demonstration Scenarios

### Scenario Matrix

| Scenario | Expected Behavior |
| --- | --- |
| Initial startup | Outputs disabled and recovery required. |
| Start before valid reset | Operation remains unauthorized. |
| Normal Type A product | Product reaches destination A and is counted once. |
| Normal Type B product | Product reaches destination B and is counted once. |
| A/B/A sequence | Fresh counters reach A=2, B=1, Total=3 after successful processing. |
| Classification jam | Classification timeout, outputs removed, no additional confirmed count. |
| Actuator failure | Missing expected position causes a fault. |
| Wrong destination | Unexpected exit is treated as an abnormal condition. |
| Communication interruption | Heartbeat supervision detects the interruption. |
| Normal stop with retained product | Outputs removed and explicit recovery required before the next cycle. |
| Simulated emergency | Virtual operation interrupted. |
| Fault release without reset | Operation does not automatically resume. |
| Reset without new start | Conveyor remains stopped. |
| Valid recovery and new start | Authorized operation can resume. |

Expected behavior must be distinguished from executed validation results.

See [Validation Evidence](evidence/validation.md).

### Three-Minute Portfolio Demonstration

#### 0:00–0:40 — Normal Operation

1. Present the system architecture.
2. Identify the PLC and plant communication indicators.
3. Demonstrate the startup recovery requirement.
4. Reset and start the controller.
5. Insert products A, B, and A.
6. Observe movement, diverter positioning, exit confirmation, and return.

Expected counters in a freshly started runtime:

```text
CountA = 2
CountB = 1
Total  = 3
```

#### 0:40–1:20 — Fault Detection

1. Activate the classification jam scenario.
2. Insert a Type A product.
3. Wait for the configured classification supervision interval.
4. Inspect the alarm and process outputs.
5. Verify that the unconfirmed product does not increase production counts.

#### 1:20–2:00 — Controlled Recovery

1. Release the classification jam.
2. Remove the retained product and clear the queue.
3. Request a reset.
4. Confirm that the motor remains stopped.
5. Issue a new start command.
6. Insert a Type B product and observe normal processing.

#### 2:00–2:40 — Simulated Emergency

1. Insert a Type A product.
2. Activate the explicitly simulated emergency input during movement.
3. Observe the interrupted process.
4. Release the simulated emergency condition.
5. Demonstrate the recovery restriction while a product remains.
6. Clear the plant, reset, and issue a new start.

Explain that this is not a certified industrial safety implementation.

#### 2:40–3:00 — Engineering Evidence

Present:

- PLC Ladder Diagram and Structured Text.
- Virtual plant implementation.
- Modbus communication.
- Automated integration tests.
- HMI verification.
- Validation evidence.

Optionally stop the simulator to demonstrate communication supervision.

---

## Repository Structure

The following simplified structure contains files and directories referenced by the project documentation.

It is not an exhaustive filesystem listing.

```text
plc-conveyor-automation/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── config/
│   ├── io.csv
│   ├── timing.json
│   └── versions.json
│
├── docs/
│   └── design.md
│
├── evidence/
│   ├── hmi-aba.png
│   ├── modbus-probe.json
│   └── validation.md
│
├── hmi/
│   └── conveyor.fuxap
│
├── plc/
│   ├── generated/
│   │   └── conveyor.st
│   ├── probe.st
│   ├── project.xml
│   └── sequence.st.in
│
├── scripts/
│   ├── bootstrap.py
│   ├── build_hmi.py
│   ├── build_plc.py
│   ├── import_hmi.py
│   ├── probe.py
│   └── wait_plc.py
│
├── simulator/
│   └── run.py
│
├── requirements.txt
├── NOTICE
└── README.md
```

### Directory Responsibilities

| Directory | Responsibility |
| --- | --- |
| `.github/workflows/` | Automated verification configuration. |
| `config/` | I/O mapping, timing, and version information. |
| `docs/` | Engineering design and technical decisions. |
| `evidence/` | Executed validation artifacts and screenshots. |
| `hmi/` | Versioned FUXA supervisory project. |
| `plc/` | IEC control logic and PLC project sources. |
| `plc/generated/` | Generated and reviewable PLC program. |
| `scripts/` | Bootstrap, generation, restoration, and verification utilities. |
| `simulator/` | Virtual physical plant implementation. |

---

## Security and Safety Boundaries

The laboratory is designed for local, isolated educational operation.

### Security-Oriented Design

| Control | Purpose |
| --- | --- |
| Localhost service publication | Reduce unintended external network exposure. |
| Internal Compose communication | Keep container communication within the local infrastructure. |
| PLC-controlled outputs | Preserve separation between operator commands and process authority. |
| Explicit command consumption | Provide documented command handling semantics. |
| Pinned container images | Improve environment reproducibility. |
| Pinned runtime revisions | Improve source and build reproducibility. |
| Empty hardware layer | Avoid direct physical equipment interaction. |
| No privileged execution requirement | Avoid unnecessary container privileges. |
| No GPIO or USB requirement | Maintain hardware-independent operation. |

### Published Services

| Endpoint | Purpose |
| --- | --- |
| `127.0.0.1:1502` | Local PLC Modbus TCP access. |
| `127.0.0.1:1881` | Local FUXA interface and API. |

The OpenPLC administrative interface is not exposed by the automated runtime configuration.

### Communication Security Limitations

The current laboratory does not establish:

- Industrial-grade authentication.
- Encrypted Modbus communication.
- Production network segmentation.
- Industrial firewall enforcement.
- Certified industrial access control.

Localhost publication reduces network exposure but does not establish protection against every local process or user.

Do not publish the laboratory services to untrusted networks.

### Functional Safety Boundary

The project demonstrates operational permissives, fault detection, simulated emergency interruption, and controlled recovery.

It does not implement or establish:

- Certified emergency-stop functionality.
- Safety Integrity Level (SIL).
- Performance Level (PL).
- Safety-rated controller architecture.
- Safety-rated communication.
- Redundant safety circuits.
- Validated machinery risk reduction.

No compliance with IEC 61508, IEC 62061, ISO 13849, ISO 13850, IEC 62443, or NR-12 is claimed.

The use of IEC 61131-3 programming languages does not establish functional safety certification.

---

## Reliability and Operational Integrity

The project applies control and reliability principles appropriate to its virtual laboratory scope.

### Operational Integrity Mechanisms

| Mechanism | Engineering Objective |
| --- | --- |
| PLC as control authority | Avoid conflicting process decision-making. |
| Separate line and product states | Distinguish operating authorization from sequence progress. |
| Operational permissives | Restrict process movement to documented conditions. |
| Final Ladder output logic | Apply final output authorization. |
| Sensor confirmation | Validate physical process progression. |
| Position supervision | Detect missing actuator confirmation. |
| Exit supervision | Prevent unconfirmed production counting. |
| First-cause fault handling | Preserve initiating fault context. |
| Heartbeat supervision | Detect missing plant communication. |
| Explicit recovery | Prevent automatic restart after abnormal conditions. |
| Single simulator ownership | Avoid conflicting process input writers. |

### Startup Behavior

The controller starts with:

- Process outputs disabled.
- Recovery required.
- Non-retentive production counters initialized.
- Explicit operator intervention required.

### Data Persistence

| Data | Current Behavior |
| --- | --- |
| PLC production counters | Non-retentive. |
| Active product state | Maintained in simulator process memory. |
| Product queue | Maintained in simulator process memory. |
| HMI modifications | Maintained in the FUXA data volume. |
| Production history | Not implemented. |
| Validation evidence | Maintained as documented project artifacts. |

### Restart Considerations

Restarting the PLC runtime resets non-retentive counters.

Terminating the simulator process removes its in-memory plant and queue state.

Restarting infrastructure must not be treated as authorization to resume industrial operation.

The project does not establish distributed fault tolerance, redundant control, high availability, or production disaster recovery guarantees.

---

## Development and Testing

The project includes automated verification across Python components, PLC generation, actual runtime execution, Modbus communication, and HMI interaction.

### Static Analysis

Linux/macOS:

```bash
.venv/bin/python -m ruff check . --exclude vendor
```

Windows:

```powershell
.\.venv\Scripts\python.exe -m ruff check . --exclude vendor
```

### Unit Tests

Linux/macOS:

```bash
.venv/bin/python -m pytest -q -m 'not integration'
```

Windows:

```powershell
.\.venv\Scripts\python.exe -m pytest -q -m 'not integration'
```

### PLC Integration Tests

Stop the simulator to establish exclusive control of the virtual plant inputs.

```bash
docker compose --profile demo stop simulator

docker compose up -d --build openplc
```

Wait for the PLC runtime:

```bash
.venv/bin/python -m scripts.wait_plc
```

Run the integration verification:

```bash
RUN_OPENPLC_TESTS=1 .venv/bin/python -m pytest -q --junitxml=build/openplc.xml
```

On Windows PowerShell:

```powershell
$env:RUN_OPENPLC_TESTS='1'

.\.venv\Scripts\python.exe -m pytest -q --junitxml=build/openplc.xml
```

The integration tests operate against the actual OpenPLC runtime.

They use condition-based waiting with timeouts rather than relying exclusively on fixed delays.

> [!WARNING]
> Integration tests modify the laboratory state and require exclusive ownership of the simulated process inputs.
>
> Do not run them during manual operation.

### HMI End-to-End Testing

Node.js 24 is required for browser automation.

Start the complete laboratory:

```bash
docker compose --profile demo up -d --build
```

Restore the HMI:

```bash
.venv/bin/python scripts/import_hmi.py
```

Install test dependencies:

```bash
npm ci
```

Install Chromium:

```bash
npx playwright install chromium
```

Execute HMI tests:

```bash
npm run test:hmi
```

Execute communication recovery tests:

```bash
npm run test:hmi-comms
```

The communication test interrupts and restores services belonging to this laboratory.

On the Ubuntu CI runner, browser installation uses:

```bash
npx playwright install --with-deps chromium
```

### Isolated Modbus Communication Probe

The communication probe requires the isolated probe program rather than the normal conveyor sequencer.

Windows PowerShell:

```powershell
docker compose --profile demo stop simulator fuxa

$env:PLC_PROGRAM='probe.st'

docker compose up -d --force-recreate openplc

.\.venv\Scripts\python.exe -m scripts.wait_plc --probe

.\.venv\Scripts\python.exe scripts/probe.py

Remove-Item Env:PLC_PROGRAM

docker compose --profile demo up -d --force-recreate
```

The `--probe` option waits for Modbus communication without requiring the complete conveyor state and ScanCounter mapping.

The probe script must be used with:

[`plc/probe.st`](plc/probe.st)

Do not use the isolated probe against the normal conveyor control program.

### Verification Strategy

| Verification Category | Objective |
| --- | --- |
| Static analysis | Maintain Python source code quality. |
| Unit testing | Verify isolated application behavior. |
| PLC generation | Verify generated IEC project structure. |
| PLC compilation | Verify compilation through official runtime components. |
| Modbus probe | Verify communication and address mapping. |
| Integration testing | Verify behavior against the actual PLC runtime. |
| Normal operation | Verify expected sorting and counting behavior. |
| Fault scenarios | Verify documented abnormal process behavior. |
| Recovery scenarios | Verify explicit reset and restart requirements. |
| Browser E2E | Verify operator interaction through FUXA. |
| Communication recovery | Verify documented service interruption and restoration behavior. |

### Acceptance Criteria

The following criteria represent important engineering verification objectives.

Their completion must be supported by executed evidence.

- [ ] The documented startup procedure completes in the target environment.
- [ ] The PLC project generates and compiles successfully.
- [ ] Ladder Diagram and Structured Text execute in the actual runtime.
- [ ] Modbus communication uses the documented address mapping.
- [ ] The controller starts with outputs disabled.
- [ ] Valid operational permissives are required.
- [ ] Type A products reach the expected destination.
- [ ] Type B products reach the expected destination.
- [ ] Products are counted only after valid exit confirmation.
- [ ] Fault scenarios produce the documented process behavior.
- [ ] Communication interruption is detected.
- [ ] Recovery requires explicit operator intervention.
- [ ] Reset does not automatically authorize movement.
- [ ] HMI commands do not directly modify PLC-controlled outputs.
- [ ] Browser-based verification completes successfully.

This list defines acceptance objectives rather than the current pass/fail status.

See [Validation Evidence](evidence/validation.md) for observed results.

---

## Continuous Integration

The repository defines a GitHub Actions workflow for automated engineering verification.

[View CI Workflow](.github/workflows/ci.yml)

### Configured CI Environment

| Component | Configuration |
| --- | --- |
| Runner | Ubuntu 24.04 |
| Python matrix | 3.9 and 3.12 |
| PLC verification | Official generation and compilation components |
| Browser testing | Chromium and Playwright |
| Infrastructure | Docker Compose |

### CI Verification Pipeline

```mermaid
flowchart TD
    A["Repository changes"]
    B["Python lint and tests"]
    C["PLC project generation"]
    D["OpenPLC build and compilation"]
    E["Actual runtime integration tests"]
    F["FUXA HMI browser tests"]
    G["Communication recovery tests"]
    H["Validation artifacts"]

    A --> B --> C --> D --> E --> F --> G --> H
```

The diagram summarizes verification coverage and does not necessarily represent the exact job dependency structure.

### Validation Artifacts

The configured workflow publishes documented verification artifacts, including:

- JUnit test reports.
- Runtime logs.
- Screenshots.

> [!NOTE]
> A configured CI workflow is not proof of a successful remote execution.
>
> Actual GitHub Actions results and outstanding verification must be reviewed through the workflow and validation report.

---

## Performance and Validation

The project distinguishes configured process parameters from measured engineering performance.

### Configured Operating Parameters

| Metric | Configuration |
| --- | --- |
| PLC task period | 20 ms |
| Plant polling interval | 50 ms |
| Conveyor velocity | 0.5 m/s |
| Actuator movement delay | 250 ms |
| Heartbeat supervision timeout | 1,200 ms |
| Active product capacity | One product |

These values do not establish maximum throughput, measured scan-time jitter, deterministic communication, or guaranteed response latency.

### Benchmarking Objectives

The following measurements are proposed for future controlled validation.

| Metric | Measurement Objective |
| --- | --- |
| PLC cycle duration | Observe actual execution cycle behavior. |
| PLC cycle jitter | Measure variability between execution cycles. |
| Modbus round-trip latency | Evaluate local communication response time. |
| Sensor-to-output latency | Measure control response to simulated inputs. |
| Actuator confirmation time | Observe simulated actuator response. |
| Product cycle time | Measure complete sorting cycle duration. |
| Product throughput | Measure successfully processed products over time. |
| Counting accuracy | Compare confirmed exits with production counters. |
| Fault detection latency | Measure elapsed time before fault indication. |
| Heartbeat detection latency | Observe communication interruption detection. |
| Recovery duration | Measure controlled recovery behavior. |
| CPU utilization | Evaluate runtime processing requirements. |
| Memory utilization | Evaluate laboratory resource consumption. |
| Long-duration stability | Observe behavior during extended controlled execution. |

Future benchmark reports should document:

- Host hardware and operating system.
- Runtime and container versions.
- Process configuration.
- Workload and scenario definitions.
- Measurement methodology.
- Test duration.
- Observed results.
- Variability and limitations.

Existing executed results are documented in:

[`evidence/validation.md`](evidence/validation.md)

No unmeasured performance values are presented as established results.

---

## Engineering Decisions

The project prioritizes reproducibility, separation of responsibilities, explicit control authority, and evidence-based verification.

### Design Principles

| Principle | Architectural Application |
| --- | --- |
| Single control authority | OpenPLC owns process state, outputs, and counting. |
| Separation of concerns | PLC, physical plant, and HMI have distinct responsibilities. |
| Feedback-based control | Process progression depends on simulated sensor confirmation. |
| Explicit sequencing | Product processing follows documented states. |
| Controlled recovery | Abnormal conditions require explicit resolution and restart. |
| Centralized configuration | Timing and I/O definitions are maintained in configuration files. |
| Reproducibility | Runtime components and images are pinned. |
| Hardware independence | No physical industrial equipment is required. |
| Evidence-based validation | Tests and observed results are distinguished from planned work. |

### OpenPLC Runtime Selection

OpenPLC v3 was selected because the documented project generation, combined LD/ST execution, compilation, and integration behavior were reproduced with this runtime.

OpenPLC v3 is end-of-life (EOL).

Its inclusion represents a laboratory-specific engineering decision rather than a recommendation for production industrial deployment.

A future runtime migration requires complete integration revalidation.

### Architectural Trade-offs

| Decision | Benefit | Limitation |
| --- | --- | --- |
| OpenPLC v3 | Reproduced LD/ST execution and compilation. | End-of-life runtime. |
| Python virtual plant | Accessible physical process experimentation. | Simplified mechanical behavior. |
| Single active product | Simpler sequence verification. | Limited process concurrency. |
| Modbus TCP | Accessible industrial protocol integration. | No established transport encryption or authentication. |
| FUXA | Interactive supervisory interface. | Laboratory-specific security and deployment boundaries. |
| Non-retentive counters | Predictable fresh-runtime initialization. | Production counts are lost after PLC restart. |
| In-memory plant state | Simple simulation lifecycle. | No process-state restoration after termination. |
| Docker Compose | Reproducible local infrastructure. | No production high-availability architecture. |
| Pinned versions | Repeatable build configuration. | Updates require compatibility verification. |

### Version Management

The documented FUXA and Python container images are pinned by digest.

OpenPLC runtime and editor sources are pinned by revision.

Version information is maintained in:

[`config/versions.json`](config/versions.json)

Dependency and runtime updates require repeated generation, compilation, communication, integration, and HMI verification.

---

## Known Limitations

PLC Conveyor Automation is a virtual educational laboratory.

Its current limitations include:

- One active product at a time.
- Product queue maintained in process memory.
- No physical industrial equipment.
- No physical sensor calibration.
- No validated mechanical inertia or slipping model.
- No deterministic industrial network guarantees.
- No production-grade authentication.
- No certified industrial safety architecture.
- No validated functional safety mechanisms.
- No production history database.
- Non-retentive UINT production counters.
- Maximum representable counter value of 65,535.
- No persistent virtual plant state.
- No production-scale throughput validation.
- No high-availability infrastructure.
- OpenPLC v3 end-of-life status.
- WrongExit and HoldExit scenarios are not exposed as additional buttons on the main HMI.
- Windows execution and graphical editor import were not performed in the referenced validation session.

The project must not be used as a replacement for validated industrial automation or machinery safety systems.

---

## Roadmap

Future development prioritizes control engineering, simulation fidelity, communication reliability, reproducibility, and measurable system behavior.

The following items represent planned or proposed work, not completed functionality.

### Phase 1 — Engineering Validation

- [ ] Validate startup in additional clean environments.
- [ ] Execute and document Windows 11 validation.
- [ ] Validate graphical OpenPLC Editor import on Windows.
- [ ] Record remote CI execution evidence.
- [ ] Expand automated acceptance verification.
- [ ] Establish repeatable performance measurements.
- [ ] Measure PLC execution timing and communication latency.

### Phase 2 — PLC Runtime Modernization

- [ ] Evaluate migration to OpenPLC v4.
- [ ] Validate IEC project compatibility.
- [ ] Revalidate Ladder Diagram execution.
- [ ] Revalidate Structured Text execution.
- [ ] Revalidate Modbus address mapping.
- [ ] Repeat all process and recovery scenarios.
- [ ] Document runtime migration decisions.

### Phase 3 — Advanced Conveyor Control

- [ ] Support multiple simultaneously active products.
- [ ] Introduce product identification and tracking.
- [ ] Expand product classification categories.
- [ ] Introduce configurable production recipes.
- [ ] Evaluate additional sorting destinations.
- [ ] Expand sequence and interlock verification.
- [ ] Evaluate conveyor accumulation behavior.

### Phase 4 — Virtual Plant Fidelity

- [ ] Introduce more detailed actuator dynamics.
- [ ] Evaluate conveyor acceleration and deceleration.
- [ ] Model product inertia and slipping.
- [ ] Introduce configurable sensor delays.
- [ ] Evaluate synthetic sensor noise.
- [ ] Expand controlled physical fault scenarios.
- [ ] Document simulation assumptions and model limitations.

### Phase 5 — Production Data and Persistence

- [ ] Introduce retentive production counters.
- [ ] Define counter overflow behavior.
- [ ] Implement production history.
- [ ] Introduce timestamped process events.
- [ ] Evaluate structured alarm history.
- [ ] Implement production data export.
- [ ] Evaluate controlled process-state restoration.

### Phase 6 — HMI and Supervisory Improvements

- [ ] Expand process visualization.
- [ ] Introduce dedicated alarm history views.
- [ ] Add production history visualization.
- [ ] Evaluate operator and maintenance views.
- [ ] Expand documented fault controls.
- [ ] Evaluate role-based access.
- [ ] Improve operational diagnostics.
- [ ] Expand browser-based acceptance tests.

### Phase 7 — Industrial Communication

- [ ] Evaluate authenticated communication boundaries.
- [ ] Expand communication failure scenarios.
- [ ] Measure Modbus communication performance.
- [ ] Evaluate additional industrial protocol integrations.
- [ ] Evaluate OPC UA interoperability.
- [ ] Evaluate MQTT-based telemetry export.
- [ ] Evaluate isolated virtual industrial network segmentation.

### Phase 8 — Industrial Monitoring Integration

- [ ] Evaluate integration with an IIoT monitoring laboratory.
- [ ] Export synthetic production telemetry.
- [ ] Evaluate time-series database integration.
- [ ] Introduce production monitoring dashboards.
- [ ] Evaluate educational OEE calculations.
- [ ] Evaluate synthetic OT security event generation.
- [ ] Evaluate integration with defensive OT security laboratories.

All future integrations must preserve the virtual, educational, and authorized scope of the project.

---

## Engineering Competencies

This project explores practical concepts across multiple engineering disciplines.

| Discipline | Concepts |
| --- | --- |
| Computer Engineering | Integration of software, control, communication, and physical process models. |
| Industrial Automation | Automated conveyor operation and process sequencing. |
| PLC Programming | Ladder Diagram and Structured Text. |
| Control Engineering | Sequential control, permissives, and feedback. |
| Industrial Networks | Modbus TCP and process data exchange. |
| SCADA/HMI | Operator interaction and supervisory visualization. |
| Virtual Commissioning | Integration of actual control logic with a simulated physical process. |
| Systems Engineering | Architectural boundaries and component responsibilities. |
| Physical Modeling | Geometry, movement, actuator behavior, and virtual sensors. |
| Reliability Engineering | Fault detection, heartbeat supervision, and controlled recovery. |
| Industrial Safety Awareness | Distinction between operational control and certified safety functions. |
| Software Engineering | Modular implementation and source management. |
| DevOps | Containerization and automated verification. |
| Quality Engineering | Unit, integration, and browser-based testing. |
| Technical Documentation | I/O mapping, state diagrams, engineering decisions, and validation evidence. |

The project is maintained as an educational engineering portfolio emphasizing practical understanding, reproducibility, and transparent technical validation.

---

## Documentation

| Document | Description |
| --- | --- |
| [Architecture and Design](docs/design.md) | Complete process design, state transitions, alarm definitions, and engineering decisions. |
| [I/O Mapping](config/io.csv) | Process tags, IEC addresses, Modbus indices, and signal ownership. |
| [Timing Configuration](config/timing.json) | Centralized process supervision and timing parameters. |
| [Version Configuration](config/versions.json) | Documented runtime and editor revisions. |
| [PLC Project](plc/project.xml) | Versioned graphical PLC project. |
| [Generated PLC Program](plc/generated/conveyor.st) | Generated IEC program used by the runtime. |
| [FUXA Project](hmi/conveyor.fuxap) | Native supervisory interface project. |
| [Validation Evidence](evidence/validation.md) | Executed verification results and outstanding validation. |
| [Modbus Probe Evidence](evidence/modbus-probe.json) | Initial communication and addressing verification. |
| [HMI Screenshot](evidence/hmi-aba.png) | Screenshot captured from the running laboratory. |
| [CI Workflow](.github/workflows/ci.yml) | Automated verification configuration. |
| [Third-Party Notices](NOTICE) | External software attribution and licensing information. |

### External Technical References

- [OpenPLC Project](https://openplcproject.com/)
- [OpenPLC Editor](https://github.com/thiagoralves/OpenPLC_Editor)
- [FUXA](https://github.com/frangoteam/FUXA)
- [Modbus Organization](https://www.modbus.org/)
- [Python Documentation](https://docs.python.org/3.12/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Pytest Documentation](https://docs.pytest.org/)
- [Playwright Documentation](https://playwright.dev/)

External references provide educational and technical context.

Their inclusion does not imply certification, endorsement, or formal standards compliance.

---

## Contributing

Technical discussions, reproducible issue reports, and engineering improvements are welcome.

Recommended contribution workflow:

1. Review the project architecture and documented limitations.
2. Define the proposed engineering change.
3. Create a focused development branch.
4. Implement the change in the appropriate architectural layer.
5. Preserve PLC, plant, and HMI responsibility boundaries.
6. Update affected configuration and I/O definitions.
7. Regenerate derived PLC or HMI files when necessary.
8. Add or update relevant automated tests.
9. Execute applicable integration verification.
10. Update affected technical documentation.
11. Submit a pull request with a clear technical description.
12. Include reproducible evidence for behavioral or performance claims.

Contributions should preserve the project's local execution model, educational scope, reproducibility, and explicit safety boundaries.

---

## Responsible Use

This repository is intended for educational, authorized, and controlled industrial automation experimentation.

The project must not be connected directly to production industrial equipment or treated as a validated industrial control solution.

Users must not:

- Connect the laboratory directly to unauthorized industrial infrastructure.
- Treat simulated emergency behavior as certified safety functionality.
- Expose unauthenticated laboratory services to untrusted networks.
- Interpret virtual process behavior as validated physical equipment behavior.
- Deploy the current runtime as a production industrial recommendation.
- Bypass applicable machinery safety requirements.
- Present synthetic validation as evidence of physical industrial certification.

Physical industrial deployments require appropriate engineering design, risk assessment, equipment selection, validation, authorization, and applicable regulatory compliance.

---

## Third-Party Software

The laboratory uses external open-source software, including OpenPLC runtime and editor components.

Downloaded third-party components retain their respective licenses and attribution requirements.

See [NOTICE](NOTICE) for documented third-party information.

Third-party licensing must not be interpreted as automatically establishing the license of every original file in this repository.

---

<div align="center">

### PLC Conveyor Automation

**Computer Engineering · Industrial Automation · PLC Programming · Control Systems · Industrial Communication · Virtual Commissioning**

An educational engineering laboratory focused on reproducible industrial control, virtual physical processes, operational integrity, and evidence-based validation.

</div>

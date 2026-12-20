# SafeCross — AI-Powered Smart Crosswalk Pod

### Intelligent. Predictive. Responsive.

*Turning ordinary crosswalks into intelligent, self-powered safety zones.*

**Road Safety Hackathon | Theme 02: Pedestrian Protection**

---

## 1. Theme and Problem Statement

### Theme: Pedestrian Protection

Pedestrian safety remains a significant challenge on Indian roads, particularly in areas characterised by heterogeneous traffic, congestion and inadequate pedestrian infrastructure.

Conventional zebra crossings are passive systems that rely primarily on road markings and voluntary driver compliance. They lack the ability to actively monitor approaching vehicles, respond to pedestrian demand or enforce pedestrian right-of-way.

The major challenges associated with existing pedestrian crossings include:

- Unpredictable traffic movement involving vehicles of different sizes and speeds.
- Poor visibility of zebra crossings during fog, heavy rainfall and nighttime.
- Inadequate enforcement of pedestrian right-of-way.
- Excessive pedestrian waiting times on congested roads.
- Increased vulnerability of children, elderly individuals and persons with disabilities.
- Infrastructure and maintenance requirements associated with conventional signalised intersections.

There is a need for a low-cost, intelligent and self-sufficient pedestrian crossing system that detects, analyses, alerts and responds to changing traffic conditions.

SafeCross addresses this need by transforming conventional pedestrian crossings into active, demand-responsive safety zones.

## 2. Solution Overview

SafeCross is an AI-powered adaptive pedestrian crossing system that integrates real-time traffic sensing, predictive machine learning, intelligent signal scheduling and proposed automated violation enforcement into a compact roadside infrastructure system.

The system consists of two interconnected sensing pods positioned on opposite sides of a pedestrian crossing. These pods continuously monitor traffic density, vehicle speed, movement and arrival patterns.

When a pedestrian requests to cross, the intelligence engine analyses current and predicted traffic conditions to determine a feasible crossing window while accounting for pedestrian waiting time and vehicular traffic flow.

Unlike conventional pedestrian crossings that depend on naturally occurring gaps in traffic or predetermined signal timings, SafeCross aims to create controlled crossing opportunities through adaptive signal scheduling.

### Key Features

| Feature | Description |
|---|---|
| Real-time traffic sensing | Continuous monitoring of vehicle speed, density and movement |
| Dual-pod architecture | Coordinated sensing and communication between roadside pods |
| Predictive traffic intelligence | Forecasting near-future traffic conditions using machine learning |
| Adaptive signal scheduling | Dynamic allocation of pedestrian crossing windows |
| Intelligent request management | Registration, queuing and duplicate suppression of pedestrian requests |
| Maximum waiting-time constraint | Prevention of indefinite pedestrian waiting under normal operating conditions |
| Crossing clearance verification | Verification of pedestrian-zone clearance before releasing vehicular traffic |
| ANPR-based enforcement | Proposed identification of vehicles violating crossing signals |
| FASTag integration | Proposed mechanism for authorized penalty collection |
| Energy independence | Solar-powered, off-grid operation as a design objective |
| Environmental adaptability | Proposed operation under diverse weather and visibility conditions |

### Intended Users and Stakeholders

- Pedestrians using unsignalised and inadequately managed crossings.
- Schoolchildren, elderly individuals and persons with disabilities.
- Traffic police and road safety authorities.
- Municipal corporations and urban planning departments.
- Institutions requiring safer pedestrian infrastructure.

### Innovation and Unique Selling Proposition

SafeCross combines predictive traffic intelligence, demand-driven signal control, distributed sensing and proposed violation enforcement within a single system.

Its distinguishing feature is the ability to create a controlled crossing window instead of requiring pedestrians to wait indefinitely for a naturally occurring gap in traffic.

The compact, potentially low-cost and solar-powered architecture is intended to make the system suitable for locations where conventional signalised infrastructure may not be economically or practically feasible.

## 3. How It Works

### 3.1 System Architecture

The proposed SafeCross architecture consists of four interconnected layers.

#### Sensing Layer

Two ESP32-based sensing pods continuously acquire information regarding approaching vehicles, traffic density, speed and movement.

Ultrasonic sensors and camera-based monitoring provide the inputs required for traffic perception. Pedestrian request buttons allow users to communicate their intention to cross.

#### Intelligence Layer

A Raspberry Pi-based edge-processing unit acts as the central intelligence engine.

Its primary functions include:

- Traffic data acquisition and fusion.
- Vehicle detection and classification.
- Short-term traffic prediction.
- Pedestrian request management.
- Adaptive crossing-window scheduling.

#### Control Layer

The control layer translates scheduling decisions into coordinated vehicle and pedestrian signals.

It includes:

- Red, amber and green vehicle signals.
- Pedestrian wait and cross indicators.
- LCD-based waiting-time and status displays.
- Crossing clearance verification.

#### Enforcement Layer

The proposed enforcement layer uses Automatic Number Plate Recognition (ANPR) to identify potential signal violations and explores integration with authorized FASTag-linked penalty collection infrastructure.

### 3.2 Operational Workflow

#### Step 1 — Sense

Both roadside pods continuously monitor approaching vehicles, traffic density, vehicle speed and arrival patterns.

#### Step 2 — Request

A pedestrian presses the crossing request button. The first press registers the request, while subsequent presses are ignored as duplicates until the active request has been processed.

#### Step 3 — Analyse

The intelligence engine evaluates real-time traffic observations, predicted traffic movement and pedestrian waiting time to determine a feasible crossing window.

#### Step 4 — Interrupt

The system initiates a controlled interruption of vehicular traffic through an amber-to-red signal transition.

The pedestrian crossing signal is activated after the required safety clearance.

Rather than waiting for a gap that may never occur, SafeCross creates a controlled crossing opportunity when necessary.

#### Step 5 — Verify

The system verifies whether the pedestrian crossing zone is clear before releasing vehicular traffic.

Once clearance is established, normal traffic movement resumes and the system returns to continuous monitoring.

### 3.3 Machine Learning Pipeline

The proposed machine learning architecture consists of three primary stages.

#### Traffic Perception — YOLO and OpenCV

The traffic perception module is designed to extract meaningful information from real-time visual inputs.

Its intended functions include:

- Vehicle detection and classification.
- Traffic density estimation.
- Vehicle movement tracking.
- Speed estimation through calibrated observations.

YOLO provides the proposed object detection framework, while OpenCV supports image processing, tracking and traffic parameter extraction.

#### Traffic Prediction — XGBoost and LSTM

The traffic prediction module is intended to forecast near-future traffic conditions using historical and real-time observations.

XGBoost can be used to model relationships between traffic parameters, while Long Short-Term Memory (LSTM) networks can capture temporal dependencies in vehicle arrival patterns.

The proposed prediction outputs include:

- Upcoming traffic density.
- Vehicle arrival patterns.
- Short-term traffic flow variations.
- Potential pedestrian crossing windows.

#### Adaptive Scheduling — Python-Based Optimisation

The scheduling engine evaluates traffic conditions alongside pedestrian demand to determine appropriate signal and crossing durations.

The primary scheduling parameters include:

- Current traffic density.
- Approaching vehicle speed.
- Predicted traffic movement.
- Pedestrian waiting time.
- Required crossing duration.
- Maximum permissible waiting time.

Machine learning supports the scheduling decisions, while safety-critical signal transitions remain subject to deterministic safety constraints.

### 3.4 Intelligent Pedestrian Request Management

The pedestrian request management mechanism follows a structured sequence:

1. The first button press registers a crossing request.
2. Repeated presses are ignored as duplicates.
3. The request enters the intelligent scheduling queue.
4. The scheduling engine identifies the next feasible crossing window.
5. A maximum waiting-time constraint prevents indefinite postponement under normal operating conditions.
6. The request is cleared after the crossing cycle is completed.

This approach aims to balance pedestrian accessibility with efficient vehicular traffic movement.

### 3.5 ANPR and FASTag-Based Enforcement

SafeCross proposes an additional enforcement mechanism to discourage violations of pedestrian crossing signals.

The proposed workflow involves:

- Detection of potential vehicle signal violations.
- Identification of vehicles through Automatic Number Plate Recognition.
- Recording of relevant violation evidence.
- Verification through authorized enforcement infrastructure.
- Exploration of FASTag-linked penalty collection.

Actual financial deductions and enforcement would require regulatory approval, authorized system integration and appropriate data protection measures.

### 3.6 Environmental Adaptability

SafeCross is designed with the diverse environmental conditions of Indian roads in mind.

| Environmental Condition | Proposed Adaptation |
|---|---|
| Fog and smoke | High-visibility amber strobes and radar-assisted detection |
| Heavy rainfall | Weather-responsive signal brightness and wet-road risk alerts |
| Nighttime | Pedestrian-zone illumination and reflective road markers |
| Heat and dust | Sealed IP-rated enclosures and sensor fusion |

These adaptations are intended to improve crossing visibility, sensing reliability and operational resilience under adverse environmental conditions.

## 4. Setup and Implementation

The proposed prototype is based on a scaled pedestrian crossing model integrating distributed sensing, edge intelligence and coordinated signal control.

### 4.1 Hardware Configuration

The hardware architecture consists of:

- Two ESP32-based sensing pods positioned on opposite sides of the crossing.
- HC-SR04 ultrasonic sensors for prototype vehicle detection.
- A Raspberry Pi 3B+ for edge processing and intelligent scheduling.
- A camera module for computer vision-based vehicle detection.
- Pedestrian request buttons.
- Vehicle and pedestrian signal LEDs.
- An LCD display for waiting-time and crossing-status information.
- A proposed solar power subsystem.

### 4.2 Proposed Software Environment

| Domain | Technology |
|---|---|
| Programming | Python |
| Embedded control | ESP32 |
| Edge computing | Raspberry Pi |
| Computer vision | YOLO and OpenCV |
| Machine learning | XGBoost |
| Sequential prediction | LSTM |
| Adaptive scheduling | Python-based optimisation |
| Vehicle identification | ANPR |

### 4.3 Prototype Assembly Procedure

1. Construct a scaled model of a pedestrian crossing.
2. Position the two sensing pods on opposite sides of the crossing.
3. Integrate ultrasonic sensors with the ESP32 microcontrollers using appropriate voltage-level protection.
4. Connect pedestrian request buttons, signal LEDs and display modules.
5. Integrate the camera module with the Raspberry Pi-based processing unit.
6. Establish communication between the sensing pods and the intelligence engine.
7. Integrate traffic perception, prediction and adaptive scheduling modules.
8. Coordinate vehicle and pedestrian signal transitions.
9. Implement crossing clearance verification.
10. Evaluate the integrated system under controlled traffic and pedestrian demand conditions.

### 4.4 Proposed Execution Sequence

The system begins by initialising the sensing pods and intelligence engine.

Traffic observations are continuously collected and processed. Upon receiving a pedestrian crossing request, the scheduling engine evaluates the available traffic information and determines an appropriate crossing window.

The vehicle and pedestrian signals are subsequently coordinated, followed by crossing clearance verification and restoration of normal traffic movement.

The proposed prototype is intended for controlled model-crossing demonstrations before any consideration of public-road deployment.

## 5. Data and Components

### 5.1 Hardware Components

| Component | Function |
|---|---|
| ESP32 × 2 | Distributed sensing, communication and hardware control |
| Raspberry Pi 3B+ | Edge AI processing and intelligent scheduling |
| HC-SR04 ultrasonic sensors | Prototype vehicle detection |
| Camera module | Vehicle detection, classification and tracking |
| Push buttons | Pedestrian crossing request registration |
| LEDs | Vehicle and pedestrian signalling |
| LCD display | Waiting-time and crossing-status information |
| Solar power subsystem | Proposed energy-independent operation |
| Supporting electronic components | Circuit integration and power management |

### 5.2 Estimated Prototype Expenditure

**Estimated total expenditure: INR 5,650**

The estimated expenditure corresponds to the proposed prototype architecture.

The final cost will depend on component selection, power requirements, sensor specifications and mechanical integration. A road-ready installation would additionally require weather-resistant enclosures, industrial-grade sensing equipment, suitable power infrastructure and safety certification.

### 5.3 Traffic Data Requirements

The proposed machine learning and scheduling modules require the following traffic parameters:

| Parameter | Application |
|---|---|
| Timestamp | Temporal traffic analysis |
| Vehicle count | Traffic density estimation |
| Vehicle classification | Heterogeneous traffic analysis |
| Vehicle speed | Traffic movement assessment |
| Vehicle arrival intervals | Short-term traffic forecasting |
| Pedestrian request timestamp | Waiting-time estimation |
| Crossing occupancy | Pedestrian clearance verification |
| Signal status | Signal scheduling and performance evaluation |

Traffic observations may be obtained through controlled prototype experiments, traffic video recordings or simulated traffic scenarios.

These parameters form the basis of the proposed traffic perception, prediction and adaptive scheduling architecture.

## 6. Expected Results, Evaluation and Limitations

### 6.1 Expected Outcomes

SafeCross is designed to achieve the following outcomes:

- Reduced pedestrian exposure to moving traffic.
- Improved accessibility for vulnerable road users.
- Reduced unnecessary pedestrian waiting.
- Demand-responsive traffic interruptions.
- Improved pedestrian crossing visibility.
- Better coordination between pedestrian demand and vehicular traffic flow.
- Improved compliance with pedestrian crossing signals through authorized enforcement.
- Reduced dependence on conventional grid-powered infrastructure.
- Generation of actionable traffic and road safety insights.

### 6.2 Proposed Testing Conditions

| Test Condition | Expected System Behaviour |
|---|---|
| Low traffic density | Prompt allocation of a crossing window after safety clearance |
| Moderate traffic density | Adaptive scheduling based on traffic movement |
| Continuous heavy traffic | Controlled interruption subject to safety constraints |
| Repeated button presses | Suppression of duplicate crossing requests |
| Pedestrian remaining on crossing | Vehicular traffic remains stopped until clearance |
| Nighttime operation | Improved crossing visibility through illumination |
| Adverse weather | Environmental sensing and visibility adaptations |
| Sensor or communication failure | Transition to a defined fail-safe operating condition |
| Vehicle signal violation | Proposed identification and evidence generation |

### 6.3 Performance Evaluation Metrics

The proposed system can be evaluated using the following quantitative parameters:

- Average pedestrian waiting time.
- Maximum pedestrian waiting time.
- Average vehicular delay.
- Vehicle detection precision and recall.
- Traffic prediction mean absolute error.
- Signal response latency.
- Crossing clearance detection accuracy.
- Duplicate request suppression accuracy.
- System power consumption.

These metrics provide a framework for comparing adaptive pedestrian crossing management with conventional crossing approaches.

### 6.4 Technical Limitations and Potential Failure Conditions

- HC-SR04 ultrasonic sensors have limited sensing range and environmental robustness for real-world road deployment.
- Camera-based vehicle detection may be affected by poor lighting, occlusion, fog and heavy rainfall.
- Accurate vehicle speed estimation requires appropriate sensor and camera calibration.
- Traffic prediction performance depends on the availability and quality of representative training data.
- Edge-processing limitations may affect real-time machine learning inference.
- Solar-powered operation depends on energy consumption, battery capacity and environmental conditions.
- Communication failures between sensing pods require deterministic fail-safe mechanisms.
- ANPR performance may be affected by damaged, obscured or poorly illuminated number plates.
- FASTag-linked enforcement requires regulatory approval and authorized infrastructure integration.

### 6.5 Current Development Status

SafeCross currently includes a defined system architecture, proposed circuit and wiring design, ESP32 firmware, Raspberry Pi-based software modules, supporting research documentation and a browser-based animated concept demonstration.

The software architecture incorporates traffic perception, predictive machine learning, adaptive signal scheduling, pedestrian request management and proposed enforcement mechanisms.

The current implementation provides a foundation for prototype development and controlled simulation. Integrated hardware testing, quantitative performance evaluation and real-world deployment validation remain necessary.

The animated demonstration illustrates the intended operational behaviour of the system and does not represent experimentally measured performance.


The expected outcomes and testing scenarios represent design objectives rather than experimentally measured results.

### 6.6 Implementation Roadmap

**Phase 1 — Prototype Development**

Development of a scaled pedestrian crossing model integrating sensing pods, pedestrian requests, signal LEDs, intelligent scheduling and the proposed solar power subsystem.

**Phase 2 — Pilot Deployment**

Evaluation of the system at suitable locations near schools, hospitals and accident-prone road segments in collaboration with relevant local authorities.

**Phase 3 — Large-Scale Deployment**

Expansion towards interconnected pedestrian crossing networks, centralized monitoring dashboards, traffic analytics and authorized enforcement integration.

### 6.7 Safety, Privacy and Regulatory Considerations

The proposed system incorporates the following design considerations:

- Prevention of conflicting vehicle and pedestrian signals.
- Deterministic safety constraints for signal transitions.
- Pedestrian crossing clearance verification.
- Fail-safe behaviour during hardware and communication failures.
- Tamper detection and vandalism protection.
- Encrypted storage and transmission of sensitive information.
- Limited retention of vehicle identification data.
- Regulatory approval before automated enforcement.

Public-road deployment would require extensive engineering validation, safety certification and approval from the relevant authorities.

## 7. Project Documentation, Source Code and Demonstration

### 7.1 Project Presentation

The project presentation provides a comprehensive overview of the problem statement, proposed solution, operational workflow, machine learning architecture, hardware configuration, environmental adaptability and implementation roadmap.

[View SafeCross Project Presentation](./SafeCross_Presentation_pdf.pdf)

### 7.2 Interactive Project Demonstration

A two-minute animated concept demonstration illustrating the proposed operation of SafeCross under heterogeneous Indian traffic conditions.

The demonstration covers:

- Challenges associated with conventional pedestrian crossings.
- Real-time traffic sensing through interconnected roadside pods.
- Intelligent pedestrian request management.
- Predictive traffic intelligence and adaptive signal scheduling.
- Coordinated vehicle and pedestrian signal transitions.
- Pedestrian crossing clearance verification.
- Proposed ANPR and FASTag-based enforcement.
- Hardware architecture and deployment roadmap.

[Launch SafeCross Interactive Demonstration](https://anushreevarma8-cmyk.github.io/SafeCross/SafeCross_Interactive_Demo.html)

### 7.3 Circuit and Wiring Diagram

The proposed circuit architecture integrates dual ESP32 sensing pods, Raspberry Pi-based edge intelligence, ultrasonic sensors, pedestrian request buttons, accessibility buzzers, signal indicators, LCD displays and a solar-powered energy management subsystem.

![SafeCross Circuit and Wiring Diagram](./SafeCross_Circuit_Diagram.jpeg)

*Proposed hardware architecture and electrical interconnections of the SafeCross system.*

### 7.4 Source Code and Firmware

The SafeCross source code is organised into ESP32-based firmware and Raspberry Pi-based traffic intelligence software.

The software architecture includes modules for:

- Embedded sensing and hardware control.
- Inter-pod communication.
- Traffic perception and vehicle detection.
- Machine learning-based traffic prediction.
- Adaptive signal scheduling.
- Pedestrian request management.
- Automatic Number Plate Recognition.
- Proposed FASTag enforcement integration.
- Sensing pod simulation.
- Machine learning model training.

[Access Complete Source Code](./Source_Code/)

[ESP32 Firmware](./Source_Code/esp32_pod/)

[Raspberry Pi Software](./Source_Code/pi/)

[Software Dependencies](./Source_Code/pi/requirements.txt)

### 7.5 Research and Supporting Literature

The research directory contains research papers and technical reference materials supporting the design and development of SafeCross.

The supporting literature focuses on pedestrian safety, intelligent zebra crossing systems, smart traffic management and existing approaches to pedestrian protection.

[Access Research and Supporting Literature](./Research/)

### 7.6 Project Repository

The complete project documentation, source code, firmware, circuit design, research materials and interactive demonstration are accessible through the public GitHub repository.

[SafeCross GitHub Repository](https://github.com/anushreevarma8-cmyk/SafeCross)


## 8. Team

SafeCross is a collaborative interdisciplinary project combining embedded systems, computer vision, machine learning, traffic management and sustainable infrastructure design.

### Team Members

- Anushree Varma
- Mittapally Sadvika
- B Dev Chander
- Divyanshu Shrivastava

### Collective Project Scope

- Road safety problem identification and research.
- Intelligent pedestrian crossing system design.
- Embedded systems and hardware architecture.
- Machine learning and traffic prediction methodology.
- Adaptive signal scheduling.
- Implementation feasibility and cost estimation.
- Environmental adaptability and deployment planning.

## References

- Ministry of Road Transport and Highways (MoRTH), Government of India — Road Accidents in India reports.
- YOLO — Real-time object detection.
- OpenCV — Computer vision and image processing.
- XGBoost — Gradient-boosted machine learning.
- Long Short-Term Memory networks — Sequential data modelling.
- ESP32 technical documentation.
- Raspberry Pi technical documentation.

---

### Every crossing should be safe.

**SafeCross — Safer crossings. Smarter traffic. More resilient streets.**

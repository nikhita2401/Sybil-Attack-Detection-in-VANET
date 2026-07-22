# 🚗 Sybil Attack Detection in VANET using SUMO and Python

## 📌 Overview

This project demonstrates the detection of **Sybil attacks** in a Vehicular Ad Hoc Network (VANET) using **SUMO**, **TraCI**, and **Python**. A simulated roadside security layer monitors vehicle communication and identifies malicious nodes that create multiple fake identities to disrupt network operations.

The project provides a lightweight framework for understanding how Sybil attacks affect VANET communication and how abnormal behavior can be detected using simulation data.

---

## 🎯 Problem Statement

A Sybil attack occurs when a malicious vehicle assumes multiple fake identities to influence routing decisions, traffic information, or safety messages. Such attacks reduce trust within intelligent transportation systems and can cause incorrect decisions by nearby vehicles.

This project simulates both normal and malicious vehicles and demonstrates how suspicious behavior can be detected through communication analysis.

---

## ✨ Features

- VANET simulation using SUMO
- Vehicle communication through TraCI
- Simulation of normal and Sybil vehicles
- Message logging for analysis
- Detection of suspicious vehicle behavior
- Visualization of detection results
- Generation of detection reports

---

## 🏗️ Technologies Used

- Python
- SUMO (Simulation of Urban Mobility)
- TraCI API
- XML
- CSV
- Git & GitHub

---

## 📂 Project Structure

```
Sybil-Attack-Detection-in-VANET
│
├── data/
│   └── messages_log.csv
│
├── docs/
│   ├── architecture.png
│   ├── attack.png
│   ├── detection.png
│   └── report.html
│
├── images/
│   ├── behaviour.png
│   ├── displacement_graph.png
│   ├── flow.png
│   ├── parameter_contribution.png
│   └── score_distribution.png
│
├── reports/
│   └── cloud_alerts.txt
│
├── simulation/
│   └── sumo.png
│
├── src/
│   ├── receiver.py
│   ├── send_attack.py
│   └── send_normal.py
│
├── sumo/
│   ├── config.sumocfg
│   ├── map.net.xml
│   ├── routes.rou.xml
│   └── trips.trips.xml
│
├── requirements.txt
└── README.md
```

---

## 🚀 Installation

Clone the repository

```bash
git clone https://github.com/nikhita2401/Sybil-Attack-Detection-in-VANET.git
```

Move into the project directory

```bash
cd Sybil-Attack-Detection-in-VANET
```

Install the required packages

```bash
pip install -r requirements.txt
```

---

## ▶️ Running the Project

Start the SUMO simulation.

Run the sender script for normal vehicles.

```bash
python src/send_normal.py
```

Run the sender script for attack simulation.

```bash
python src/send_attack.py
```

Run the receiver to monitor incoming messages.

```bash
python src/receiver.py
```

---

## 📊 Simulation Results

The project produces:

- Vehicle communication logs
- Detection reports
- Behavior analysis
- Confidence score distribution
- Vehicle trajectory analysis
- Feature contribution graphs

---

## 📸 Screenshots

### System Architecture

![](docs/architecture.png)

---

### Attack Workflow

![](docs/attack.png)

---

### Detection Dashboard

![](docs/detection.png)

---

### SUMO Simulation

![](simulation/sumo.png)

---

### Vehicle Behaviour Analysis

![](images/behaviour.png)

---

### Confidence Score Distribution

![](images/score_distribution.png)

---

### Vehicle Displacement Analysis

![](images/displacement_graph.png)

---

## 🔮 Future Enhancements

- Machine Learning based Sybil detection
- Real-time dashboard for monitoring
- Docker deployment
- Integration with real VANET hardware
- Edge computing based deployment
- Enhanced attack classification

---

## 📜 License

This project is licensed under the MIT License.

---

## 👤 Author

**Kankipati Nikhita**

GitHub: https://github.com/nikhita2401

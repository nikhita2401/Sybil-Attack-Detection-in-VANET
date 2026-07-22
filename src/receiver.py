import socket
import json
import math
import os
import webbrowser
import csv
from collections import defaultdict, deque
from datetime import datetime

HOST = "192.168.10.12"
PORT = 5006

# 🔥 Broadcast config
BROADCAST_IP = "255.255.255.255"
BROADCAST_PORT = 6000

server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server.bind((HOST, PORT))

# 🔥 Broadcast socket
broadcast_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
broadcast_socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

print(" MEC Server started ")

# -------- DATA --------
mac_map = defaultdict(set)
ip_map = defaultdict(set)

vehicle_data = {}
prev_pos = {}
gps_flags = {}

seq_window = defaultdict(lambda: deque(maxlen=5))

alert_done = False
start_time = None

# -------- FILES --------
HTML_FILE = "report.html"
CSV_FILE = "messages_log.csv"

csv_file = open(CSV_FILE, "w", newline="", encoding="utf-8")
csv_writer = csv.writer(csv_file)
csv_writer.writerow(["time","vehicle_id","ip","mac","seq","x","y"])

# -------- FUNCTIONS --------
def dist_pos(p1, p2):
    return math.sqrt((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2)

def create_html(attacker, sybil_nodes, detection_time, confidence, reasons):

    content = ""
    for v in sybil_nodes:
        content += f"""
        <h3>Fake Node: {v}</h3>
        <p><b>Confidence:</b> {confidence[v]}</p>
        <ul>
        {''.join(f"<li>{r}</li>" for r in reasons[v])}
        </ul>
        """

    html = f"""
    <html>
    <body style="font-family:Arial; padding:20px;">
        <h1 style="color:red; text-align:center;">Sybil Attack Detected</h1>
        <h2>Source: {attacker}</h2>
        <h3>Detection Time: {detection_time}</h3>
        <hr>
        {content}
    </body>
    </html>
    """

    with open(HTML_FILE, "w") as f:
        f.write(html)

    webbrowser.open("file:///" + os.path.abspath(HTML_FILE).replace("\\","/"))

# 🔥 Broadcast function
def broadcast_alert(attacker, sybil_nodes, detection_time):

    alert_msg = {
        "type": "SYBIL_ALERT",
        "attacker": attacker,
        "sybil_nodes": sybil_nodes,
        "time": str(detection_time)
    }

    broadcast_socket.sendto(
        json.dumps(alert_msg).encode(),
        (BROADCAST_IP, BROADCAST_PORT)
    )

    print("📡 Alert broadcasted to network")

# -------- MAIN LOOP --------
while True:

    data, _ = server.recvfrom(4096)
    msg = json.loads(data.decode())

    vid = msg["vehicle_id"]
    mac = msg["mac"]
    ip = msg["ip"]
    seq = msg["seq"]
    x = msg["x"]
    y = msg["y"]

    if start_time is None:
        start_time = datetime.now()

    # -------- STORE --------
    vehicle_data[vid] = msg
    mac_map[mac].add(vid)
    ip_map[ip].add(vid)

    csv_writer.writerow([datetime.now(), vid, ip, mac, seq, x, y])

    # -------- GPS DETECTION --------
    curr = (x, y)
    prev = prev_pos.get(vid)

    if prev and dist_pos(prev, curr) > 60:
        gps_flags[vid] = True

    prev_pos[vid] = curr

    # -------- ARQ WINDOW --------
    seq_window[vid].append(seq)

    # -------- WAIT --------
    if (datetime.now() - start_time).seconds < 5:
        continue

    # -------- MAC CLUSTER --------
    candidates = set()
    for m, ids in mac_map.items():
        if len(ids) >= 3:
            candidates.update(ids)

    if len(candidates) < 3:
        continue

    valid_nodes = list(candidates)

    # -------- ARQ DETECTION --------
    seq_count = defaultdict(int)
    for v in valid_nodes:
        for s in seq_window[v]:
            seq_count[s] += 1

    arq_flag = any(count >= 3 for count in seq_count.values())

    # -------- DETECTION --------
    suspicious = []
    confidence = {}
    reasons = {}

    for v in valid_nodes:

        score = 0
        reasons[v] = []

        score += 1
        reasons[v].append("MAC clustering")

        if len(ip_map[vehicle_data[v]["ip"]]) >= 2:
            score += 1
            reasons[v].append("IP duplication")

        if len(valid_nodes) >= 3:
            score += 1
            reasons[v].append("Spatial similarity")

        if arq_flag:
            score += 1
            reasons[v].append("ARQ duplication")

        if gps_flags.get(v, False):
            score += 1
            reasons[v].append("GPS anomaly")

        if score >= 3:
            suspicious.append(v)
            confidence[v] = f"HIGH ({score}/5 indicators)"

    attacker = next((v for v in suspicious if "sybil" not in v), None)
    sybil_nodes = [v for v in suspicious if "sybil" in v]

    # -------- ALERT --------
    if len(sybil_nodes) >= 2 and attacker and not alert_done:

        alert_done = True
        detection_time = datetime.now() - start_time

        print("\n🔥 SYBIL ATTACK DETECTED")
        print("Source:", attacker)
        print("Fake Nodes:", sybil_nodes)

        for v in sybil_nodes:
            print(v, "→", confidence[v], reasons[v])

        # HTML output
        create_html(attacker, sybil_nodes, detection_time, confidence, reasons)

        # 🔥 BROADCAST ALERT
        broadcast_alert(attacker, sybil_nodes, detection_time)

# Cleanup
csv_file.close()
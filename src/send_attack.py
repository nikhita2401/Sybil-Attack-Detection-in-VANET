import traci
import socket
import json
import random
import time

# ================= CONFIG =================
SUMO_CONFIG = r"E:\sumo_demo\config.sumocfg"
MEC_IP = "127.0.0.1"
MEC_PORT = 5005

ATTACK_START = 40
NOISE = 0.3

# GPS spoof
JUMP_PROB = 0.5
JUMP_MIN = 150
JUMP_MAX = 300

# ❗ REMOVE packet loss for stable detection
PACKET_DROP_PROB = 0

DELAY_MIN = 0.01
DELAY_MAX = 0.05
# ==========================================

traci.start(["sumo-gui", "-c", SUMO_CONFIG])
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

vehicle_mac = {}
vehicle_ip = {}
seq = {}

sybil_ids = []
attack_started = False

# 🔥 shared ARQ sequence
shared_seq = 0

def rand_mac():
    return "02:%02x:%02x:%02x:%02x:%02x" % tuple(random.randint(0,255) for _ in range(5))

def rand_ip():
    return f"192.168.1.{random.randint(2,254)}"

while traci.simulation.getMinExpectedNumber() > 0:

    traci.simulationStep()
    vehicles = traci.vehicle.getIDList()
    t = traci.simulation.getTime()

    # -------- START ATTACK --------
    if "attacker" in vehicles and t >= ATTACK_START and not attack_started:

        route = traci.vehicle.getRoute("attacker")

        mac = rand_mac()
        ip = rand_ip()

        vehicle_mac["attacker"] = mac
        vehicle_ip["attacker"] = ip

        for i in range(3):
            sid = f"sybil_{i}"
            sybil_ids.append(sid)

            traci.vehicle.addFull(
                vehID=sid,
                routeID="",
                typeID="sybil",
                depart="now",
                departLane="best",
                departPos="base"
            )
            traci.vehicle.setRoute(sid, route)

            vehicle_mac[sid] = mac
            vehicle_ip[sid] = ip

        attack_started = True
        print("🔥 Attack Started")

    # -------- SPEED SYNC --------
    if attack_started and "attacker" in vehicles:
        speed = traci.vehicle.getSpeed("attacker")
        for sid in sybil_ids:
            if sid in vehicles:
                traci.vehicle.setSpeed(
                    sid,
                    max(0, speed + random.uniform(-NOISE, NOISE))
                )

    # -------- SEND --------
    for v in vehicles:
        try:
            x, y = traci.vehicle.getPosition(v)
            sp = traci.vehicle.getSpeed(v)

            # GPS spoof
            if v in sybil_ids and random.random() < JUMP_PROB:
                x += random.uniform(JUMP_MIN, JUMP_MAX)
                y += random.uniform(JUMP_MIN, JUMP_MAX)

            if v not in vehicle_mac:
                vehicle_mac[v] = rand_mac()
            if v not in vehicle_ip:
                vehicle_ip[v] = rand_ip()
            if v not in seq:
                seq[v] = 0

            # 🔥 ARQ (perfect sync)
            if v == "attacker" or v in sybil_ids:
                current_seq = shared_seq
            else:
                current_seq = seq[v]
                seq[v] += 1

            msg = {
                "vehicle_id": v,
                "mac": vehicle_mac[v],
                "ip": vehicle_ip[v],
                "seq": current_seq,
                "x": round(x, 2),
                "y": round(y, 2),
                "speed": round(sp, 2),
                "timestamp": time.time()
            }

            time.sleep(random.uniform(DELAY_MIN, DELAY_MAX))
            sock.sendto(json.dumps(msg).encode(), (MEC_IP, MEC_PORT))

        except Exception as e:
            print("Sender Error:", e)

    # 🔥 increment once per timestep
    shared_seq += 1

traci.close()
sock.close()
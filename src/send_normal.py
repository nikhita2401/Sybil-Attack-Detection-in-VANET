import traci
import socket
import json
import random
import time

SUMO_CONFIG = r"E:\sumo_demo\config.sumocfg"
MEC_IP = "127.0.0.1"
MEC_PORT = 5005

PACKET_DROP_PROB = 0.1

traci.start(["sumo-gui", "-c", SUMO_CONFIG])
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

vehicle_mac = {}
vehicle_ip = {}
seq = {}

global_seq = 0
total_sent = 0
total_dropped = 0

def rand_mac():
    return "02:%02x:%02x:%02x:%02x:%02x" % tuple(random.randint(0,255) for _ in range(5))

def rand_ip():
    return f"192.168.1.{random.randint(2,254)}"

print("🚀 Sender started")

while traci.simulation.getMinExpectedNumber() > 0:

    traci.simulationStep()
    vehicles = traci.vehicle.getIDList()

    for v in vehicles:
        try:
            x, y = traci.vehicle.getPosition(v)

            if v not in vehicle_mac:
                vehicle_mac[v] = rand_mac()
            if v not in vehicle_ip:
                vehicle_ip[v] = rand_ip()
            if v not in seq:
                seq[v] = 0

            msg = {
                "vehicle_id": v,
                "mac": vehicle_mac[v],
                "ip": vehicle_ip[v],
                "seq": seq[v],
                "global_seq": global_seq,
                "x": x,
                "y": y
            }

            seq[v] += 1
            global_seq += 1

            # simulate drop
            if random.random() < PACKET_DROP_PROB:
                total_dropped += 1
                continue

            sock.sendto(json.dumps(msg).encode(), (MEC_IP, MEC_PORT))
            total_sent += 1

        except Exception as e:
            print("Sender error:", e)

    time.sleep(0.05)

traci.close()
sock.close()

# -------- FINAL METRICS --------
total_generated = total_sent + total_dropped
pdr = total_sent / max(1, total_generated)

print("\n📊 SENDER METRICS")
print("Total Generated:", total_generated)
print("Sent:", total_sent)
print("Dropped:", total_dropped)
print("PDR:", round(pdr, 3))
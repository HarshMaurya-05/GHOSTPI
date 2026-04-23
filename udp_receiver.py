# udp_receiver.py
import socket
import threading
import time

PORT = 5005

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("", PORT))

last_seq = None
interruptions = []
lock = threading.Lock()

def receiver():
    global last_seq

    while True:
        data, addr = sock.recvfrom(1024)
        seq = int(data.decode())

        with lock:
            if last_seq is not None:
                if seq != last_seq + 1:
                    gap = seq - last_seq - 1

                    interruptions.append({
                        "time": time.strftime("%H:%M:%S"),
                        "lost_packets": gap
                    })

                    print(f"[INTERRUPTION] Lost {gap} packets")

            last_seq = seq

threading.Thread(target=receiver, daemon=True).start()
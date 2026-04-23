# udp_sender.py
import socket
import time

TARGET_IP = "192.168.1.10"   # Receiver IP
PORT = 5005

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

seq = 0

print("Sending packets...")

while True:
    message = str(seq).encode()
    sock.sendto(message, (TARGET_IP, PORT))
    seq += 1
    
    # VERY IMPORTANT: control speed
    time.sleep(0.0001)   # 0.1 ms → 10,000 packets/sec
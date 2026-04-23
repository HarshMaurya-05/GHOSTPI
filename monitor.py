# monitor.py - Reliable network connectivity monitoring
import socket
import time
import subprocess
import platform
import threading

class NetworkMonitor:
    def __init__(self, target_ip="192.168.1.1", interval=0.5, max_logs=200):
        self.target_ip = target_ip
        self.interval = interval
        self.max_logs = max_logs
        
        self.data_log = []
        self.events = []
        self.lock = threading.Lock()
        
        self.total = 0
        self.fail = 0
        self.latencies = []
        
        self.is_down = False
        self.down_start = None
        self.consecutive_fails = 0
        self.consecutive_success = 0
        
        # Require 3 consecutive failures/successes to change state (debouncing)
        self.state_threshold = 3
        
    def _ping_icmp(self):
        """ICMP ping with return code check (more reliable than exception)"""
        param = "-n 1" if platform.system() == "Windows" else "-c 1"
        cmd = f"ping {param} -w 1000 {self.target_ip}" if platform.system() == "Windows" else f"ping {param} -W 1000 {self.target_ip}"
        
        try:
            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                timeout=3
            )
            return result.returncode == 0
        except:
            return False
    
    def _test_connectivity(self):
        """Test actual internet connectivity"""
        try:
            # Try TCP connection to router HTTP port
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex((self.target_ip, 80)) == 0
            sock.close()
            return result
        except:
            return False
    
    def _check_connection(self):
        """Primary ping test with fallback"""
        # Try ICMP ping first
        if self._ping_icmp():
            return True
        # If ICMP fails, try TCP fallback
        return self._test_connectivity()
    
    def ping(self):
        """Main monitoring loop with debouncing"""
        while True:
            start = time.time()
            success = 1 if self._check_connection() else 0
            latency = round((time.time() - start) * 1000, 2)
            now = time.time()
            
            # Debouncing: require multiple consecutive results to change state
            if success == 0:
                self.consecutive_fails += 1
                self.consecutive_success = 0
            else:
                self.consecutive_success += 1
                self.consecutive_fails = 0
            
            # State transition logic with debouncing
            if self.consecutive_fails >= self.state_threshold and not self.is_down:
                self.is_down = True
                self.down_start = now
                print(f"[DOWN] Network connection lost at {time.strftime('%H:%M:%S')}")
            elif self.consecutive_success >= self.state_threshold and self.is_down:
                self.is_down = False
                duration = round((now - self.down_start) * 1000, 2)
                with self.lock:
                    self.events.append({
                        "start": time.strftime("%H:%M:%S", time.localtime(self.down_start)),
                        "end": time.strftime("%H:%M:%S"),
                        "duration": duration,
                        "timestamp": self.down_start
                    })
                print(f"[UP] Network connection restored after {duration}ms")
            
            # Update stats
            self.total += 1
            if success == 0:
                self.fail += 1
            if success == 1 and latency > 0:
                self.latencies.append(latency)
            
            # Log data
            with self.lock:
                self.data_log.append({
                    "time": time.strftime("%H:%M:%S"),
                    "latency": latency,
                    "status": success,
                    "ts": now
                })
                if len(self.data_log) > self.max_logs:
                    self.data_log.pop(0)
            
            time.sleep(self.interval)
    
    def start(self):
        """Start monitoring in background thread"""
        threading.Thread(target=self.ping, daemon=True).start()
    
    def get_stats(self):
        """Return current statistics"""
        import statistics
        
        with self.lock:
            loss = round((self.fail / self.total) * 100, 2) if self.total else 0
            avg_lat = round(statistics.mean(self.latencies), 2) if self.latencies else 0
            max_lat = round(max(self.latencies), 2) if self.latencies else 0
            min_lat = round(min(self.latencies), 2) if self.latencies else 0
            jitter = round(statistics.stdev(self.latencies), 2) if len(self.latencies) > 1 else 0
            
            quality = 100
            quality -= min(loss * 2, 40)
            quality -= min(avg_lat / 10, 30)
            quality -= min(jitter / 5, 20)
            quality -= len(self.events) * 2
            quality = max(0, round(quality))
            
            return {
                "avg_latency": avg_lat,
                "max_latency": max_lat,
                "min_latency": min_lat,
                "jitter": jitter,
                "total_pings": self.total,
                "failed_pings": self.fail,
                "interruptions": len(self.events),
                "quality_score": quality,
                "uptime": round(100 - loss, 2)
            }
    
    def get_logs(self, count=60):
        """Get recent log entries"""
        with self.lock:
            return self.data_log[-count:]
    
    def get_events(self, count=30):
        """Get recent events"""
        with self.lock:
            return self.events[-count:]

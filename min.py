import requests  
import subprocess  
import platform  
import json  
import time  
import sys  
  
# OS detection for keypress  
WINDOWS = platform.system().lower() == "windows"  
  
if WINDOWS:  
    import msvcrt  
else:  
    import termios  
    import tty  
    import select  
  
  
def geo_lookup(ip: str):  
    try:  
        url = (  
            "http://ip-api.com/json/"  
            + ip  
            + "?fields=status,message,country,regionName,city,lat,lon,isp,query"  
        )  
        start = time.time()  
        r = requests.get(url, timeout=1)  
        elapsed = time.time() - start  
  
        data = r.json()  
        if data["status"] == "fail":  
            return {"error": data["message"]}  
  
        data["lookup_time"] = round(elapsed, 4)  
        return data  
  
    except Exception as e:  
        return {"error": str(e)}  
  
  
def ping_ip(ip: str):  
    param = "-n" if WINDOWS else "-c"  
    command = ["ping", param, "1", ip]  
  
    try:  
        result = subprocess.run(  
            command,  
            stdout=subprocess.PIPE,  
            stderr=subprocess.PIPE  
        )  
        return result.returncode == 0  
    except Exception:  
        return False  
  
  
def key_pressed():  
    if WINDOWS:  
        if msvcrt.kbhit():  
            return msvcrt.getch().decode(errors="ignore")  
        return None  
    else:  
        dr, _, _ = select.select([sys.stdin], [], [], 0)  
        if dr:  
            return sys.stdin.read(1)  
        return None  
  
  
def enable_raw_mode():  
    if not WINDOWS:  
        fd = sys.stdin.fileno()  
        old = termios.tcgetattr(fd)  
        tty.setcbreak(fd)  
        return fd, old  
    return None, None  
  
  
def restore_mode(fd, old):  
    if not WINDOWS and old is not None:  
        termios.tcsetattr(fd, termios.TCSADRAIN, old)  
  
  
# ---------------- MAIN PROGRAM ----------------  
  
if __name__ == "__main__":  
    target_ip = input("Enter IP: ")  
  
    print("\nPerforming geolocation lookup...")  
    location = geo_lookup(target_ip)  
    print(json.dumps(location, indent=4))  
  
    print("\n--- Pinging continuously ---")  
    print("Press 't' to stop.\n")  
  
    fd, old = enable_raw_mode()  
  
    try:  
        while True:  
            if key_pressed() == "t":  
                print("\nStopped.")  
                break  
  
            online = ping_ip(target_ip)  
            status = "ONLINE" if online else "OFFLINE"  
            print(f"{target_ip} -> {status}")  
  
            time.sleep(0.1)  # fast refresh  
    finally:  
        restore_mode(fd, old) 
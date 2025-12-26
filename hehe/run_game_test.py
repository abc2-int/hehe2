import subprocess, sys, time

p = subprocess.Popen([sys.executable, "karanlik koridor.py"], cwd=r".")
try:
    time.sleep(6)
except KeyboardInterrupt:
    pass
finally:
    p.terminate()
    print('Game process terminated')

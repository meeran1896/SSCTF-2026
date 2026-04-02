import socket
import os

PORT = 9001

SERVICE_OVERRIDE_CODE = "SCADA-SVC-8892-ROOT"

def generate_pass():
    user = "ctf-user"
    uid = 1001   # adjust if needed
    base = "%s:%d" % (user, uid)
    out = ""
    i = 0

    for c in base:
        val = (ord(c) ^ (i + 31)) % 26
        out += chr(val + ord('a'))
        i += 1

    print("[DEBUG] Generated SCADA Passcode:", out)
    return out


PASSCODE = generate_pass()

BANNER = r"""
╔══════════════════════════════════════════════════════════════════════╗
║      MEERAN WATER CONTROL SYSTEM — SCADA CORE v2.1                  ║
║                 [AUTHORIZED PERSONNEL ONLY]                          ║
║         MUNICIPAL WATER GRID — CRITICAL OPERATIONS HUB              ║
╚══════════════════════════════════════════════════════════════════════╝

[SYSTEM STATUS]
• Raw Water Intake ............. ONLINE
• Chemical Dosing ............... ACTIVE
• Filtration Plant .............. OPERATIONAL
• Distribution Pumps ............ RUNNING
• PLC Communications ............ STABLE

[SECURITY WARNING]
• This terminal controls critical public water infrastructure
• All actions are logged and audited in real time
• Unauthorized access may cause contamination, outages, or system lockdown
• Incident response will be triggered automatically

[ACCESS CONTROL NOTICE]
• Engineer authentication is mandatory
• Authorization token from PRIOR STAGE is required
• Brute-force attempts will be detected and traced

[AUTH] ENTER ENGINEER AUTHORIZATION TOKEN:
"""


s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.bind(("0.0.0.0", PORT))
s.listen(5)

print("[+] SCADA Listener running on port %d" % PORT)

while True:
    conn, addr = s.accept()

    try:
        conn.send(BANNER.encode())
        conn.send("\nENTER ENGINEER PASSCODE: ".encode())

        entered = conn.recv(1024).decode().strip()

        if entered == PASSCODE:
            conn.send("\nACCESS GRANTED — ENGINEER MODE ENABLED\n".encode())
            conn.send("AVAILABLE COMMANDS: STATUS | PLC | DEBUG\n> ".encode())

            cmd = conn.recv(1024).decode().strip()

            if cmd == "STATUS":
                conn.send("ALL WATER SYSTEMS NORMAL\n".encode())

            elif cmd == "PLC":
                conn.send("PLC WRITE LOCKED — SAFETY MODE ACTIVE\n".encode())

            elif cmd == "DEBUG":
                conn.send("\n*** DEBUG MODE — CRITICAL SYSTEM ***\n".encode())
                conn.send("ENTER SERVICE OVERRIDE CODE: ".encode())

                override = conn.recv(1024).decode().strip()

                if override == SERVICE_OVERRIDE_CODE:
                    conn.send("\nOVERRIDE ACCEPTED — ROOT ACCESS ENABLED\n".encode())
                    conn.send("ROOT SHELL SPAWNING...\n".encode())

                    pid = os.fork()
                    if pid == 0:
                        os.dup2(conn.fileno(), 0)
                        os.dup2(conn.fileno(), 1)
                        os.dup2(conn.fileno(), 2)
                        os.execv("/bin/bash", ["/bin/bash"])

                else:
                    conn.send("\nINVALID OVERRIDE CODE — ALERT LOGGED\n".encode())

            else:
                conn.send("UNKNOWN COMMAND\n".encode())

        else:
            conn.send("\nAUTH FAILED — SECURITY EVENT LOGGED\n".encode())

    except:
        pass

    conn.close()

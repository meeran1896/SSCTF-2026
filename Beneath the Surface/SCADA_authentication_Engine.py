user = "ctf-user"
uid = 1001
base = "%s:%d" % (user, uid)
out = ""
i = 0
for c in base:
    val = (ord(c) ^ (i + 31)) % 26
    out += chr(val + ord('a'))
    i += 1
print("[+] SCADA PASSCODE:", out)


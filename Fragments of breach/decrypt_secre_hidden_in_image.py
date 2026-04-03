def pos(s):
    res = []
    i = 0
    while i < len(s):
        if s[i] in "{}_":
            res.append(s[i])
            i += 1
        else:
            if i + 1 < len(s) and s[i+1] not in "{}_":
                val1 = ord(s[i]) & 31
                val2 = ord(s[i+1]) & 31
                res.append(chr(((val1 + val2) % 26) + 64))
                i += 2
            else:
                res.append(s[i])
                i += 1

    print("".join(res))

hidden_text = "nEmFjShLyG{aZvQ_eD_oTrVhLoPtXoPnEhLoTrVpQ}"
print(pos(hidden_text))

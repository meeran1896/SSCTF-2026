n = 97
str_n = str(n)
chars = chr(n) 

while n != 1:
    if n % 2 == 1:
        n = 3 * n + 1
    else:
        n = int(n / 2)

    if 97 <= n <= 122:
        str_n += ' ' + str(n)
        chars += chr(n)

print("Numbers:", str_n)
print("ASCII:", chars)

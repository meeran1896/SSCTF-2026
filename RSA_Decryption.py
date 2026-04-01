from Crypto.Util.number import inverse, long_to_bytes

# RSA params
N = 86108002918518428671680621078381724386896258624262971787023054651438740237393
e = 65537
p = 286748798713412687878508722355577911069
q = 300290718931931563784555212798489747397

# read raw bytes
with open("encrypted.txt", "rb") as f:
    ciphertext_bytes = f.read()

c = int.from_bytes(ciphertext_bytes, 'big')

# compute private exponent
phi = (p-1)*(q-1)
d = inverse(e, phi)

# decrypt
m = pow(c, d, N)
flag = long_to_bytes(m)

print(flag.decode())

n = 97
str_n = str(n)
while n!=1:
  if n % 2 == 1:
    n = 3 * n + 1
  else:
    n = int(n/2)
  if n>=97 and n<=122:
    str_n+= ' '+str(n)
print(str_n)

import bcrypt

pin = "1234"   # 🔴 change this if needed

hashed = bcrypt.hashpw(pin.encode(), bcrypt.gensalt())
print(hashed.decode())

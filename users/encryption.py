from cryptography.fernet import Fernet
# Encrypt the string below

message = "hello"

#Generate a key for encryption and decryption
#Using fernet to generate 

key = Fernet.generate_key()
fernet = Fernet(key)



print("original message")
print("encrypted message")
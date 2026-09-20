import socket 
print(socket.gethostname())
print(socket.gethostbyname(socket.gethostname()))
print(socket.gethostbyname_ex(socket.gethostname()))
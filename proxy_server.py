import socket
import threading


PROXY_HOST = "127.0.0.1"
PROXY_PORT = 8000




FILE_SERVER_HOST = "127.0.0.1"
FILE_SERVER_PORT = 9001




class NatTable:
    

    def __init__(self):
        self._table = {}
        self._lock = threading.Lock()





    def add(self, proxy_port, client_address):
        
        with self._lock:
            self._table[proxy_port] = client_address
            print(f"(NAT) ADD  Proxy_Port= {proxy_port} -> Client= {client_address}")



    def remove(self, proxy_port):
        
        with self._lock:
            if proxy_port in self._table:
                client = self._table.pop(proxy_port)
                print(f"(NAT) DEL  Proxy_Port={proxy_port} (client={client})")



    def lookup(self, proxy_port):
        
        with self._lock:
            return self._table.get(proxy_port)











nat_table = NatTable()







def forward_request_and_response(client_conn, client_addr):
    

    print(f"(Proxy) New client {client_addr}")
    client_file = client_conn.makefile("rwb")


    try:
        while True:
            line = client_file.readline()
            
            if not line:
                break



            line = line.decode("utf-8").strip()
            
            if not line:
                continue

            print(f"(Proxy) Command from {client_addr}: {line}")




           
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_sock:
                
                server_sock.connect((FILE_SERVER_HOST, FILE_SERVER_PORT))

              
                proxy_ip, proxy_port_new = server_sock.getsockname()
                nat_table.add(proxy_port_new, client_addr)

                server_file = server_sock.makefile("rwb")

               
                server_file.write((line + "\n").encode("utf-8"))
                server_file.flush()



                header = server_file.readline()
                
                if not header:
                    print("(Proxy) No response from file server")
                    nat_table.remove(proxy_port_new)
                    break
                

                header_str = header.decode("utf-8", errors="replace")
                header_str_strip = header_str.strip()
                print(f"(Proxy) Response header from FileServer: {header_str_strip}")

                
                
                if line.upper().startswith("LIST"):
                    
                    client_file.write(header)
                    
                    
                    while True:
                        data = server_file.readline()
                        
                        if not data:
                            break
                        
                        
                        client_file.write(data)
                        
                        if data == b"END\n":
                            break
                        
                    client_file.flush()

                
                
                
                else:
                    parts = header_str_strip.split()
                    if parts and parts[0] == "OK" and len(parts) == 2:
                        
                        
                        size = int(parts[1])
                        client_file.write(header)
                        client_file.flush()

                        remaining = size
                        
                        
                        while remaining > 0:
                            chunk = server_file.read(min(4096, remaining))
                            
                            
                            if not chunk:
                                break
                            
                            remaining -= len(chunk)
                            client_file.write(chunk)
                            
                            
                        client_file.flush()
                        
                        
                    else:
                        
                        client_file.write(header)
                        client_file.flush()

                nat_table.remove(proxy_port_new)

    except Exception as e:
        print(f"(Proxy) Error with {client_addr}: {e}")

    finally:
        print(f"(Proxy) Client disconnected {client_addr}")
        
        
        
        try:
            client_file.close()
        except Exception:
            pass
        client_conn.close()





def main():
    
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        
        
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((PROXY_HOST, PROXY_PORT))
        s.listen(10)
        
        print(f"(Proxy) Listening on {PROXY_HOST}:{PROXY_PORT}")
        print(f"(Proxy) Will connect to FileServer at {FILE_SERVER_HOST}:{FILE_SERVER_PORT}")




        while True:
            conn, addr = s.accept()
            t = threading.Thread(
                target=forward_request_and_response,
                args=(conn, addr),
                daemon=True
            )
            t.start()


if __name__ == "__main__":
    main()

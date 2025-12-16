import socket
import os



HOST_PROXY_IP = "127.0.0.1"
PORT_PROXY = 8000 
DOWNLOAD_DIR = "downloads"






def input_entrance(sock_file, end_line=b"END\n"):
   
    inp = []
    while True:
        line = sock_file.readline()
        if not line:
            break
        
        
        inp.append(line.decode("utf-8").rstrip("\n"))
        
        if line == end_line:
            break
        
    return inp









def main():
    
    if os.path.isdir(DOWNLOAD_DIR) == False:
        os.makedirs(DOWNLOAD_DIR, exist_ok=True)



    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        
        s.connect((HOST_PROXY_IP, PORT_PROXY))
        
        print(f"(The Client) Connected to Proxy at {HOST_PROXY_IP}:{PORT_PROXY}")






        sock_file = s.makefile("rwb")



        print("\nHello, Welcome my client :)")

        while True:
            
            
            print("** Please choose an option: **")
            print("1) LIST files")
            print("2) DOWNLOAD file")
            print("3) EXIT")
            
            
            choice = input("Select: ").strip()




            if choice == "1":
                
                command = "LIST"
                
                sock_file.write((command + "\n").encode("utf-8"))
                sock_file.flush()

                lines = input_entrance(sock_file)
                
                print("\n(Client) Files on server:")
                
                
                for line in lines:
                    if line == "END":
                        break
                    
                    print(" -", line)






            elif choice == "2":
                
                filename = input("Enter filename: ").strip()
                if filename == False:
                    continue
                

                command = f"DOWNLOAD {filename}"
                
                sock_file.write((command + "\n").encode("utf-8"))
                sock_file.flush()

                header = sock_file.readline()
                
                
                if not header:
                    print("(Client) No response from proxy")
                    break


                header_str = header.decode("utf-8", errors="replace").strip()
                parts = header_str.split()


                if parts and parts[0] == "OK" and len(parts) == 2:
                    size = int(parts[1])
                    
                    print(f"(Client) Downloading {filename} ({size} bytes)...")

                    remaining = size
                    path = os.path.join(DOWNLOAD_DIR, filename)
                    
                    
                    with open(path, "wb") as f:
                        
                        while remaining > 0:
                            
                            chunk = sock_file.read(min(4096, remaining))
                            
                            if not chunk:
                                break
                            
                            remaining -= len(chunk)
                            f.write(chunk)



                    print(f"(Client) Saved to {path}")
                else:
                    print(f"(Client) Error: {header_str}")





            elif choice == "3":
                print("(Client) Bye.")
                break
            else:
                print("The number you entered is not valid, please try again.")



        sock_file.close()




if __name__ == "__main__":
    main()

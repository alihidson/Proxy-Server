import socket
import threading
import os

HOST = "127.0.0.1"
PORT = 9001
FILES_DIR = "files"





def handle_client(conn, addr):
   
   
    print(f"(File-Server) Connected from {addr}")
    conn_file = conn.makefile("rwb")



    try:
        while True:
            
            line = conn_file.readline()
            if not line:
                break
            
            line = line.decode("utf-8").strip()

            if not line:
                continue


            print(f"(File-Server) Command from {addr}: {line}")

            parts = line.split(maxsplit=1)
            command = parts[0].upper()




            if command == "LIST":
               
                if os.path.isdir(FILES_DIR) == False:
                    os.makedirs(FILES_DIR, exist_ok=True)

                files = sorted(
                    f for f in os.listdir(FILES_DIR)
                    if os.path.isfile(os.path.join(FILES_DIR, f))
                )


                for name in files:
                    conn_file.write((name + "\n").encode("utf-8"))
                    
                    
                conn_file.write(b"END\n")
                conn_file.flush()


            elif command == "DOWNLOAD" and len(parts) == 2:
                filename = parts[1]
                path = os.path.join(FILES_DIR, filename)

                if os.path.isfile(path) == False:
                    msg = "ERROR file-not-found\n"
                    conn_file.write(msg.encode("utf-8"))
                    conn_file.flush()
                    continue

                size = os.path.getsize(path)
                header = f"OK {size}\n"
                conn_file.write(header.encode("utf-8"))
                conn_file.flush()

                
                with open(path, "rb") as f:
                    while True:
                        chunk = f.read(4096)
                        
                        
                        if not chunk:
                            break
                        
                        conn_file.write(chunk)

                conn_file.flush()
                
                
                
            else:
                conn_file.write(b"ERROR bad-command\n")
                conn_file.flush()



    except Exception as e:
        print(f"(File-Server) Error with {addr}: {e}")



    finally:
        print(f"(File-Server) Connection closed {addr}")
        conn_file.close()
        conn.close()





def main():
    if os.path.isdir(FILES_DIR) == False:
        os.makedirs(FILES_DIR, exist_ok=True)


    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, PORT))
        s.listen(5)
        
        print(f"(File-Server)We are listening on {HOST}:{PORT}, files directory = {FILES_DIR}")

        while True:
            conn, addr = s.accept()
            t = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            t.start()


if __name__ == "__main__":
    main()

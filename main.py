import cv2
import socket
import numpy as np
import time

# ================= CONFIG =================
UDP_IP = "0.0.0.0"  # Listen to ALL incoming data
UDP_PORT = 9999
# ==========================================

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((UDP_IP, UDP_PORT))
# Increase OS buffer to avoid dropping packets
sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1048576)

print(f"✅ LISTENING on Port {UDP_PORT}")
print("Waiting for boat...")

buffer = bytearray()

while True:
    try:
        # 1. Receive Packet
        data, addr = sock.recvfrom(65536)
        
        # 2. Basic JPEG Reassembly
        # Start of Image (0xFF, 0xD8)
        if data.startswith(b'\xff\xd8'):
            buffer = bytearray(data)
        
        # End of Image (0xFF, 0xD9)
        elif data.endswith(b'\xff\xd9'):
            buffer.extend(data)
            
            # 3. Decode
            try:
                np_arr = np.frombuffer(buffer, dtype=np.uint8)
                frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
                
                if frame is not None:
                    # Resize for visibility if needed
                    frame = cv2.resize(frame, (800, 600))
                    cv2.imshow("Boat Feed (Press q to quit)", frame)
                else:
                    print("❌ Frame Error: Undecodable")
            except Exception as e:
                print(f"Decode Error: {e}")
            
            buffer.clear()
            
        else:
            # Middle packet
            buffer.extend(data)

        # 4. Quit Logic
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    except KeyboardInterrupt:
        break
    except Exception as e:
        print(f"Socket Error: {e}")

sock.close()
cv2.destroyAllWindows()
import sys
import serial.tools.list_ports

def scan_ports():
    print("กำลังสแกนหา COM Port...")
    ports = list(serial.tools.list_ports.comports())
    
    if not ports:
        print("ไม่พบพอร์ต Serial/COM Port เชื่อมต่ออยู่ในขณะนี้")
        print("กรุณาตรวจสอบว่าเสียบตัวแปลง USB to RS485 แน่นหนาดีแล้ว")
        return
    
    print(f"พบ COM Port ทั้งหมด {len(ports)} พอร์ต:")
    print("-" * 50)
    for port, desc, hwid in sorted(ports):
        print(f"Port: {port}")
        print(f"  Description: {desc}")
        print(f"  Hardware ID: {hwid}")
        print("-" * 50)

if __name__ == "__main__":
    scan_ports()

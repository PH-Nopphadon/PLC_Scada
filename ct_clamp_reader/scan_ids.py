import sys
import time
import argparse
import minimalmodbus
import serial

def scan_ids(port, start_id, end_id, timeout):
    # ทดสอบเปิดพอร์ตก่อนเพื่อเช็คว่ามีพอร์ตอยู่จริงและไม่โดนล็อก
    try:
        test_port = serial.Serial(port)
        test_port.close()
    except serial.SerialException as e:
        print(f"❌ ข้อผิดพลาด: ไม่สามารถเปิดพอร์ต {port} ได้: {e}")
        return

    print("=" * 60)
    print(f" เริ่มต้นค้นหา (Scan) อุปกรณ์ PZEM-016 บนพอร์ต: {port}")
    print(f" ค้นหาจาก ID {start_id} ถึง ID {end_id} (Timeout: {timeout} วินาทีต่อ ID)")
    print("=" * 60)
    
    found_devices = []
    
    for slave_id in range(start_id, end_id + 1):
        # พิมพ์สถานะการสแกนแบบอัปเดตบรรทัดเดิม
        sys.stdout.write(f"\rกำลังตรวจสอบ ID: {slave_id}...")
        sys.stdout.flush()
        
        try:
            instrument = minimalmodbus.Instrument(port, slave_id)
            instrument.serial.baudrate = 9600
            instrument.serial.bytesize = 8
            instrument.serial.parity = serial.PARITY_NONE
            instrument.serial.stopbits = 1
            instrument.serial.timeout = timeout
            
            # ลองอ่านค่าจาก Register 0x0002 ซึ่งเก็บค่า Slave ID
            # หรือลองอ่าน Register 0x0000 (แรงดัน) โดยใช้ Function Code 4
            current_id = instrument.read_register(2, functioncode=3)
            
            if current_id == slave_id:
                print(f"\n✅ พบอุปกรณ์! -> [Slave ID: {slave_id}]")
                found_devices.append(slave_id)
        except minimalmodbus.NoResponseError:
            # หากไม่มีการตอบสนองเลย ให้ข้ามไปเงียบๆ
            pass
        except Exception as e:
            # หากมีการตอบสนองแต่เกิดข้อผิดพลาด (เช่น Checksum/CRC mismatch)
            # อาจเป็นไปได้ว่ามีอุปกรณ์สองตัวใช้ ID เดียวกันและตอบชนกัน
            print(f"\n⚠️ พบสัญญาณตอบกลับที่ ID {slave_id} แต่เกิดข้อผิดพลาด: {e} (อาจมี ID ซ้ำกันในบัส!)")
            
    print("\n" + "=" * 60)
    if found_devices:
        print(f"🎉 ค้นหาเสร็จสิ้น! พบอุปกรณ์ทั้งหมด {len(found_devices)} ตัว:")
        for idx, s_id in enumerate(found_devices, 1):
            print(f"   {idx}. Slave ID = {s_id}")
    else:
        print("❌ ค้นหาเสร็จสิ้น: ไม่พบอุปกรณ์เชื่อมต่ออยู่เลย")
    print("=" * 60)

def main():
    parser = argparse.ArgumentParser(description="สแกนหา ID ทั้งหมดบนสาย RS485 สำหรับ PZEM-016")
    parser.add_argument("--port", type=str, default="COM8", help="Serial Port (เช่น COM8)")
    parser.add_argument("--start", type=int, default=1, help="ID เริ่มต้นในการค้นหา (default: 1)")
    parser.add_argument("--end", type=int, default=5, help="ID สิ้นสุดในการค้นหา (default: 10)")
    parser.add_argument("--timeout", type=float, default=2, help="เวลาในการรอแต่ละ ID (วินาที, default: 0.5)")
    
    args = parser.parse_args()
    
    # ตรวจสอบขอบเขต ID
    if args.start < 1 or args.end > 247 or args.start > args.end:
        print("ข้อผิดพลาด: โปรดระบุ ID ให้ถูกต้อง (ระหว่าง 1 ถึง 247 และ start ต้องไม่มากกว่า end)")
        sys.exit(1)
        
    try:
        scan_ids(args.port, args.start, args.end, args.timeout)
    except serial.SerialException as e:
        print(f"ข้อผิดพลาด: ไม่สามารถเปิดพอร์ต {args.port} ได้: {e}")

if __name__ == "__main__":
    main()

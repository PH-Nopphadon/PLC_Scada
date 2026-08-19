import sys
import argparse
import minimalmodbus
import serial

def get_current_id(port):
    """
    พยายามใช้ Broadcast Address (248 / 0xF8) เพื่ออ่าน Slave ID ปัจจุบันของบอร์ดที่เชื่อมต่ออยู่
    """
    try:
        # ใช้ 248 (0xF8) เป็น Slave ID ชั่วคราวสำหรับการสแกนหาตัวตน
        instrument = minimalmodbus.Instrument(port, 248)
        instrument.serial.baudrate = 9600
        instrument.serial.bytesize = 8
        instrument.serial.parity = serial.PARITY_NONE
        instrument.serial.stopbits = 1
        instrument.serial.timeout = 1.0
        
        # อ่านค่าจาก Register 0x0002 (ที่อยู่ 2) ซึ่งเก็บค่า Slave ID
        # ใช้ Function Code 0x03 (Read Holding Register)
        current_id = instrument.read_register(2, functioncode=3)
        return current_id
    except Exception as e:
        # ถ้าอ่านไม่ได้เนื่องจากสายหรือเซ็นเซอร์ไม่ตอบสนอง
        return None

def change_id(port, old_id, new_id):
    """
    เขียนค่า ID ใหม่ลงใน Register 0x0002 ของบอร์ด
    """
    try:
        instrument = minimalmodbus.Instrument(port, old_id)
        instrument.serial.baudrate = 9600
        instrument.serial.bytesize = 8
        instrument.serial.parity = serial.PARITY_NONE
        instrument.serial.stopbits = 1
        instrument.serial.timeout = 1.0
        
        print(f"กำลังส่งคำสั่งเขียนค่า ID ใหม่ ({new_id}) ไปยังบอร์ด (ID เดิม: {old_id})...")
        
        # เขียนค่า ID ใหม่ลงที่ Register 0x0002 (ใช้ Function Code 0x06)
        instrument.write_register(2, new_id, functioncode=6)
        return True
    except Exception as e:
        print(f"เกิดข้อผิดพลาดขณะเขียนค่า ID: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="โปรแกรมเปลี่ยน Slave ID สำหรับ PZEM-016")
    parser.add_argument("--port", type=str, default="COM8", help="Serial Port (เช่น COM8)")
    # parser.add_argument("--new-id", type=int, required=True, help="Slave ID ใหม่ที่ต้องการตั้งค่า (ระบุ 1-247)")
    parser.add_argument("--new-id", type=int, default=1, help="Slave ID ใหม่ที่ต้องการตั้งค่า (ระบุ 1-247)")
    args = parser.parse_args()
    
    # ตรวจสอบค่า ID
    if args.new_id < 1 or args.new_id > 247:
        print("ข้อผิดพลาด: Slave ID ต้องอยู่ระหว่าง 1 ถึง 247 เท่านั้น")
        sys.exit(1)
        
    print("=" * 60)
    print(" โปรแกรมเปลี่ยนหมายเลข ID ของ PZEM-016")
    print(" คำเตือน: กรุณาต่ออุปกรณ์เพียงเครื่องเดียวเท่านั้นในสาย RS485!")
    print("=" * 60)
    
    # 1. ค้นหา ID ปัจจุบัน
    print(f"กำลังค้นหาอุปกรณ์บนพอร์ต {args.port}...")
    detected_id = get_current_id(args.port)
    
    if detected_id is not None:
        print(f"✅ ตรวจพบอุปกรณ์ปัจจุบันมี Slave ID = {detected_id}")
        old_id_to_use = detected_id
    else:
        print("⚠️ ไม่สามารถอ่าน ID ปัจจุบันผ่าน Broadcast ได้")
        print("จะลองใช้ Broadcast ID 248 (0xF8) เพื่อบังคับเขียนค่าใหม่")
        old_id_to_use = 248
        
    # 2. ทำการเปลี่ยน ID (ปิดไว้ชั่วคราวเพื่ออ่านอย่างเดียว)
    #success = change_id(args.port, old_id_to_use, args.new_id)
     
    #if success:
    #    print("\n🎉 ทำการเปลี่ยน ID สำเร็จเรียบร้อยแล้ว!")
    #    print(f"โปรดถอดปลั๊กอุปกรณ์ตัวนี้ เขียนป้ายสติกเกอร์แปะไว้ว่า 'ID {args.new_id}'")
    #    print("และคุณสามารถนำเซ็นเซอร์ตัวถัดไปมาเสียบเดี่ยวๆ เพื่อตั้งค่าต่อได้ทันที")
    #else:
    #    print("\n❌ ล้มเหลว: ไม่สามารถเปลี่ยน ID ได้ กรุณาตรวจสอบสายเชื่อมต่อและแหล่งจ่ายไฟ")
        
if __name__ == "__main__":
    main()

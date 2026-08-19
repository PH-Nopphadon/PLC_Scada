import sys
import time
import argparse
import minimalmodbus
import serial

def read_pzem_data(port, slave_id):
    """
    อ่านค่าจาก PZEM-016 และคืนค่าเป็น dictionary หรือ None หากเกิดข้อผิดพลาด
    """
    instrument = None
    try:
        # เริ่มต้นการเชื่อมต่อ Modbus RTU
        instrument = minimalmodbus.Instrument(port, slave_id)
        instrument.serial.baudrate = 9600
        instrument.serial.bytesize = 8
        instrument.serial.parity = serial.PARITY_NONE
        instrument.serial.stopbits = 1
        instrument.serial.timeout = 1.0  # รอสูงสุด 1 วินาที
        
        # PZEM-016 ใช้ Function Code 0x04 (Read Input Registers) 
        # อ่านทั้งหมด 9 registers ตั้งแต่ address 0x0000 ถึง 0x0008
        registers = instrument.read_registers(0, 9, functioncode=4)
        
        # ตรวจสอบว่าได้ข้อมูลครบ 9 registers หรือไม่
        if len(registers) < 9:
            print("ข้อผิดพลาด: ได้รับข้อมูลไม่ครบถ้วนจากอุปกรณ์")
            return None
        
        # แกะข้อมูลตาม Register Map ของ PZEM-016
        # Register 0: Voltage (0.1 V)
        voltage = registers[0] * 0.1
        
        # Register 1-2: Current (Low 16-bit, High 16-bit) -> 0.001 A
        current_raw = (registers[2] << 16) | registers[1]
        current = current_raw * 0.001
        
        # Register 3-4: Power (Low 16-bit, High 16-bit) -> 0.1 W
        power_raw = (registers[4] << 16) | registers[3]
        power = power_raw * 0.1
        
        # Register 5-6: Energy (Low 16-bit, High 16-bit) -> 1 Wh
        energy_raw = (registers[6] << 16) | registers[5]
        energy = energy_raw
        
        # Register 7: Frequency -> 0.1 Hz
        frequency = registers[7] * 0.1
        
        # Register 8: Power Factor -> 0.01
        pf = registers[8] * 0.01
        
        return {
            "voltage": voltage,
            "current": current,
            "power": power,
            "energy": energy,
            "frequency": frequency,
            "power_factor": pf
        }
        
    except minimalmodbus.NoResponseError:
        print(f"ข้อผิดพลาด: ไม่มีการตอบสนองจาก PZEM-016 (Slave ID: {slave_id})")
        print("กรุณาตรวจสอบ:")
        print(" 1. ขั้วสาย RS485 (A ต่อกับ A, B ต่อกับ B)")
        print(" 2. ได้ป้อนไฟเลี้ยง 220V AC เข้าเซ็นเซอร์แล้วหรือยัง")
        print(" 3. ค่า Slave ID ตรงกับตัวอุปกรณ์หรือไม่ (ค่าเริ่มต้นคือ 1)")
    except minimalmodbus.ModbusException as e:
        print(f"เกิดข้อผิดพลาด Modbus: {e}")
    except serial.SerialException as e:
        print(f"เกิดข้อผิดพลาดในการเชื่อมต่อ Serial Port ({port}): {e}")
        print("กรุณาตรวจสอบว่ามีโปรแกรมอื่นเปิดพอร์ตนี้ค้างไว้หรือไม่ หรือเลือกพอร์ตถูกต้องหรือไม่")
    except Exception as e:
        print(f"เกิดข้อผิดพลาดที่ไม่คาดคิด: {e}")
    finally:
        # ปิดพอร์ต serial เพื่อไม่ให้ค้างคา
        if instrument and instrument.serial.is_open:
            instrument.serial.close()
            
    return None

def main():
    parser = argparse.ArgumentParser(description="โปรแกรมอ่านค่าจาก PZEM-016 Modbus RTU")
    parser.add_argument("--port", type=str, default="COM8", help="Serial Port ของ USB-RS485 (เช่น COM8, COM3)")
    parser.add_argument("--id", type=int, default=1, help="Slave ID ของ PZEM-016 (เริ่มต้นคือ 1)")
    parser.add_argument("--interval", type=float, default=2.0, help="ระยะเวลาในการดึงข้อมูลแต่ละรอบ (วินาที)")
    
    args = parser.parse_args()
    
    print("=" * 60)
    print(" โปรแกรมอ่านค่าพลังงานไฟฟ้า PZEM-016 (Modbus RTU)")
    print(f" กำลังเชื่อมต่อทางพอร์ต: {args.port}")
    print(f" Slave ID: {args.id}")
    print(" กด Ctrl+C เพื่อหยุดการทำงาน")
    print("=" * 60)
    
    try:
        while True:
            t_now = time.strftime("%Y-%m-%d %H:%M:%S")
            data = read_pzem_data(args.port, args.id)
            
            if data:
                print(f"[{t_now}] อ่านข้อมูลสำเร็จ:")
                print(f"  ⚡ แรงดันไฟฟ้า (Voltage):     {data['voltage']:.1f} V")
                print(f"  🔌 กระแสไฟฟ้า (Current):     {data['current']:.3f} A")
                print(f"  🔥 กำลังไฟฟ้า (Active Power): {data['power']:.1f} W")
                print(f"  📊 พลังงานสะสม (Energy):     {data['energy']} Wh")
                print(f"  〰️ ความถี่ไฟฟ้า (Frequency):   {data['frequency']:.1f} Hz")
                print(f"  📈 ตัวประกอบกำลัง (PF):       {data['power_factor']:.2f}")
                print("-" * 40)
            else:
                print(f"[{t_now}] ล้มเหลว: ไม่สามารถดึงข้อมูลได้...")
                print("-" * 40)
                
            time.sleep(args.interval)
            
    except KeyboardInterrupt:
        print("\nหยุดการทำงานโดยผู้ใช้")

if __name__ == "__main__":
    main()

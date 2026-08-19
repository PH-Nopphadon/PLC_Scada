import sys
import time
import argparse
import minimalmodbus
import serial

def read_pzem_data(instrument, slave_id, retries=3):
    """
    อ่านข้อมูลจากบอร์ด PZEM-016 ตาม Slave ID ที่กำหนด พร้อมระบบลองใหม่อัตโนมัติ (Retries)
    และรายงานสาเหตุข้อผิดพลาดเพื่อตรวจหาสาเหตุที่ออฟไลน์
    """
    instrument.address = slave_id
    last_error = "Unknown"
    
    for attempt in range(retries):
        try:
            # อ่านทั้งหมด 9 registers ตั้งแต่ address 0x0000 (Function Code 0x04)
            registers = instrument.read_registers(0, 9, functioncode=4)
            
            if len(registers) >= 9:
                voltage = registers[0] * 0.1
                current = ((registers[2] << 16) | registers[1]) * 0.001
                power = ((registers[4] << 16) | registers[3]) * 0.1
                energy = (registers[6] << 16) | registers[5]
                frequency = registers[7] * 0.1
                pf = registers[8] * 0.01
                
                # อ่านค่า Modbus Address จาก Register 0x0002 (Holding Register)
                try:
                    addr_reg = instrument.read_register(2, functioncode=3)
                except Exception as e:
                    addr_reg = "Error"
                
                return {
                    "status": "Online",
                    "voltage": voltage,
                    "current": current,
                    "power": power,
                    "energy": energy,
                    "frequency": frequency,
                    "power_factor": pf,
                    "attempts": attempt + 1,
                    "error_msg": "",
                    "addr_reg": addr_reg
                }
        except minimalmodbus.NoResponseError:
            last_error = "No Response (Timeout)"
        except minimalmodbus.InvalidMessageError:
            last_error = "Invalid Message (CRC Error / Noise / Collision)"
        except Exception as e:
            last_error = f"Error: {str(e)}"
            
        # พักเล็กน้อยก่อนลองใหม่ในแต่ละรอบความพยายาม
        time.sleep(0.05)
        
    return {
        "status": "Offline",
        "voltage": 0.0,
        "current": 0.0,
        "power": 0.0,
        "energy": 0,
        "frequency": 0.0,
        "power_factor": 0.0,
        "attempts": retries,
        "error_msg": last_error,
        "addr_reg": "-"
    }

def main():
    parser = argparse.ArgumentParser(description="โปรแกรมอ่านค่า PZEM-016 หลายเครื่องพร้อมกัน (Modbus RTU)")
    parser.add_argument("--port", type=str, default="COM7", help="Serial Port ของ USB-RS485 (เช่น COM7)")
    parser.add_argument("--ids", type=str, default="1,2,3,4", help="รายการ Slave ID ที่เชื่อมต่ออยู่ (เช่น 1,2,3,4)")
    parser.add_argument("--interval", type=float, default=3.0, help="ระยะเวลาห่างในการอ่านแต่ละรอบ (วินาที)")
    parser.add_argument("--retries", type=int, default=3, help="จำนวนครั้งที่จะพยายามอ่านใหม่หากล้มเหลว")
    parser.add_argument("--delay", type=float, default=0.2, help="ระยะเวลารอระหว่างการเปลี่ยนเครื่องอ่าน (วินาที)")
    
    args = parser.parse_args()
    
    try:
        slave_ids = [int(x.strip()) for x in args.ids.split(",")]
    except ValueError:
        print("ข้อผิดพลาด: ฟอร์แมต IDs ไม่ถูกต้อง กรุณาระบุเป็นตัวเลขคั่นด้วยคอมมา เช่น 1,2,3,4")
        sys.exit(1)
        
    print("=" * 85)
    print(" โปรแกรมอ่านค่ากระแสไฟฟ้า PZEM-016 (โหมดวิเคราะห์และทดสอบหลายเครื่อง)")
    print(f" พอร์ตเชื่อมต่อ: {args.port} | สแกน ID: {slave_ids}")
    print(f" ตั้งค่าระบบ: ลองใหม่อัตโนมัติ {args.retries} ครั้ง | เว้นระยะระหว่างบอร์ด {args.delay} วินาที")
    print(" กด Ctrl+C เพื่อหยุดการทำงาน")
    print("=" * 85)
    
    try:
        instrument = minimalmodbus.Instrument(args.port, slave_ids[0])
        instrument.serial.baudrate = 9600
        instrument.serial.bytesize = 8
        instrument.serial.parity = serial.PARITY_NONE
        instrument.serial.stopbits = 1
        instrument.serial.timeout = 0.5  # Timeout สำหรับ Modbus
    except serial.SerialException as e:
        print(f"ข้อผิดพลาด: ไม่สามารถเปิดพอร์ต {args.port} ได้: {e}")
        sys.exit(1)
        
    try:
        while True:
            t_now = time.strftime("%Y-%m-%d %H:%M:%S")
            print(f"\n[เวลาการวัด: {t_now}]")
            print(f"{'ID':<5} | {'Reg ID':<6} | {'สถานะ':<8} | {'แรงดัน (V)':<10} | {'กระแส (A)':<10} | {'กำลังไฟ (W)':<12} | {'พยายาม':<8} | {'รายละเอียด/ข้อผิดพลาด'}")
            print("-" * 95)
            
            for s_id in slave_ids:
                data = read_pzem_data(instrument, s_id, retries=args.retries)
                
                if data["status"] == "Online":
                    # แสดงผลสีเขียวเมื่ออุปกรณ์ Online
                    addr_str = str(data['addr_reg'])
                    print(f"{s_id:<5} | {addr_str:<6} | \033[92m{'Online':<8}\033[0m | {data['voltage']:<10.1f} | {data['current']:<10.3f} | {data['power']:<12.1f} | {data['attempts']:<8} | -")
                else:
                    # แสดงผลสีแดงเมื่ออุปกรณ์ Offline พร้อมรายละเอียดข้อผิดพลาด
                    print(f"{s_id:<5} | {'-':<6} | \033[91m{'Offline':<8}\033[0m | {'-':<10} | {'-':<10} | {'-':<12} | {data['attempts']:<8} | \033[33m{data['error_msg']}\033[0m")
                
                # พักช่วงเล็กน้อยก่อนย้ายไปถามบอร์ดถัดไป เพื่อให้ระดับแรงดันไฟของสายสัญญาณ RS485 กลับสู่สภาวะปกติ
                time.sleep(args.delay)
                
            print("=" * 95)
            time.sleep(args.interval)
            
    except KeyboardInterrupt:
        print("\nหยุดการทำงานโดยผู้ใช้")
    finally:
        if instrument.serial.is_open:
            instrument.serial.close()

if __name__ == "__main__":
    main()

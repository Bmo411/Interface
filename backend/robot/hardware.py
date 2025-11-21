import time
import random

try:
    import smbus2 as smbus
    SMBUS_AVAILABLE = True
except ImportError:
    SMBUS_AVAILABLE = False

class I2CWrapper:
    def __init__(self, bus_id=1, address=0x34):
        self.bus_id = bus_id
        self.address = address
        self.mock_mode = not SMBUS_AVAILABLE
        self.bus = None
        self.last_i2c_time = time.time()
        self.min_i2c_time = 0.02

        if not self.mock_mode:
            try:
                self.bus = smbus.SMBus(bus_id)
                # Initialize motor driver if needed
                self.write_byte(0x14, 3) # Enable
                time.sleep(0.1)
                self.write_byte(0x15, 0) # Clear faults
                time.sleep(0.1)
                print(f"I2C Hardware Initialized on Bus {bus_id}")
            except Exception as e:
                print(f"Error initializing I2C: {e}. Switching to Mock Mode.")
                self.mock_mode = True
        else:
            print("SMBus not found. Running in Mock Mode.")

    def _wait_i2c(self):
        elapsed = time.time() - self.last_i2c_time
        if elapsed < self.min_i2c_time:
            time.sleep(self.min_i2c_time - elapsed)
        self.last_i2c_time = time.time()

    def write_byte(self, register, value):
        if self.mock_mode:
            # print(f"[MOCK] Write Byte: Reg={hex(register)}, Val={value}")
            return True
        
        self._wait_i2c()
        try:
            self.bus.write_byte_data(self.address, register, value)
            return True
        except Exception as e:
            print(f"I2C Write Error: {e}")
            return False

    def write_block(self, register, data):
        if self.mock_mode:
            # print(f"[MOCK] Write Block: Reg={hex(register)}, Data={data}")
            return True
        
        self._wait_i2c()
        try:
            self.bus.write_i2c_block_data(self.address, register, data)
            return True
        except Exception as e:
            print(f"I2C Block Write Error: {e}")
            return False

    def read_block(self, register, length, address=None):
        target_address = address if address else self.address
        if self.mock_mode:
            # Return random data for encoders or battery
            if target_address == 0x3C: # Encoders
                # Simulate some movement if we were moving, but for now just random noise or incrementing
                return [random.randint(0, 255) for _ in range(length)]
            elif target_address == 0x00: # Battery
                # 12.0V approx
                val = int(12000)
                return [val & 0xFF, (val >> 8) & 0xFF]
            return [0] * length

        self._wait_i2c()
        try:
            return self.bus.read_i2c_block_data(target_address, register, length)
        except Exception as e:
            print(f"I2C Read Error: {e}")
            return None

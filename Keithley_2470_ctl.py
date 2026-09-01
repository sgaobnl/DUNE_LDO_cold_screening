import time
import pyvisa


class Keithley2460:
    def __init__(
        self,
        resource,
        current_range=2.0,
        voltage_limit=5.0,
        timeout_ms=10000
    ):
        """
        resource: VISA resource string (USB0::...::INSTR)
        current_range: current range in A
        voltage_limit: voltage compliance limit in V
        """
        self.resource = resource
        self.current_range = current_range
        self.voltage_limit = voltage_limit

        self.rm = pyvisa.ResourceManager()
        rm_list = self.rm.list_resources()
        for arm in rm_list:
            if '04600037' in arm:
                resource = arm
                break

        self.inst = self.rm.open_resource(self.resource)
        self.inst.timeout = timeout_ms
        self.inst.write_termination = "\n"
        self.inst.read_termination = "\n"

#        self._configure()

    # -------------------------
    # Context manager support
    # -------------------------
    def __enter__(self):
        return self

#    def __exit__(self, exc_type, exc_val, exc_tb):
#        self.close()

    # -------------------------
    # Initial configuration
    # -------------------------
    def _configure(self):
        self.inst.write("*RST")
        self.inst.write("*CLS")

        # Source current mode
        self.inst.write("SOUR:FUNC CURR")
        self.inst.write(f"SOUR:CURR:RANG {self.current_range}")
        self.inst.write(f"SOUR:CURR:VLIM {self.voltage_limit}")

        # Measure voltage
        self.inst.write("SENS:FUNC 'VOLT'")
        self.inst.write("SENS:VOLT:RANG:AUTO ON")

    # -------------------------
    # Output control
    # -------------------------
    def output_on(self):
        self.inst.write("OUTP ON")

    def output_off(self):
        self.inst.write("OUTP OFF")

    # -------------------------
    # Set current
    # -------------------------
    def set_current(self, current):
        if not (-2.0 <= current <= 1.0):
            raise ValueError("Current must be between -2 A and 1 A")
        self.inst.write(f"SOUR:CURR {current}")

    # -------------------------
    # Measure voltage
    # -------------------------
    def measure_voltage(self):
        # double read helps stability sometimes
        self.inst.query("MEAS:VOLT?")
        v = self.inst.query("MEAS:VOLT?").strip()
        return float(v)

    # -------------------------
    # Sweep current
    # -------------------------
    def seti_measv(self, current, delay_s=1.0):
        self.set_current(current)
        time.sleep(delay_s)
        voltage = self.measure_voltage()
        return current, voltage

    # -------------------------
    # Close
    # -------------------------
    def close(self):
        try:
            self.output_off()
        except Exception:
            pass
        self.inst.close()
        self.rm.close()

if __name__ == "__main__":
    RESOURCE = "USB0::0x05E6::0x2470::04441975::0::INSTR"

    smu = Keithley2460( resource=RESOURCE, current_range=0.5, voltage_limit=2.0) 
    
#    smu.output_on()
#    
#    currents = [0.0, -0.5, -1.0, -1.5]
#    #currents = [0.0]
#    for current in currents:
#        seti, measv = smu.seti_measv(current, delay_s=1.0)
#        print(f"I = {seti:.3f} A, V = {measv:.6f} V")
#        input()
#
    
    smu.set_current(-0.002)
    print("Final V:", smu.measure_voltage())
    smu.output_on()
    time.sleep(10)
 #   smu.output_off()
    


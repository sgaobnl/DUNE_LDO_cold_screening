# -*- coding: utf-8 -*-
"""
Created on Wed Sep 11 10:57:07 2019

@author: Edoardo Lopriore
"""
# This is a limited set of control functions for the Keysigt E36312A power supply.
# Options: initialize, turn channels on and off, get channel status, set channel voltage outputs, measure voltages and currents. 

import sys
#import pyvisa as visa
import pyvisa
import time


class PS_CTL:
    def _ps_init(self, USB_OR_GPIB=True):
        if USB_OR_GPIB:
            rm = visa.ResourceManager()
            rm_list = rm.list_resources()
            for arm in rm_list:
                if 'MY57212039' in arm:
                    self.ADDR = arm
                    break
            try:
                ps = rm.open_resource(self.ADDR)
            except:
                print("Keysight E36312A Initialize--> Exact system name not found")
                print("Exit anyway!")
                sys.exit()
            self.powerSupplyDevice = ps
    
            if channels is None:
                channels = [1, 2, 3, 4,5]
    
            self.slot = slot
            self.channels = channels
            self.nplc = nplc
    
            self.rm = pyvisa.ResourceManager()
        else:
            # Auto-detect GPIB resource if not provided
            self.rm = pyvisa.ResourceManager()
            #gpib_resource=None
            if True:
                resources = self.rm.list_resources()
                gpib_list = [r for r in resources if "GPIB" in r]
                if not gpib_list:
                    raise RuntimeError("No GPIB instrument found.")
                self.resource = gpib_list[0]
            else:
                self.resource = None

            self.powerSupplyDevice = self.rm.open_resource(self.resource)
            self.powerSupplyDevice.timeout = 2000
            self.powerSupplyDevice.write_termination = "\n"
            self.powerSupplyDevice.read_termination = "\n"
            self.powerSupplyDevice.write("*RST")
            self.powerSupplyDevice.write("*CLS")


    #Turn on 
    def on(self):
        self.powerSupplyDevice.write(":OUTP ON")
        if (self.get_on_off() != True):
            print("Error --> Tried to turn on Channel {}, but it didn't turn on".format(channel))
            return False
        return True
    
    #Turn off 
    def off(self):
        self.powerSupplyDevice.write(":OUTP OFF")
        if (self.get_on_off() != True):
            print("Error --> Tried to turn off Channel {}, but it didn't turn off".format(channel))
            return False
        return True

    #Get output status
    def get_on_off(self):
        self.powerSupplyDevice.write(":OUTP?" )
        resp = self.powerSupplyDevice.read().strip()
        status = None
        if (resp == "1"): #ON
            status = True
        elif (resp == "0"): #OFF
            status = False
        return (status)
    
    #Set voltage output of a channel
    def set_channel(self, voltage = 0, current = 1):        
        if voltage >=0:
            if ((voltage >= 11) and (voltage < 14)):
                self.powerSupplyDevice.write(":APPL {},{}".format(voltage,current))      
                self.powerSupplyDevice.write(":SOUR:VOLT?")
                #print (self.powerSupplyDevice.read())
                response = float(self.powerSupplyDevice.read().strip())
                if (response != voltage):
                    print("Error --> Voltage was set to {}, but response is {}".format(voltage, response))
            else:
                print("Error --> Voltage must be between 11 and 14 Volts, was {}".format(voltage))
        else:
            print(f"Error --> Not able to set output voltage to {voltage}V" )
                
    #Returns array of the 3 power supply voltages
    def measure_voltages(self):   
        self.powerSupplyDevice.write(":MEAS:VOLT?" )
        response = (self.powerSupplyDevice.read().strip().split(","))
        for i in range(len(response)):
            response[i] = round(float(response[i]),3)
        return response
    
    def measure_currents(self):   
        self.powerSupplyDevice.write(":MEAS:CURR?")
        response = (self.powerSupplyDevice.read().strip().split(","))
        for i in range(len(response)):
            response[i] = round(float(response[i]),3)
        return response

    def measure(self):   
        sts = self.get_on_off()
        resv = self.measure_voltages()[0]   
        resi = self.measure_currents()[0]   
        res = [sts, resv, resi]
        print ("Measure : ", res)
        return res

    #__INIT__#
    def __init__(self):
        #GPIB
        USB_OR_GPIB = False
        if USB_OR_GPIB:
            self.ADDR = u'USB0::0x2A8D::0x1102::MY57212039::INSTR'
            self.gen = None
            self._ps_init()
        else:
            self._ps_init(USB_OR_GPIB=False)

if __name__ == "__main__":
    ps = PS_CTL()
    ps.set_channel(voltage=13,current=6)
    ps.on()
    res = ps.measure()   
    print (res)

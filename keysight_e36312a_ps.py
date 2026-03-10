# -*- coding: utf-8 -*-
"""
Created on Wed Sep 11 10:57:07 2019

@author: Edoardo Lopriore
"""
# This is a limited set of control functions for the Keysigt E36312A power supply.
# Options: initialize, turn channels on and off, get channel status, set channel voltage outputs, measure voltages and currents. 

import sys
import pyvisa as visa
import time
#from visa import VisaIOError


class PS_CTL:
    #Initialize power supply Keysight E36312A
    def _ps_init(self):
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

    #Turn on channels
    def on(self, channels=[1, 2, 3]):
        if type(channels) is not list:
            if ((int(channels) < 1) or (int(channels) > 3)):
                print("Keysight E36312A Error --> Channel needs to be 1, 2, or 3!  {} was given!".format(channels))
                return
            self.powerSupplyDevice.write(":OUTP ON,(@{})".format(channels))
            if (self.get_on_off(channels) != True):
                print("Keysight E36312A Error --> Tried to turn on Channel {} of the Rigol DP832, but it didn't turn on".format(channels))
            
        else:
            for i in channels:
                if ((int(i) < 1) or (int(i) > 3)):
                    print("Keysight E36312A Error --> Channel needs to be 1, 2, or 3!  {} was given!".format(i))
                    return
                
            for i in channels:
               self.powerSupplyDevice.write(":OUTP ON,(@{})".format(i))
               if (self.get_on_off(i) != True):
                   print("Keysight E36312A Error --> Tried to turn on Channel {} of the Rigol DP832, but it didn't turn on".format(i))
                   
        return True
    
    #Turn off channels
    def off(self, channels = [1,2,3]):
        if type(channels) is not list:
            if ((int(channels) < 1) or (int(channels) > 3)):
                print("Keysight E36312A Error --> Channel needs to be 1, 2, or 3!  {} was given!".format(channels))
                return
            self.powerSupplyDevice.write(":OUTP OFF,(@{})".format(channels))
            if (self.get_on_off(channels) != False):
                   print("Keysight E36312A Error --> Tried to turn off Channel {} of the Rigol DP832, but it didn't turn off".format(channels))
            
        else:
            for i in channels:
                if ((int(i) < 1) or (int(i) > 3)):
                    print("Keysight E36312A Error --> Channel needs to be 1, 2, or 3!  {} was given!".format(i))
                    return
                
            for i in channels:
               self.powerSupplyDevice.write(":OUTP OFF,(@{})".format(i))
               if (self.get_on_off(i) != False):
                   print("Keysight E36312A Error --> Tried to turn off Channel {} of the Rigol DP832, but it didn't turn off".format(i))
    
    #Get channel status
    def get_on_off(self, channel):
        self.powerSupplyDevice.write(":OUTP? (@{})".format(channel))
        resp = self.powerSupplyDevice.read().strip()
        status = None
        if (resp == "1"): #ON
            status = True
        elif (resp == "0"): #OFF
            status = False
        return (status)
    
    #Set voltage output of a channel
    def set_channel(self, channel, voltage = 0, current = 1):        
        if voltage >=0:
            if ((voltage >= 0) and (voltage < 30)):
                self.powerSupplyDevice.write(":APPL CH{},{},{}".format(channel,voltage,current))      
                self.powerSupplyDevice.write(":SOUR:VOLT? (@{})".format(channel))
                response = float(self.powerSupplyDevice.read().strip())
                if (response != voltage):
                    print("RigolDP832 Error --> Voltage was set to {}, but response is {}".format(voltage, response))
            else:
                print("Keysight E36312A Error --> Voltage must be between 0 and 30 Volts, was {}".format(voltage))
        else:
            print(f"Keysight E36312A Error --> Not able to set channel{channel} voltage to {voltage}" )

                
    #Returns array of the 3 power supply voltages
    def measure_voltages(self):   
        self.powerSupplyDevice.write(":MEAS:VOLT? (@1,2,3)")
        response = (self.powerSupplyDevice.read().strip().split(","))
        for i in range(len(response)):
            response[i] = round(float(response[i]),3)
        return response
    
    def measure_currents(self):   
        self.powerSupplyDevice.write(":MEAS:CURR? (@1,2,3)")
        response = (self.powerSupplyDevice.read().strip().split(","))
        for i in range(len(response)):
            response[i] = round(float(response[i]),3)
        return response

    def measure(self):   
        onlist = []
        for chi in [1,2,3]:
            onlist.append(self.get_on_off(chi))
        resv = self.measure_voltages()   
        resi = self.measure_currents()   
        res = list(zip([1,2,3], onlist, resv,resi))
        return res

    #__INIT__#
    def __init__(self):
        self.ADDR = u'USB0::0x2A8D::0x1102::MY57212039::INSTR'
        self.gen = None
        self._ps_init()

if __name__ == "__main__":
    ps = PS_CTL()
    ps.set_channel(channel=1, voltage=3,current=3)
    ps.set_channel(channel=2, voltage=5,current=1)
    ps.set_channel(channel=3, voltage=0.91,current=0.5)
    res = ps.measure()   
    print (res)
    exit()
    ps.on(channels=[1])
    time.sleep(2)
    ps.on(channels=[1,2])
    ps.off(channels=[3])
    time.sleep(2)
    ps.on(channels=[1,2,3])
    #time.sleep(2)
    #for i in range(10):
    #    voltage = round(i*0.1,3)
    #    ps.set_channel(channel=3, voltage=voltage,current=0.5)
    #    time.sleep(2)

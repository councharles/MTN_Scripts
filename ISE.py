
from subprocess import *
import os


fname= "C:/Users/charleug/Desktop/config.txt"
fname1= "C:/Users/charleug/Desktop/config2.txt"
filepath = os.path.join("C:/Users/charleug/Desktop/", "config3.txt")
file = open(filepath, 'w+')

def addconfig(vlan):
    with open(fname1) as f2:
        content1 = f2.readlines()
        content1 = [x.strip() for x in content1]

    for eachline1 in content1:
        checkvlan1 = "vlan" in eachline1 and "voice" not in eachline1
        if (checkvlan1 == True ):
            vlansplit1 = eachline1.split("vlan")
            vlansplit1[1] = vlan
            eachline1 = vlansplit1[0] + "vlan " + vlansplit1[1]
        print(eachline1)
        file.write(eachline1 + '\n')
    file.write("!"+'\n')
    print("!"+'\n')

with open(fname) as f:
    content = f.readlines()
    content = [x.strip() for x in content]

for eachline in content:
    checkvlan = "access vlan" in eachline
    if (checkvlan == True):
        vlansplit = eachline.split("vlan")
        vlan = vlansplit[1]
    if (eachline =="!"):
        addconfig(vlan)
        eachline = ""
    print(eachline)
    file.write(eachline + '\n')

file.close()

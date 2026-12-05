from subprocess import *
from netmiko import *
import os
import time
import tempfile
import pywinauto



cmd = [ 'cmd', 'telnet 192.168.15.71']
ad = Popen(cmd,stdin=PIPE, stdout=PIPE, stderr=PIPE)
out = ad.communicate()[0]

print(out)

import getpass
import sys
import telnetlib

HOST = "localhost"
user = input("Enter your remote account: ")
password = getpass.getpass()

tn = telnetlib.Telnet(HOST)

tn.read_until("login: ")
tn.write(user + "\n")
if password:
    tn.read_until("Password: ")
    tn.write(password + "\n")

tn.write("ls\n")
tn.write("exit\n")

print (tn.read_all())

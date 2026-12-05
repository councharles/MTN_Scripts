import json
import os
import re
import time, datetime
from collections import OrderedDict

import io
import openpyxl
import xlsxwriter
from ncclient import manager
import pexpect
import sys
import paramiko
import base64
#m = paramiko.SSHClient()
#m.connect(hostname="192.168.20.21", username="charleug", password="@ositac2121")

home = os.path.dirname(sys.argv[0])

class logger:
    log=open(home+'/user_files/mylogs', 'w+')
    terminal = sys.stdout
    def write(self, message):
        self.terminal.write(message)
        self.log.write(message)
    def flush(self):pass

workbook = xlsxwriter.Workbook('kafayat.xlsx')
worksheet = workbook.add_worksheet('Result')
workbook.close()
wb = openpyxl.load_workbook('kafayat.xlsx')
sheet = wb['Result']

hostname="192.168.15.71"
username="dcn"
password= 'Challenges@1'

configip = open(home + "/user_files/configip").readlines()
configData = open(home + "/user_files/config1.txt").readlines()
credentiates = open(home + "/user_files/id.txt").readlines()

login_info = [x.strip() for x in credentiates]
dcnip = login_info[0].split(' ')[0]
dcn = login_info[0].split(' ')[1]
dcnpassw = login_info[0].split(' ')[2]
print(login_info[1].split('=')[1])
users1 = json.loads(login_info[1].split('=')[1],object_pairs_hook=OrderedDict)
users2 = json.loads(login_info[2].split('=')[1],object_pairs_hook=OrderedDict)
passwkeys = json.loads(login_info[3].split('=')[1])
userids = [users1, users2]
print(users1)

login = pexpect.spawn('ssh -l %s %s' % (dcn, dcnip), encoding='Windows-1252')
login.logfile_read = logger()
login.expect(':$|: $')
login.sendline(dcnpassw)
login.expect('~\$ $')
login.delaybeforesend = 0.5

def pingtest(each):
    try:
        login.sendline('ping ' + each)
        check = login.expect(['ms$|ms *$', 'alive'], timeout=15)
        if check ==1 or check == 0 : return 1
    except pexpect.TIMEOUT:
        print("TIMEOUT")
        return 2

def checklogin(usergroup, ip):
    while True:
        try:
            time.sleep(2)
            check = login.expect(
                ['#$|# *$|# *$', 'word:$|word: *$', 'gin:$|gin: $', 'name:$|name: $', '>$|> $', '~\$ $'],
                timeout=20)
            if check == 0: return 'ready'
            if check == 1:
                password(passwkeys, ip)
                login.sendline('\r')
            if check == 2 or check == 3:
                telnetuserlogin(usergroup)
                continue
            if check == 4:
                try:
                  login.sendline('enable')
                  login.expect('#$|# *$|# *$', timeout=5)
                except pexpect.TIMEOUT:
                    login.sendline('exit')

            if check == 5: return 'jumpbox'
            #print('am here again')

        except pexpect.TIMEOUT:
            login.sendcontrol('c')
            time.sleep(1)
            login.expect('~\$ *$')
            return 'jumpbox'



def telnetuserlogin(usergroup):
    for user, passw in usergroup.items():
        login.sendline(user)
        login.expect('word:$|word: $')
        login.sendline(passw)
        result = login.expect(['#$|# *$|# *$', 'gin:$|gin: $', 'name:$|name: $', '>$|> *$', '~\$ $'])
        if result == 0: 'ready'
        if result == 1 or result == 2 : continue
        if result == 4 : return 'jumpbox'
        if result == 3 :
            login.sendline('enable')
            login.expect('word:$| *$|word: *$')
            login.sendline(passw)
            return 'ready'


def password(passkeys, ip):
    telnetagain=False
    for pass_set in  passkeys:
        for passk in pass_set:
            login.sendline(passk)
            result = login.expect(['#$|# *$|# *$', 'word:$|word: $', '>$|> $', '~\$ $'])
            if result == 0: return 'ready'
            if result == 1: continue
            if result == 3:
                telnetagain = True
                break
            if result == 2:
                login.sendline('enable')
                time.sleep(2)
                telnetagain = False
                continue

        if telnetagain==True:
            login.sendline('telnet '+ ip)
            login.expect('word:$|word: $')

    login.expect('>$|> $')
    login.sendline('exit')
    return 'jumpbox'


def confignode(mylogfile):
    login.sendline('termin len 0')
    time.sleep(2)
    login.expect('#$|# *$|# *$')
    a =2
    for eachconfig in configData:
        a +=1
        mylogfile.seek(0,2)
        login.sendline(eachconfig)
        login.expect('#$|# *$|# *$')
        time.sleep(2)
        aaa=mylogfile.read()
        print(aaa)
        sh = sheet.max_row
        sheet.cell(row=sh, column=a).value =str(aaa)


    login.sendline('\r exit\n')
    time.sleep(2)
    login.expect('~\$ *$')
    wb.save('kafayat.xlsx')
    wb.close()


def runconfig():
    for each in configip:
        mylogfile = open(home+'/user_files/mylogs')
        each= re.split(' +|\t',each)[0]
        ssh = True
        done = False
        if pingtest(each)==1:
            for usergroup in userids:

                if done == True: break
                login.sendline('telnet ' + each)
                if checklogin(usergroup, each) == 'ready':
                    confignode(mylogfile)
                    ssh = False
                    done=True
                elif ssh:
                    for user, key in usergroup.items():
                        login.sendline('ssh -l %s %s' % (user,each))
                        try:
                            while True:
                                result = login.expect(['#$|# *$|# *$', '>$|> $', '~\$ $', 'word:$|word: *$'], timeout=10)
                                time.sleep(2)
                                if result == 0:
                                    confignode(mylogfile)
                                    done = True
                                    break

                                elif result == 1:
                                    login.sendline('enable')
                                elif result == 2:
                                    break
                                elif result == 3:
                                    login.sendline(key)
                        except pexpect.TIMEOUT:
                            login.sendcontrol('c')
                            time.sleep(1)
                            login.expect('~\$ *$')
                            done = True
                            break


                        print('Done %s'%done)
                        if done == True:
                            break
                if done == True: break
    login.closed





runconfig()















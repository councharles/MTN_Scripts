import os, sys
import datetime
import re

import win32gui

import openpyxl
import xlsxwriter
from pywinauto.application import Application
import time

workbook = xlsxwriter.Workbook('willa.xlsx')
worksheet = workbook.add_worksheet('Result')
workbook.close()
wb = openpyxl.load_workbook('willa.xlsx')
sheet = wb['Result']

home = os.path.dirname(sys.argv[0]).replace('\\','/')
ipData = open(home + "/user_files/debo_nodes.txt").readlines()
configData = open(home + "/user_files/debo_config.txt").readlines()
login = open(home+"/user_files/id.txt").readlines()
kafip = open(home+"/user_files/debo_nodes.txt").readlines()

#x931x11 #

login_info = [x.strip() for x in login]
username = login_info[0]
passw = login_info[1]
dcnip = login_info[2].split(' ')[0]
dcn = login_info[2].split(' ')[1]
dcnpass = login_info[2].split(' ')[2]
logdate = datetime.datetime.now().strftime('_%Y%m%d_%H%M%S')
logged=  home +'/Dashboard_Reports/Dashboard'+logdate+ '.log'
result=  home +'/Dashboard_Reports/Result'+logdate+ '.log'

print(home+"/user_files/config.txt  "  + logged)
#app = Application().Start(cmd_line = home +'/putty.exe -telnet '+dcnip+ ' -sessionlog '+ logged)
app = Application().Start(cmd_line=home + '/putty.exe -ssh ' + dcnip + ' -sessionlog ' + logged)
putty = app.Putty

time.sleep (2)
putty.TypeKeys(dcn)
time.sleep (1)
putty.TypeKeys("{ENTER}")
checklog = open(logged)
time.sleep(1)
putty.TypeKeys(dcnpass)
checklog.seek(0,2)
time.sleep(1)
putty.TypeKeys("{ENTER}")
time.sleep(1)
jumbox = checklog.readlines()[-1]
time.sleep(1)

checklog = open(logged, 'r')
window = Application.window(putty)

ip_info = [x.strip() for x in ipData]
config_info = [x.strip() for x in configData]
kafdata = [x.strip() for x in kafip]

def checkcom(ipstring):
    resultlog = open(result, 'a+')
    a = 1
    while True:
        a=+1
        kaf = checklog.read()
        print('kkkk  '+ kaf)
        time.sleep(1)
        if kaf.__contains__('Connection refused'):
            resultlog.write('Refused Telnet for ' +ipstring +'\n')
            return 2
        time.sleep(1)
        if kaf.endswith('word: ')or kaf.endswith('word:'):  return passwords(ipstring)
        if kaf.endswith('# ') or kaf.endswith('#') or kaf.endswith('>') or kaf.endswith('$') or kaf.endswith('name: '):   return 1
        if (kaf.__contains__('Trying') or kaf.__contains__('...')) and a>=4:
            print('hhhhh')
            resultlog.write(kaf + ' for '+ ipstring + '\n')
            putty.TypeKeys('^c'+'{ENTER}')
            time.sleep(1)
            return 2
def waitforssh(string):
    resultlog = open(result, 'a+')
    a = 1
    while True:
        kaf = checklog.read()
        time.sleep(1)
        if  kaf.endswith(string):
            print(kaf)
            resultlog.write(kaf)
            return 1
        if kaf.__contains__('Connection refused'):
            print(kaf)
            resultlog.write(kaf)
            return 2
        else:
            time.sleep(10)
            print(kaf + 'uuuu')
            resultlog.write(kaf)
            a+=1
            if a >=2:
                putty.TypeKeys('^c' + '{ENTER}')
                time.sleep(2)
                return 2

def wait4user(ipstring):
    resultlog = open(result, 'a+')
    while True:
        kaf = checklog.read()
        time.sleep(1)

        if kaf.endswith('name: ') or kaf.endswith('ogin: '):
            print(kaf)
            resultlog.write('...Trying a login User_ID \n')
            return 1
        if kaf.endswith('word: ') or kaf.endswith('word:'):
            resultlog.write('...Trying a Login Password \n')
            return 4
        if kaf.endswith(jumbox):
            print(kaf)
            resultlog.write(ipstring + ' Authentication failed \n')
            return 2

        if (kaf.endswith('#') or kaf.endswith('# ')) and not kaf.endswith(jumbox):
            resultlog.write(kaf)
            print(kaf)
            return 3

        if (kaf.endswith('>') or kaf.endswith('> ')):
            tryenablepass(ipstring)
            return 3


def wait4(string):
    check = open(logged)
    a = 0
    while True:
        a += 1
        time.sleep(1)
        kaf = check.read()
        time.sleep(2)
        #if re.search(string+ '$|'+string+ ' +$|', kaf) is not None:
        if kaf.endswith(string) or kaf.endswith(string + ' '):
            print("seen")
            return 1
        print('waiting for {} {}'.format(string, a))


def wait5():
    resultlog = open(result, 'a+')
    while True:
        kaf = checklog.read()
        time.sleep(1)

        if kaf.endswith('>')or kaf.endswith('> '):
            resultlog.write(kaf)
            print(kaf)
            return 2

        if kaf.endswith('#') or kaf.endswith('# '):
            resultlog.write(kaf)
            print(kaf)
            return 3

        if kaf.endswith('word:') or kaf.endswith('word: '):
            resultlog.write(kaf)
            print(kaf)
            return 5


def confirmping():
    resultlog = open(result, 'a+')
    while True:
        kafr = checklog.read()
        if '!!!' in kafr:
            kafr = kafr.strip('dcn@iky-smarts-sec #')
            print(kafr)
            resultlog.write(kafr)
            return 1
        else:
            print(kafr)
            resultlog.write(kafr)
            return 2

def pingminitest(ipstring, vrf):
    putty.TypeKeys('ping {SPACE} vrf {SPACE}' + vrf +'{SPACE}' + ipstring)
    time.sleep(1)
    checklog.seek(0, 2)
    putty.TypeKeys("{ENTER}")
    time.sleep(2)
    ass1 = confirmping()
    if ass1 == 1: return 1
    if ass1 == 2: return 2

def tryuserpass (ipstring):
    resultlog = open(result, 'a+')
    users = { 'charleug' : 'Ositac2121','admin' : 'MTN!pc0nN3c7',  'cisco' : 'cisco'}

    while True:
        for user, pas in users.items():
            putty.TypeKeys(user)
            putty.TypeKeys("{ENTER}")
            time.sleep(1)
            putty.TypeKeys(pas)
            time.sleep(1)
            checklog.seek(0, 2)
            putty.TypeKeys("{ENTER}")
            time.sleep(1)
            ass = wait4user(ipstring)
            if ass == 1: continue
            if ass == 2: return 2
            if ass == 3: return 1
        resultlog.write('Available Login Details not works for '+ ipstring +'\n')
        return 1


def passwords(ipstring):
    passw = [ 'cisco1', '%entury', 'B0nus','W1nner', 'challenge','cisco']
    time.sleep(1)
    while True:
        for pas in passw:
            putty.TypeKeys(pas)
            time.sleep(1)
            putty.TypeKeys("{ENTER}")
            checklog.seek(0, 2)
            time.sleep(1)
            ass = wait4user(ipstring)
            if ass == 3 or ass == 1: return 5
            if ass == 2: return 2
            if ass == 4: continue


def tryenablepass (ipstring):
    passw = ['W1nner', 'Ositac2121', 'cisco' , 'cisco1', '%entury', 'B0nus', 'challenge']
    while True:
        for pas in passw:
            kaf = checklog.read()
            if (kaf.endswith('#') or kaf.endswith('# ')) and not kaf.endswith(jumbox): return 1
            putty.TypeKeys('enable')
            putty.TypeKeys("{ENTER}")
            time.sleep(1)
            putty.TypeKeys(pas)
            print(pas)
            time.sleep(1)
            checklog.seek(0, 2)
            putty.TypeKeys("{ENTER}")
            time.sleep(1)
            ass = wait5()
            if ass == 2: continue
            if ass == 3: return 1




def debo(vrf):
    putty.TypeKeys('ssh {SPACE} -l {SPACE} ' + username + '{SPACE}' + '192.168.20.19')
    putty.TypeKeys("{ENTER}")
    time.sleep(1)
    putty.TypeKeys("yes")
    putty.TypeKeys("{ENTER}")
    time.sleep(1)
    putty.TypeKeys(passw)
    putty.TypeKeys("{ENTER}")
    time.sleep(1)
    for each in ip_info:
        pingminitest(each,vrf)
        if each is not None:
            putty.TypeKeys('telnet {SPACE} vrf {SPACE}' + vrf +'{SPACE}' + each.split(' ')[0])
            putty.TypeKeys ("{ENTER}")
            ass = tryuserpass(each)
            if ass == 1:
                tryuserpass(each)
                for each1 in config_info:
                    if each1 is not None:
                        time.sleep(1)
                        wait4('#')
                        eachcom = each1.replace(' ', '{SPACE}')
                        putty.TypeKeys (eachcom +"{ENTER}" )
                        time.sleep(1)

                putty.TypeKeys('exit {SPACE} {ENTER}')
                time.sleep(1)

def willa():
    for each2 in config_info:
        wait4(jumbox)
        sh = sheet.max_row +1
        each1 = each2.split('\t')
        putty.TypeKeys('ssh {SPACE} -l {SPACE} ' + username + '{SPACE}' + each1[0])
        putty.TypeKeys("{ENTER}")
        time.sleep(1)
        wait4(': ')
        #putty.TypeKeys("yes")
        #putty.TypeKeys("{ENTER}")
        #time.sleep(1)
        putty.TypeKeys(passw)
        putty.TypeKeys("{ENTER}")
        time.sleep(1)
        if each1[1] is not None:
            time.sleep(1)
            wait4('#')
            checklog.seek(0, 2)
            time.sleep(1)
            eachco = "sh run int " + each1[1]
            eachcom = eachco.replace(' ', '{SPACE}').replace('\t', '{SPACE}' )
            putty.TypeKeys(eachcom + "{ENTER}")
            time.sleep(1)
            wait4('#')
            outm = checklog.readlines()
            desc = each1[1] + ' Not On PE'
            bandw ='no qos'
            shut= 'Interface Not Found' if 'No such configuration' in outm[3]  else 'active'
            for out in outm:

                if ('service-policy input' in out):
                    bandw=out
                if ('description' in out):
                    desc=out.replace('description ', '')
                if ('shutdown' in out):
                    shut='suspended'
            print(desc + bandw + shut)
            sheet.cell(row=sh, column=1).value = desc
            sheet.cell(row=sh, column=2).value = bandw
            sheet.cell(row=sh, column=3).value = shut
            wb.save('willa.xlsx')
            wb.close()

            print('\n'+'\n')

        putty.TypeKeys('exit {SPACE} {ENTER}')
        time.sleep(1)



#debo('dcn')
willa()
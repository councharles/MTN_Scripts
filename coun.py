import json
import os, sys
import openpyxl
import datetime
import xlsxwriter
from pywinauto.application import Application
import time
import re

workbook = xlsxwriter.Workbook('weekly_report.xlsx')
worksheet = workbook.add_worksheet('Result')
workbook.close()
wb = openpyxl.load_workbook('weekly_report.xlsx')
sheet = wb['Result']


home = os.path.dirname(sys.argv[0]).replace('\\','/')
nexus = open(home + "/user_files/config1.txt", encoding="utf8").readlines()[0:8]
pe = open(home + "/user_files/config1.txt", encoding="utf8").readlines()[9:20]
ios = open(home + "/user_files/config1.txt", encoding="utf8").readlines()[21:]
login = open(home + "/user_files/id.txt").readlines()
ips = open(home + "/user_files/mynodes").readlines()

# x931x11 #

login_info = [x.strip() for x in login]
dcnip = login_info[0].split(' ')[0]
dcn = login_info[0].split(' ')[1]
dcnpass = login_info[0].split(' ')[2]
logdate = datetime.datetime.now().strftime('_%Y%m%d_%H%M%S')
logged = home + '/Dashboard_Reports/Dashboard' + logdate + '.log'
result = home + '/Dashboard_Reports/Result' + logdate + '.log'

print(home + "/user_files/config.txt  " + logged)
app = Application().start(cmd_line=home + '/putty.exe -ssh ' + dcnip + ' -sessionlog ' + logged)
putty = app.Putty
putty.wait('ready')
def waittillready():
    while os.path.isfile(logged)==False:
        time.sleep(4)
        print('waiting for putty file')
    print("file seen")
    return 1

time.sleep(waittillready())
checklog = open(logged)

def wait4(string):
    check = open(logged)
    a = 0
    while True:
        a += 1
        time.sleep(1)
        kaf = check.readlines()[-1]
        time.sleep(2)
        if re.search(string+ '$|'+string+ ' +$|', kaf) is not None:
            # if kaf.endswith(string) or kaf.endswith(string + ' '):
            print("seen")
            return 1
        print('waiting for' +string + ' ' + a)


putty.TypeKeys(dcn)
putty.TypeKeys("{ENTER}")
time.sleep(1)
wait4("Password: ")
putty.TypeKeys(dcnpass)
time.sleep(1)
putty.TypeKeys("{ENTER}")

time.sleep(1)
wait4("$")
time.sleep(1)
jumbox = checklog.readlines()[-1]
users1 = json.loads(login_info[1].split('=')[1])
users2 = json.loads(login_info[2].split('=')[1])
passenable = json.loads(login_info[3].split('=')[1])
userids = [users1, users2]

def checkcom(ipstring):
    resultlog = open(result, 'a+')
    a = 0
    while True:
        a += 1
        kaf = checklog.read()
        print(str(a) + ' attempt for  ' + kaf)
        time.sleep(1)
        if kaf.endswith(jumbox):
            resultlog.write('Refused Telnet for ' + ipstring + '\n')
            time.sleep(1)
            sh = sheet.max_row
            sheet.cell(row=sh, column=2).value = 'Refused Telnet for ' + ipstring
            return 5
        time.sleep(1)
        if (kaf.endswith('word: ') or kaf.endswith('word:')) and 'c' not in ipstring :  return passwords(ipstring)
        if (kaf.endswith('word: ') or kaf.endswith('word:')) and 'c' in ipstring: return passwords(ipstring)
        if kaf.endswith('# ') or kaf.endswith('#') or kaf.endswith('> ') or kaf.endswith('>') or kaf.endswith(
            '$') or kaf.endswith('$ ') or kaf.endswith('name: ') or kaf.endswith('name:') or kaf.endswith('ogin:') or kaf.endswith('ogin: '):   return 1
        if kaf.endswith('...') and a >= 10:
            print('Abort trying ' + ipstring)
            resultlog.write('Abort trying ' + ipstring + '\n')
            putty.TypeKeys('^c' + '{ENTER}')
            time.sleep(1)
            return 2
        wb.save('weekly_report.xlsx')
        wb.close()


def wait4hash():
    check = open(logged)
    a = 0
    while True:
        a+=1
        time.sleep(1)
        kaf = check.read()
        time.sleep(2)
        if re.search('#$|# +$|'+jumbox + ' +$', kaf) is not None:
        #if kaf.endswith(jumbox + ' ') or kaf.endswith(jumbox):
            print(kaf)
            return 1
        print('waiting for # ' + kaf)
        if a > 10 : return 1


def waitforssh(string):
    resultlog = open(result, 'a+')
    a = 1
    while True:
        kaf = checklog.read()
        time.sleep(1)
        if kaf.endswith(string) or kaf.endswith(string+' '):
            print(kaf)
            resultlog.write(kaf)
            return 1
        if kaf.__contains__('Connection refused') or kaf.endswith(jumbox):
            print(kaf)
            resultlog.write(kaf)
            return 2
        if a >= 10:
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

def wait4pass():
    resultlog = open(result, 'a+')
    while True:
        kaf = checklog.read()
        time.sleep(1)
        if (kaf.endswith('>') or kaf.endswith('> '))and not kaf.endswith(jumbox) :
            resultlog.write(kaf)
            print(kaf)
            return 2

        if (kaf.endswith('#') or kaf.endswith('# ')) and not kaf.endswith(jumbox):
            resultlog.write(kaf)
            print(kaf)
            return 1

def confirmping():
    resultlog = open(result, 'a+')
    while True:
        kafr = checklog.read()
        if 'alive' in kafr:
            kafr = kafr.strip('dcn@iky-smarts-sec #')
            print(kafr)
            resultlog.write(kafr)
            sh = sheet.max_row
            sheet.cell(row=sh+1, column=1).value = kafr
            return 1
        if 'answer' in kafr:
            print(kafr)
            resultlog.write(kafr)
            sh = sheet.max_row
            sheet.cell(row=sh+1, column=1).value = kafr
            return 2
        wb.save('weekly_report.xlsx')
        wb.close()

def pingminitest(ipstring):
    putty.TypeKeys('ping{SPACE}' + ipstring)
    time.sleep(1)
    checklog.seek(0, 2)
    putty.TypeKeys("{ENTER}")
    time.sleep(2)
    ass1 = confirmping()
    if ass1 == 1: return 1
    if ass1 == 2: return 2


def tryuserpass(ipstring, usersid):
    resultlog = open(result, 'a+')
    if (checklog.read().endswith('#') or checklog.read().endswith('# ') )and checklog.read (jumbox): return 2
    #users = {'charleug': 'Ositac2121', 'admin': 'MTN!pc0nN3c7', 'cisco': 'cisco'}
    for user, pas in usersid.items():
        putty.TypeKeys(user)
        putty.TypeKeys("{ENTER}")
        time.sleep(1)
        wait4('word:')
        putty.TypeKeys(pas)
        time.sleep(1)
        putty.TypeKeys("{ENTER}")
        time.sleep(1)
        ass = wait4user(ipstring)
        if ass == 1: continue
        if ass == 2: return 2
        if ass == 3: return 1

    if usersid == users2:
        resultlog.write('Available Login Details not working for ' + ipstring + '\n')
        sh = sheet.max_row
        sheet.cell(row=sh, column=2).value = 'Available Login Details not working for ' + ipstring
        wb.save('weekly_report.xlsx')
        wb.close()
        return 10
    return 10


def passwords(ipstring):
    resultlog = open(result, 'a+')
    time.sleep(1)
    for pas in passenable:
        putty.TypeKeys(pas)
        time.sleep(1)
        putty.TypeKeys("{ENTER}")
        checklog.seek(0, 2)
        time.sleep(1)
        ass = wait4user(ipstring)
        if ass == 3: return 2
        if ass == 2: return 5
        if ass == 4: continue

    resultlog.write('Available Login Details not working for ' + ipstring + '\n')
    sh = sheet.max_row
    sheet.cell(row=sh, column=2).value = 'Available Login Details not working for ' + ipstring
    wb.save('weekly_report.xlsx')
    wb.close()
    return 10



def tryenablepass(ipstring):
    resultlog = open(result, 'a+')

    for pas in passenable:
        time.sleep(1)
        kaf = checklog.read()
        if (kaf.endswith('#') or kaf.endswith('# ')) and not kaf.endswith(jumbox): return 1
        else:
            putty.TypeKeys('enable')
            putty.TypeKeys("{ENTER}")
            time.sleep(1)
            putty.TypeKeys(pas)
            time.sleep(1)
            checklog.seek(0, 2)
            putty.TypeKeys("{ENTER}")
            time.sleep(1)
            ass = wait4pass()
            if ass == 2: continue
            if ass == 1: return 1
    resultlog.write('Available Config Access not working for ' + ipstring + '\n')
    sh = sheet.max_row
    sheet.cell(row=sh, column=2).value = 'Available Config Access not working for ' + ipstring

def checkconfigData():
    asss = checklog.read()
    configData = []
    print(asss + 'xxxxxx')
    if re.search('Cisco Nexus', asss) is not None:
        configData = nexus
    elif re.search('RP/0/RSP0/CPU0:', asss) is not None:
        configData = pe
    else:
        configData = ios
    return configData

def connectnode():
    resultlog = open(result, 'a+')
    brkout = False
    time.sleep(1)
    for each in ips:
        wait4(jumbox)
        if each is not None:
            checklog.seek(0, 2)
            if  pingminitest(each.split(' ')[0]) == 1:  # ping test:
                for usersid in userids:
                    putty.TypeKeys('telnet {SPACE}' + each.split(' ')[0])
                    time.sleep(2)
                    putty.TypeKeys("{ENTER}")
                    time.sleep(1)
                    ass = checkcom(each)
                    if ass == 1:
                        # try user/pass
                        ass1 = tryuserpass(each, usersid)
                        if ass1 == 1:
                            a = 2
                            if checklog.read().endswith('>') or checklog.read().endswith('> '):  tryenablepass(each)
                            for each1 in checkconfigData():
                                    time.sleep(1)
                                    checklog.seek(0, 2)
                                    node = checklog.read()
                                    if each1 is not None:
                                        a += 1
                                        eachcom = each1.replace(' ', '{SPACE}')
                                        putty.TypeKeys(eachcom)
                                        putty.TypeKeys("{ENTER}")
                                        time.sleep(1)
                                        wait4('#')
                                        kaf = checklog.read().replace(node,'')
                                        time.sleep(1)
                                        if 'int'.lower() in eachcom.lower():
                                            sh = sheet.max_row
                                            sheet.cell(row=sh, column=a).value = interface(kaf)

                                        else:
                                            resultlog.write(kaf + '\n')
                                            time.sleep(1)
                                            sh = sheet.max_row
                                            sheet.cell(row=sh, column=a).value = kaf
                                            time.sleep(1)
                                            print(kaf)
                            wb.save('weekly_report.xlsx')
                            wb.close()
                            checklog.seek(0, 2)
                            putty.TypeKeys('exit {SPACE} {ENTER}')
                            time.sleep(1)
                            brkout = True
                        if ass1 == 2:
                            sh = sheet.max_row
                            sheet.cell(row=sh, column=2).value = 'Available Login Details not working for ' + each
                            wb.save('weekly_report.xlsx')
                            wb.close()
                            brkout = True

                    if ass == 2:
                        a = 2
                        for each1 in checkconfigData():
                                time.sleep(1)
                                checklog.seek(0, 2)
                                node = checklog.read()
                                if each1 is not None:
                                    a += 1
                                    eachcom = each1.replace(' ', '{SPACE}')
                                    putty.TypeKeys(eachcom)
                                    putty.TypeKeys("{ENTER}")
                                    time.sleep(1)
                                    wait4('#')
                                    kaf = checklog.read().replace(node,'')
                                    time.sleep(1)
                                    if 'int'.lower() in eachcom.lower():
                                        sh = sheet.max_row
                                        sheet.cell(row=sh, column=a).value = interface(kaf)
                                    else:
                                        resultlog.write(kaf + '\n')
                                        time.sleep(1)
                                        sh = sheet.max_row
                                        sheet.cell(row=sh, column=a).value = kaf
                                        time.sleep(1)
                                        print(kaf)
                        wb.save('weekly_report.xlsx')
                        wb.close()
                        checklog.seek(0, 2)
                        putty.TypeKeys('exit {SPACE} {ENTER}')
                        time.sleep(1)
                        brkout = True

                    if ass == 5:
                        time.sleep(1)
                        each = each.split(' ')[0]
                        for user, pas in usersid.items():
                            checklog.seek(0, 2)
                            time.sleep(1)
                            putty.TypeKeys('ssh {SPACE} -l {SPACE} ' + user + '{SPACE}' + each)
                            putty.TypeKeys("{ENTER}")
                            time.sleep(1)
                            if  wait4('word:') == 1:
                                time.sleep(1)
                                putty.TypeKeys(pas)
                                putty.TypeKeys("{ENTER}")
                                time.sleep(1)
                                each = each + 'c'
                                if checkcom(each) == 1:
                                    each = each.strip('c')
                                    time.sleep(1)
                                    kf = checklog.read()
                                    if kf.endswith('>') or kf.endswith('> '):  tryenablepass(each)
                                    b = 2
                                    data = checkconfigData()
                                    for each1 in data:
                                        checklog.seek(0, 2)
                                        if each1 is not None:
                                            b += 1
                                            eachcom = each1.replace(' ', '{SPACE}')
                                            putty.TypeKeys(eachcom)
                                            putty.TypeKeys("{ENTER}")
                                            time.sleep(1)
                                            wait4('#')
                                            kaf = checklog.read()
                                            time.sleep(1)
                                            if 'int'.lower() in eachcom.lower():
                                                sh = sheet.max_row
                                                sheet.cell(row=sh, column=b).value = interface(kaf)

                                            else:
                                                resultlog.write(kaf + '\n')
                                                time.sleep(1)
                                                sh = sheet.max_row
                                                sheet.cell(row=sh, column=b).value = kaf
                                                time.sleep(1)
                                                print(kaf)
                                wb.save('weekly_report.xlsx')
                                wb.close()
                                checklog.seek(0, 2)
                                putty.TypeKeys('exit {SPACE} {ENTER}')
                                time.sleep(1)
                                brkout = True
                                break
                    else:
                        sh = sheet.max_row
                        sheet.cell(row=sh, column=2).value = 'Refuse SSH for '+ each
                        wb.save('weekly_report.xlsx')
                        wb.close()
                        brkout = True
                        break

                    if brkout == True: break



def interface(interf):
    data = interf.split('resets')
    dataout = ''
    for each1 in data:
        if 'down' not in each1:
            eachin1 = each1.split('\n')
            for each2 in eachin1:
                rel,crc,col = False,False,False
                if 'reliability' in each2:
                    eachin2 = each2.split()
                    if int(eachin2[1].split('/')[0]) <= 240 or int(eachin2[3].split('/')[0]) >= 200 or int(eachin2[5].split('/')[0]) >= 200:
                        #print(each2)
                        rel=True

                if 'CRC'.lower() in each2.lower():
                    eachin2 = each2.split()
                    if int(eachin2[0])> 10 or int(eachin2[3])>10 or int(eachin2[5])>10 or int(eachin2[7])>10 or int(eachin2[9])>10:
                        #print(each2)
                        crc = True

                if 'collision'.lower() in each2.lower():
                    eachin2 = each2.split()
                    if int(eachin2[0]) > 10 or int(eachin2[3]) > 10 or int(eachin2[5]) >10:
                        #print(each2)
                        col = True

                if (rel == True or crc == True or col == True):
                    each4 = eachin1[1] + '\n' + eachin1[3] + '\n' + each2
                    dataout += '\n' + each4
    return dataout




connectnode()

# debo()

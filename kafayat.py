import datetime
import os
import re
import sys
import time
import openpyxl
import xlsxwriter

from pywinauto.application import Application

workbook = xlsxwriter.Workbook('kafayat.xlsx')
worksheet = workbook.add_worksheet('Result')
workbook.close()
wb = openpyxl.load_workbook('kafayat.xlsx')
sheet = wb['Result']


home = os.path.dirname(sys.argv[0])
ipData = open(home + "/user_files/config.txt").readlines()
#configData = open(home + "/user_files/kafconfig1.txt").read()
configData = open(home + "/user_files/config1.txt").readlines()

login = open(home + "/user_files/id.txt").readlines()
kafip = open(home + "/user_files/kafip.txt").readlines()

# x931x11 #

login_info = [x.strip() for x in login]
username = login_info[0]
passw = login_info[1]
dcnip = login_info[2].split(' ')[0]
dcn = login_info[2].split(' ')[1]
dcnpass = login_info[2].split(' ')[2]
logdate = datetime.datetime.now().strftime('_%Y%m%d_%H%M%S')
logged = home + '/Dashboard_Reports/Dashboard' + logdate + '.log'
result = home + '/Dashboard_Reports/Result' + logdate + '.log'

print(home + "/user_files/config.txt  " + logged)
app = Application().Start(cmd_line=home + 'putty -ssh ' + dcnip + ' -sessionlog ' + logged)
putty = app.Putty
def waittillready():
    while os.path.isfile(logged)==False:
        time.sleep(4)
        print('waiting for putty file')
    print("file seen")
    return 1

time.sleep(waittillready())
putty.Wait('ready')
time.sleep(1)
putty.TypeKeys(dcn)
putty.TypeKeys("{ENTER}")
time.sleep(1)
checklog = open(logged)
time.sleep(1)
putty.TypeKeys(dcnpass)
checklog.seek(0,2)
time.sleep(1)
putty.TypeKeys("{ENTER}")
time.sleep(1)
jumbox = checklog.readlines()[-1]
time.sleep(1)

ip_info = [x.strip() for x in ipData]
config_info = [x.strip() for x in configData]
kafdata = [x.strip() for x in kafip]

#users1 = {'charleug@mtnnigeria.net': 'Ositac2121', 'admin': 'MTN!pc0nN3c7', 'cisco': 'cisco'}
users1 = {'charleug': 'Ositac2211', 'admin': 'MTN!pc0nN3c7', 'cisco': 'cisco'}
users2 = {'admin': '%entury', 'admin': 'W1nner', 'cisco1': 'cisco1'}
userids = [users1, users2]

passw0 = ['cisco1', '%entury', 'B0nus']
passw1 = ['W1nner', 'challenge', 'cisco']
passet = [passw0,passw1]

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
        if (kaf.endswith('word: ') or kaf.endswith('word:')) and 'c' in ipstring:
            putty.TypeKeys(passw)
            putty.TypeKeys("{ENTER}")
            return 1
        if kaf.endswith('# ') or kaf.endswith('#') or kaf.endswith('> ') or kaf.endswith('>') or kaf.endswith(
            '$') or kaf.endswith('$ ') or kaf.endswith('name: ') or kaf.endswith('name:') or kaf.endswith('ogin:') or kaf.endswith('ogin: '):   return 1
        if (kaf.__contains__('Trying') or kaf.__contains__('...')) and a >= 10:
            print('Abort trying ' + ipstring)
            resultlog.write('Abort trying ' + ipstring + '\n')
            putty.TypeKeys('^c' + '{ENTER}')
            time.sleep(1)
            return 2
        wb.save('kafayat.xlsx')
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
        #if checklog.read().endswith(jumbox + ' '):
            print(kaf)
            return 1
        print('waiting for # ' + kaf)
        if a > 10 : return 1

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

        if (kaf.endswith('>') or kaf.endswith('> ')): return tryenablepass(ipstring)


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
        wb.save('kafayat.xlsx')
        wb.close()

def pingminitest(ipstring):
    #putty.TypeKeys('usr/sbin/ping{SPACE}' + ipstring)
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
    #users = {'charleug': 'Ositac2211', 'admin': 'MTN!pc0nN3c7', 'cisco': 'cisco'}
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
        wb.save('kafayat.xlsx')
        wb.close()
        return 10
    return 10


def passwords(ipstring, usersid):
    resultlog = open(result, 'a+')
    time.sleep(1)
    for user, pas in usersid.items():
        putty.TypeKeys(pas)
        time.sleep(1)
        putty.TypeKeys("{ENTER}")
        checklog.seek(0, 2)
        time.sleep(1)
        ass = wait4user(ipstring)
        if ass == 3: return 2
        if ass == 2: return 5
        if ass == 4: continue
    if usersid == users2:
        resultlog.write('Available Login Details not working for ' + ipstring + '\n')
        sh = sheet.max_row
        sheet.cell(row=sh, column=2).value = 'Available Login Details not working for ' + ipstring
        wb.save('kafayat.xlsx')
        wb.close()
        return 10
    return 10


def tryenablepass(ipstring):
    passw = ['Ositac2211','W1nner',  'cisco', 'cisco1', '%entury', 'B0nus', 'challenge']
    resultlog = open(result, 'a+')

    for pas in passw:
        if (checklog.read().endswith('#') or checklog.read().endswith('# ')) is not checklog.read().endswith(jumbox):return 1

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


def connectnode():
    resultlog = open(result, 'a+')
    time.sleep(1)
    print(jumbox + "i love this")
    for each in kafdata:
        wait4(jumbox)
        if each != '' and pingminitest(each.split(' ')[0]) == 1:  # ping test:
            for usersid in userids:
                putty.TypeKeys('telnet {SPACE}' + each.split(' ')[0])
                time.sleep(2)
                checklog.seek(0, 2)
                putty.TypeKeys("{ENTER}")
                time.sleep(1)
                ass = checkcom(each)
                if ass == 1:
                    # try user/pass
                    ass1 = tryuserpass(each, usersid)
                    if ass1 == 1:
                        b = 1
                        if checklog.read().endswith('>') or checklog.read().endswith('> '):  tryenablepass(each)
                        for each1 in config_info:
                            b +=1
                            time.sleep(2)
                            checklog.seek(0, 2)
                            if each1 is not None:
                                if 'community' in each1:
                                    eachcom = each1.replace(' ', '{SPACE}')
                                    putty.TypeKeys(eachcom)
                                    time.sleep(1)
                                    checklog.seek(0, 2)
                                    putty.TypeKeys("{ENTER}")
                                    wait4('#')
                                    kaf = checklog.read()
                                    resultlog.write(kaf + ' \n')
                                    time.sleep(1)
                                    sh = sheet.max_row
                                    sheet.cell(row=sh, column=2).value = kaf
                                    time.sleep(1)
                                    print(kaf)
                                else:
                                    eachcom = each1.replace(' ', '{SPACE}')
                                    putty.TypeKeys(eachcom)
                                    putty.TypeKeys("{ENTER}")
                                    time.sleep(2)
                                    wait4('#')
                                    kaf = checklog.read()
                                    resultlog.write(kaf + ' \n')
                                    time.sleep(1)
                                    print(kaf)
                        wb.save('kafayat.xlsx')
                        wb.close()
                        checklog.seek(0, 2)
                        putty.TypeKeys('exit {SPACE} {ENTER}')
                        time.sleep(1)
                        break
                    if ass1 == 2:
                        sh = sheet.max_row
                        sheet.cell(row=sh, column=2).value = 'Available Login Details not working for ' + each
                        wb.save('kafayat.xlsx')
                        wb.close()
                        break

                elif ass == 5:
                    time.sleep(2)
                    putty.TypeKeys('ssh {SPACE} -l {SPACE} ' + username + '{SPACE}' + each.split(' ')[0])
                    putty.TypeKeys("{ENTER}")
                    time.sleep(1)
                    if waitforssh('yes/no)?') == 1:
                        time.sleep(1)
                        putty.TypeKeys("yes")
                        putty.TypeKeys("{ENTER}")
                        time.sleep(2)
                        putty.TypeKeys(passw)
                        putty.TypeKeys("{ENTER}")
                        time.sleep(1)
                        each = each + 'c'
                        if checkcom(each) == 1:
                            each = each.strip('c')
                            if checklog.read().endswith('>') or checklog.read().endswith('> '):  tryenablepass(each)
                            for each1 in config_info:
                                checklog.seek(0, 2)
                                a = 1
                                if each1 is not None:
                                    a+=1
                                    if 'community' in each1:
                                        eachcom = each1.replace(' ', '{SPACE}')
                                        putty.TypeKeys(eachcom)
                                        putty.TypeKeys("{ENTER}")
                                        time.sleep(1)
                                        wait4('#')
                                        kaf = checklog.read()
                                        time.sleep(1)
                                        resultlog.write(kaf + ' \n')
                                        time.sleep(1)
                                        sh = sheet.max_row
                                        sheet.cell(row=sh, column=a).value =kaf
                                        time.sleep(1)
                                        print(kaf)
                                    else:
                                        eachcom = each1.replace(' ', '{SPACE}')
                                        putty.TypeKeys(eachcom)
                                        putty.TypeKeys("{ENTER}")
                                        time.sleep(1)
                                        wait4('#')
                                        kaf = checklog.read()
                                        resultlog.write(kaf+ ' \n')
                                        time.sleep(1)
                                        print(kaf)
                        wb.save('kafayat.xlsx')
                        wb.close()
                        checklog.seek(0, 2)
                        putty.TypeKeys('exit {SPACE} {ENTER}')
                        time.sleep(1)
                        break
                    else:
                        sh = sheet.max_row
                        sheet.cell(row=sh, column=3).value = 'Refuse SSH for '+ each
                        wb.save('kafayat.xlsx')
                        wb.close()

def connectnode71():

    time.sleep(1)
    print(jumbox + "i love this")
    for each in kafdata:
        wait4(jumbox)
        if each != '' and pingminitest(each.split(' ')[0]) == 1:  # ping test:
            resultlog = open(each, 'a+')
            for usersid in userids:
                putty.TypeKeys('telnet {SPACE}' + each.split(' ')[0])
                time.sleep(2)
                checklog.seek(0, 2)
                putty.TypeKeys("{ENTER}")
                time.sleep(1)
                ass = checkcom(each)
                if ass == 1:
                    # try user/pass
                    ass1 = tryuserpass(each, usersid)
                    if ass1 == 1:
                        b = 1
                        for each1 in config_info:
                            b +=1
                            time.sleep(2)
                            checklog.seek(0, 2)
                            if each1 is not None:
                                if 'community' in each1:
                                    eachcom = each1.replace(' ', '{SPACE}')
                                    putty.TypeKeys(eachcom)
                                    time.sleep(1)
                                    checklog.seek(0, 2)
                                    putty.TypeKeys("{ENTER}")
                                    wait4('#')
                                    kaf = checklog.read()
                                    resultlog.write(kaf + ' \n')
                                    time.sleep(1)
                                    sh = sheet.max_row
                                    sheet.cell(row=sh, column=2).value = kaf
                                    time.sleep(1)
                                    print(kaf)
                                else:
                                    eachcom = each1.replace(' ', '{SPACE}')
                                    putty.TypeKeys(eachcom)
                                    putty.TypeKeys("{ENTER}")
                                    time.sleep(2)
                                    wait4('#')
                                    kaf = checklog.read()
                                    resultlog.write(kaf + ' \n')
                                    time.sleep(1)
                                    #sh = sheet.max_row
                                    #sheet.cell(row=sh, column=b).value = kaf
                                    print(kaf)
                        #wb.save('kafayat.xlsx')
                        #wb.close()
                        checklog.seek(0, 2)
                        putty.TypeKeys('exit {SPACE} {ENTER}')
                        time.sleep(1)
                        break
                    if ass1 == 2:
                        #sh = sheet.max_row
                        #sheet.cell(row=sh, column=2).value = 'Available Login Details not working for ' + each
                        #wb.save('kafayat.xlsx')
                        #wb.close()
                        resultlog.write('Available Login Details not working for ' + each + ' \n')
                        break

                elif ass == 5:
                    time.sleep(2)
                    putty.TypeKeys('ssh {SPACE} -l {SPACE} ' + username + '{SPACE}' + each.split(' ')[0])
                    putty.TypeKeys("{ENTER}")
                    time.sleep(1)

                    putty.TypeKeys(passw)
                    putty.TypeKeys("{ENTER}")
                    time.sleep(1)
                    each = each + 'c'
                    if checkcom(each) == 1:
                        each = each.strip('c')
                        for each1 in config_info:
                            checklog.seek(0, 2)
                            a = 1
                            if each1 is not None:
                                a+=1
                                if 'community' in each1:
                                    eachcom = each1.replace(' ', '{SPACE}')
                                    putty.TypeKeys(eachcom)
                                    putty.TypeKeys("{ENTER}")
                                    time.sleep(1)
                                    wait4('#')
                                    kaf = checklog.read()
                                    time.sleep(1)
                                    resultlog.write(kaf + ' \n')
                                    time.sleep(1)
                                    sh = sheet.max_row
                                    sheet.cell(row=sh, column=a).value =kaf
                                    time.sleep(1)
                                    print(kaf)
                                else:
                                    eachcom = each1.replace(' ', '{SPACE}')
                                    putty.TypeKeys(eachcom)
                                    putty.TypeKeys("{ENTER}")
                                    time.sleep(1)
                                    wait4('#')
                                    kaf = checklog.read()
                                    resultlog.write(kaf+ ' \n')
                                    time.sleep(1)
                                    #sh = sheet.max_row
                                    #sheet.cell(row=sh, column=a).value = kaf
                                    print(kaf)
                    #wb.save('kafayat.xlsx')
                    #wb.close()
                    checklog.seek(0, 2)
                    putty.TypeKeys('exit {SPACE} {ENTER}')
                    time.sleep(1)
                    break


def hauwei():
    resultlog = open(result, 'a+')
    time.sleep(1)
    print(jumbox + "i love this")
    for each in kafdata:
        wait4(jumbox)
        if each != '' and pingminitest(each.split(' ')[0]) == 1:  # ping test:

            putty.TypeKeys('telnet {SPACE}' + each.split(' ')[0])
            time.sleep(2)
            checklog.seek(0, 2)
            putty.TypeKeys("{ENTER}")
            time.sleep(1)
            ass = checkcom(each)
            if ass == 1:
                # try user/pass
                ass1 = tryuserpass1(each)
                if ass1 == 1:
                    b = 1
                    for each1 in config_info:
                        b +=1
                        time.sleep(2)
                        checklog.seek(0, 2)
                        if each1 is not None:
                            eachcom = each1.replace(' ', '{SPACE}')
                            putty.TypeKeys(eachcom)
                            putty.TypeKeys("{ENTER}")
                            time.sleep(2)
                            #wait4(']')
                            kaf = checklog.read()
                            #resultlog.write(kaf + ' \n')
                            time.sleep(1)
                            print(kaf)
                    checklog.seek(0, 2)
                    putty.TypeKeys("^Z" )
                    time.sleep(1)
                    putty.TypeKeys('quit {SPACE} {ENTER}')
                    time.sleep(1)
                if ass1 == 2:
                    break

def bulkrun():
    resultlog = open(result, 'a+')
    time.sleep(1)
    print(jumbox + "i love this")
    for each in kafdata:
        wait4(jumbox)
        if each != '' and pingminitest(each.split(' ')[0]) == 1:  # ping test:

            putty.TypeKeys('telnet {SPACE}' + each.split(' ')[0])
            time.sleep(2)
            checklog.seek(0, 2)
            putty.TypeKeys("{ENTER}")
            time.sleep(1)
            ass = checkcom(each)
            if ass == 1:
                # try user/pass
                ass1 = tryuserpass1(each)
                if ass1 == 1:
                    b = 1

                    eachcom = (configData.replace(' ', '{SPACE}')).replace('\n','{ENTER}')
                    putty.TypeKeys(eachcom)
                    putty.TypeKeys("{ENTER}")
                    time.sleep(2)
                    wait4(']')
                    kaf = checklog.read()
                    #resultlog.write(kaf + ' \n')
                    time.sleep(1)
                    print(kaf)
                    checklog.seek(0, 2)
                    putty.TypeKeys("^Z" )
                    time.sleep(1)
                    putty.TypeKeys('quit {SPACE} {ENTER}')
                    time.sleep(1)
                if ass1 == 2:
                    break

def tryuserpass1(ipstring):
    resultlog = open(result, 'a+')
    #users = {'charleug': 'Ositac2211', 'admin': 'MTN!pc0nN3c7', 'cisco': 'cisco'}

    putty.TypeKeys('charleug@mtnnigeria.net')
    putty.TypeKeys("{ENTER}")
    time.sleep(1)
    wait4('word:')
    putty.TypeKeys('Ositac2121')
    time.sleep(1)
    putty.TypeKeys("{ENTER}")
    time.sleep(1)
    putty.TypeKeys('system')
    time.sleep(1)
    putty.TypeKeys("{ENTER}")
    time.sleep(1)
    return 1

#bulkrun()
connectnode71()
#hauwei()
#wb.save('kafayat.xlsx')
#wb.close()

# debo()

import os, sys
import openpyxl
import datetime
import xlsxwriter
from pywinauto.application import Application
import time
import re

workbook = xlsxwriter.Workbook('victor.xlsx')
worksheet = workbook.add_worksheet('Result')
workbook.close()
wb = openpyxl.load_workbook('victor.xlsx')
sheet = wb['Result']


home = os.path.dirname(sys.argv[0]).replace('\\','/')
login = open(home + "/user_files/id.txt").readlines()
ips = open(home + "/user_files/ips.txt").readlines()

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
app = Application().Start(cmd_line=home + '/putty.exe -telnet ' + dcnip + ' -sessionlog ' + logged)
putty = app.Putty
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

def confirmping( descriptn):
    resultlog = open(result, 'a+')
    while True:
        kafr = checklog.read()
        if 'alive' in kafr:
            kafr = kafr.strip('dcn@iky-smarts-sec #')
            print(kafr)
            resultlog.write( kafr)
            sh = sheet.max_row
            sheet.cell(row=sh+1, column=2).value = kafr
            sheet.cell(row=sh+1, column=1).value = descriptn
            return
        if 'answer' in kafr:
            print(kafr)
            resultlog.write(kafr)
            resultlog.write(kafr)
            sh = sheet.max_row
            sheet.cell(row=sh+1, column=2).value = kafr
            sheet.cell(row=sh+1, column=1).value = descriptn
            return

def pingminitest():
    for each in ips:
        if each != '':
            each1 = each.split(' ')[0]
            each2 =each.split(' ')[1]
            putty.TypeKeys('usr/sbin/ping{SPACE}' + each1)
            time.sleep(1)
            checklog.seek(0, 2)
            putty.TypeKeys("{ENTER}")
            time.sleep(2)
            confirmping(each2)
            wb.save('victor.xlsx')
            wb.close()

pingminitest()
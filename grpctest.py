import socket
import string
import xlsxwriter
import openpyxl
import paramiko
import time, re
import os, sys, re
from paramiko import SSHException, AuthenticationException



workbook = xlsxwriter.Workbook('output.xlsx')
worksheet = workbook.add_worksheet('Result')
workbook.close()
wb = openpyxl.load_workbook('output.xlsx')
sheet = wb['Result']

password = '@ositac1212'
username = 'charleug'
home = os.path.dirname(sys.argv[0]).replace('\\','/')
myips = open(home + "/user_files/configip.txt").readlines()
config = open(home + "/user_files/config.txt").readlines()

file = open('urfile', 'w+')

def excellog(row,col,log):
    printable = set(string.printable)
    filterlog =''.join(filter(lambda x: x in printable, log))
    sh = sheet.max_row
    sheet.cell(row=sh+row, column=col).value = filterlog
    wb.save('output.xlsx')
    wb.close()

row=0


for each in myips:
    row+=1
    ip = re.split(' +|\t', each)[0]
    cisco = {
        'hostname': ip,
        'port': 22,
        'username' : username,
        'password': password,
        'timeout': 15
    }

    # driver = napalm.get_network_driver('IOSXR')
    try:
        con = paramiko.SSHClient()
        con.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        con.connect(**cisco)

        with  con.invoke_shell() as shell:            
            while shell.recv_ready():
		out +=shell.recv(1000)
                time.sleep(1)
            shell.send('term len 0\r')
            time.sleep(2)

            def sendcom(comd):
                print('waiting for {} log...'.format(ip))
                out, a, b = '', 0, 5
                shell.send(comd)
                time.sleep(1)
                while True:
                    a+=1
                    if shell.recv_ready():
                        time.sleep(1)
                        #print(11)
                        out += shell.recv(1000)
                        if out.endswith('#') or out.endswith('# '):
                            print(out)
                            return out
                        if out.endswith('[confirm]') or out.endswith('[confirm] '):
                            shell.send('\r')
                            time.sleep(1)
                            shell.recv(10000)
                            print(out)
                            return out
                        if out.endswith('(yes/no)?') or out.endswith('(yes/no)? '):
                            shell.send('yes')
                            time.sleep(1)
                            shell.recv(10000)
                            print(out)
                            return out
                    if a>b :
                        print('Still waiting for log...')
                        b+=5
                    time.sleep(2)
            col=0
            for aa in config:
		if aa != None:
                  log = sendcom(aa)
                  time.sleep(2)
		  col+=1
                  excellog(row,col,log)

            sendcom(chr(26))

    except (SSHException, socket.error, AuthenticationException):
        print('Connection failed')






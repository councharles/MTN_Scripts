import socket
import telnetlib
import os, sys, re
import paramiko
import string
import xlsxwriter
import openpyxl
from time import sleep
from paramiko import SSHException, AuthenticationException

password = '@ositac1212'
username = 'charleug'
home = os.path.dirname(sys.argv[0]).replace('\\','/')
mynodes = open(home + "/user_files/mynodes").readlines()
myconfigs = open(home + "/user_files/config1.txt").read().split('##')
nexus = myconfigs[0].split('\n')
pe = myconfigs[1].split('\n')
ios = myconfigs[2].split('\n')


workbook = xlsxwriter.Workbook('Daily_Report.xlsx')
worksheet = workbook.add_worksheet('Result')
workbook.close()
wb = openpyxl.load_workbook('Daily_Report.xlsx')
sheet = wb['Result']

file = open('urfile', 'w+')

def excellog(row,col,log):
    printable = set(string.printable)
    filterlog =''.join(filter(lambda x: x in printable, log))
    sh = sheet.max_row
    sheet.cell(row=row, column=col).value = filterlog
    wb.save('Daily_Report.xlsx')
    wb.close()

def interface(logs):
    rr= []
    for aa in logs.split('\n'):
        if re.search('Gi|Po|Fa|Eth', aa):
            ss = re.split(' +|\t', aa)
            [rr.append(aa) for aas in ss[1:] if aas.isdigit() and (int(aas) > 10)]
    return '\n'.join(rr)

def interfacepe(interf):
    pp = ''
    mm = []
    for ee in interf:
        pp += 'mmm '+ ee if 'line protocol' in ee else ee
    for eee in pp.split('mmm'):
        if not re.search('admin|\.|Seri', eee) and re.search('error|input|output|drop', eee):
            mm.append(eee)
    return '\n'.join(mm)

row=0
for each in mynodes:
    row+=1
    ip = re.split(' +|\t', each)[0]
    
    cisco = {
        'hostname': ip,
        'port': 22,
        'username': username,
        'password': password,
        'timeout': 15
    }
    connected = True

    try:
        con = paramiko.SSHClient()
        con.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        con.connect(**cisco)

        with  con.invoke_shell() as shell:
            shell.recv(10000)
            while shell.recv_ready():
                sleep(0.5)
            shell.send('term len 0\r')
            sleep(1)
            #print(shell.recv(10000))

            def sendcom(comd):
                print('waiting for {} log...'.format(ip))
                out, a, b = '', 0, 5
                shell.send(comd)
                sleep(1)
                while True:
                    a+=1
                    if shell.recv_ready():
                        sleep(1)
                        #print(11)
                        out += shell.recv(1000)
                        if out.endswith('#') or out.endswith('# '):
                            return out
                        if out.endswith('[confirm]') or out.endswith('[confirm] '):
                            shell.send('\r')
                            sleep(1)
                            shell.recv(10000)
                            return out
                        if out.endswith('(yes/no)?') or out.endswith('(yes/no)? '):
                            shell.send('yes')
                            sleep(1)
                            shell.recv(10000)
                            return out
                        if out.endswith('>') or out.endswith('> '):
                            shell.send('en\r@ositac1212\r')
                            sleep(1)
                            shell.recv(10000)
                            return out
                    if a>b :
                        print('Still waiting for {} log...'.format(ip))
                        b+=5
                    sleep(2)

            def model():
                out1 = sendcom('sh version | i image|CAT|Nexus|WS-C\r sh version | i "image|CAT|Nexus|WS-C"\r')
                while True:
                    if re.search('nxos|NX-OS', out1) is not None:
                        print(nexus)
                        return nexus
                    if re.search('RP/0/RSP0/CPU0:', out1) is not None:
                        print(pe)
                        return pe
                    if re.search('Catalyst', out1) or re.search('CAT?\d\d', out1) or re.search('WS-C\d\d',
                                                                                               out1) is not None:
                        print(ios)
                        return ios

            mmm = model()
            col=0
            for each in mmm:
                each += '\n'
                        if each !='':
                            log = sendcom(each)
                            sleep(2)
                    if 'interface counters' in each or 'err|prot|crip|flap|put drops' in each :
                    if 'interface counters' in each: print(each + '\n' + interface(log))
                        if 'err|prot|crip|flap|put drops' in each : print(interfacepe(log))
                            else : print(log)
                            sleep(2)
                            col+=1
                            excellog(row,col,log)
                    sendcom(chr(3))

    except (SSHException, socket.error, AuthenticationException):
        print('SSH Connection failed')
        connected = False


    def enablepass():
        tn.write(b'enable')
        sleep(1)
        out = tn.expect([':'])
        if out[2].endswith(':') or out[2].endswith(': '):
            tn.write(password)


    def userPass():
        tn.write(username)
        sleep(1)
        out = tn.expect([':'])
        if out[2].endswith(':') or out[2].endswith(': '):
            tn.write(password)


    def sendWait(comm, expt):
        tn.write(comm)
        sleep(1)
        out = tn.expect(expt)
        if out[2].endswith(expt) or out[2].endswith(expt): return out[2]


    if not connected:
        try:
            with telnetlib.Telnet(ip) as tn:
                out = tn.expect(re.compile("#$", ">$", ":$"), 3)
                if out[2].endswith('>') or out[2].endswith('> '): enablepass()
                if out[2].endswith(':') or out[2].endswith(': '): userPass()
                if out[2].endswith('#') or out[2].endswith('# '): pass


                def model():
                    out1 = sendWait('sh version | i image|CAT|Nexus|WS-C\r sh version | i "image|CAT|Nexus|WS-C"','#')
                    while True:
                        if re.search('nxos|NX-OS', out1) is not None:
                            print(nexus)
                            return nexus
                        if re.search('RP/0/RSP0/CPU0:', out1) is not None:
                            print(pe)
                            return pe
                        if re.search('Catalyst', out1) or re.search('CAT?\d\d', out1) or re.search('WS-C\d\d',
                                                                                                   out1) is not None:
                            print(ios)
                            return ios
                mmm = model()

                for each in mmm:
		    each += '\n'
                    out = sendWait(each, '#')
                    print(out)

        except Exception:
            print('Telnet fail')
            connected = False



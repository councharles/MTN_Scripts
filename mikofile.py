from netmiko import ConnectHandler, NetMikoAuthenticationException
import os, sys, re,datetime, time
import mysql.connector as mysql
import xlsxwriter, openpyxl
from paramiko import SSHException

log1 = 'mpls_traffic_{}.xlsx'.format(datetime.datetime.now().strftime('_%Y%m%d_%H%M%S'))
log2 = 'mpls_traffic_CE{}.xlsx'.format(datetime.datetime.now().strftime('_%Y%m%d_%H%M%S'))
home = os.path.dirname(sys.argv[0])
ipData1 = open(home + "/user_files/nodetraffic.txt")
ipData2 = open(home + "/user_files/nodetraffic2")

indata = {ipData1 : log1, ipData2 : log2}

for ipData, log in indata.items():
    ipData = ipData.readlines()
    myips = [x.strip('\t') for x in ipData]

    workbook = xlsxwriter.Workbook(log)
    worksheet = workbook.add_worksheet('result')
    workbook.close()
    workbook = openpyxl.load_workbook(log)
    sheet = workbook['result']

    bb = 1
    for eachline in myips:
        each = re.split(' +|\t', eachline)
        cisco = {
            'device_type': 'cisco_xr',
            'ip': each[0],
            'username': 'charleug',
            'password': '@ositac2121',
            'blocking_timeout': 30,
            'timeout': 100,
            'session_timeout': 60,
            'banner_timeout' : 10000

        }
        try:
            with  ConnectHandler(**cisco) as con:
                out = each[0] + '\n' + each[1] + '\n' + con.send_command(
                    'sh int {} | i byte | ex MTU'.format(each[1].strip('\n\r')))
                resultlist = re.split('\n| +', out)
                # df = pd.DataFrame(columns=[]).append(resultlist, ignore_index=True)
                asss = re.split('\n|, *', out)
                asss = [x for x in asss if x.strip()]
                time.sleep(1)
                ddd = []
                sh = sheet.max_row + 1
                aa = 0
                [asss.remove(asd) for asd in asss if 'drop' in asd]
                for rrr in asss:
                    aa += 1
                    ddd.append(rrr)
                    sheet.cell(row=sh, column=aa).value = rrr
                    workbook.save(log)
                    workbook.close()

                print(ddd)


        except NetMikoAuthenticationException as ee:
            sh = sheet.max_row + 1
            fail = 'Authentication to {} {} failed'.format(each[0], each[1].strip('\n'))
            print(fail)
            sheet.cell(row=sh, column=1).value = fail
            workbook.save(log)
            workbook.close()

        except SSHException as aa:
            sh = sheet.max_row + 1
            fail = 'SSH unable to connect to {} {}'.format(each[0], each[1])
            print(fail)
            sheet.cell(row=sh, column=1).value = fail
            workbook.save(log)
            workbook.close()











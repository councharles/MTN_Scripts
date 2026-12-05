
import os
from pandas import *

rd = read_excel('C:/Users/charleug/Desktop/config.xlsx',sheetname='Sheet5', encoding='windows-1252')
nodes = "C:/Users/charleug/Desktop/config1.txt"
fbase= "C:/Users/charleug/Desktop/base.txt"
fname= "C:/Users/charleug/Desktop/liquid.txt"
fname1= "C:/Users/charleug/Desktop/config.txt"
fname2= "C:/Users/charleug/Desktop/error.txt"
fname5= "C:/Users/charleug/Desktop/config5.txt"
filepath = os.path.join("C:/Users/charleug/Desktop/", "dunn.txt")

file = open(filepath, 'w+') # open write to a file if exist or not
addtofile = open(fname , 'w+') # open and add to file
std = addtofile.read()
node = open(nodes).readlines()
def avlan( vlan ):
    addvlan = 'switchport access vlan ' + vlan
    return addvlan

def addconfig():
    des = 'description'
    with open(fname1) as f2:
        content1 = f2.readlines()
        content1 = [x.strip() for x in content1]
    aa = ['102', '104']
    for a in aa:
        print('For vlan ' + a )
        file.write('\t' + 'For vlan ' + a  + '\n'+ '\n'+ '\n')
        for eachline in content1:
            if eachline != '':
                asd = eachline.split('\t')
                vlan = ((asd[1].split('.'))[2]).replace('118', '102').replace('122', '104')
                if a == vlan:
                    intf=(asd[2]).replace('Gi', 'Gi1').replace(' Port ', '')
                    print('interface ' + intf)
                    file.write('no shut'+ '\n')
                    file.write('interface ' + intf +'\n')
                    de =des +' '+ asd[0] + ' ' + asd[1]
                    print(std)
                    file.write(std + '\n')
                    print(de)
                    file.write(de + '\n')
                    print(avlan(vlan))
                    file.write(avlan(vlan) + '\n')
                    print('!\n')
                    file.write('!\n\n')
    file.close()

#addconfig()

def occconfig():
    des = 'description'
    with open(fname1) as f2:
        content1 = f2.readlines()
    aa = node

    for a in aa:
        print('\n' +a + '\n')
        file.write('\t' + a + '\n'+ '\n'+ '\n')
        for eachline in content1:

            if  eachline is not None :
                asd = eachline.split('\t')
                if str(a).lower().__contains__(str(asd[2]).lower()):
                    #vlan = (asd[4].split('.'))[2]
                    vlan = asd[5].replace('VLAN','')
                    vlan = str(vlan).replace('138', '302')
                    vlan = str(vlan).replace('139', '304')
                    intf= (asd[3]).replace('E', 'ether').replace('port ', 'gi1/0/')
                    print('interface ' + intf)
                    file.write('interface ' + intf +'\n')
                    file.write('no shut ' + '\n')
                    de = des + ' ' + asd[0] + ' ' + asd[1] +' '+ asd[4]
                    file.write(de + '\n')
                    print(de)
                    print('switch mode access')
                    print('no shut')
                    print(avlan(vlan))
                    file.write(avlan(vlan) + '\n')
                    print('!\n')
                    file.write('!\n\n')

    file.close()
    return
#occconfig()


def excelconfig():
    # rd[['SERVER', 'Name', 'VOJ / MSS NAME', 'Module /PORT NO', 'IP ADDRESS', 'DEFAULT GATEWAY', 'VLAN', 'CLUSTER']]

    aa = rd.fillna('').astype(str)

    aa = aa.values.tolist()

    for a in aa:
            #print(a)
            if a[1] != '':
                print(a[2])
                print(a[0] + ' ' + a[1]+ ' '+ a[5])
                if a[4]!='':
                    vlan = (a[4].split('.'))[2].replace('122', '104').replace('118', '102')
                intf = 'interface Gi' + (a[3]).replace('Module', '').replace('Port ', '').replace('Gi ', '')
                avlan(vlan)
                print(intf)

#excelconfig()

def addconfig1():
    des = 'description'
    with open(fname1) as f2:
        content1 = f2.readlines()
        content1 = [x.strip() for x in content1]
        #er = 'shutdown'
        er1 = 'mtu 1518'
        for con in content1:
            print('interface ' +con)
            #print(er)
            print(er1 + '\n')


#addconfig1()
def baseconfig(vlan):
    with open(fbase) as f2:
        contentb = f2.readlines()
        contentb = [x.strip() for x in contentb]
        for conb in contentb:
            if 'authorize vlan' in conb:
                present = (conb.split('authorize vlan'))[0] + ' authorize vlan ' + vlan
                print(present)
            print(conb)


def addconfig2():
    des = 'description'
    with open(fname1) as f2:
        content1 = f2.readlines()
        content1 = [x.strip() for x in content1]
        count = 1
        for con in content1:
            if 'vlan' in con:
                vlan = (con.split('vlan'))[1]
                print(vlan)
            print(con)
            cc= count + 1
            print(cc)
            if count == 3:
                baseconfig(vlan)
                count = 1


def aseconfig1():
    with open(fname) as f2:
        content1 = f2.readlines()
        content1 = [x.strip() for x in content1]
    for each in content1:
        ass = each.split('\t')
        print('interface '+ ass[0]+ ' ' + ass[5])

occconfig()
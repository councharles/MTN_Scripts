
def interface():
    interf = open('interface info').read()
    data = interf.split('late collision')
    dataout = ''
    for each1 in data:
        if 'down' not in each1:
            eachin1 = each1.split('\n')
            for each2 in eachin1:
                rel,crc,col = False,False,False
                if 'reliability' in each2:
                    eachin2 = each2.split()
                    if int(eachin2[1].split('/')[0]) <= 240 or int(eachin2[3].split('/')[0]) >= 2 or int(eachin2[5].split('/')[0]) >= 240:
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
                    each4 = eachin1[1].split()[0] + '\n' + eachin1[3] + '\n' + each2
                    dataout += '\n' + each4
    return  dataout

def logged():
    interf = open('interface info').readlines()
    for i in enumerate(interf):
        print(i)



print(interface())
#logged()
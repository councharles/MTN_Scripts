import pandas as pd


df = pd.read_excel('Copy of MTNN_DAV-Dec_17_2017 (003).xlsx', sheetname='DAV')
df1 = df.loc[df['SNMP_Status']=='FAIL'][['deviceName','ipAddress']]
print(df1)
writer = pd.ExcelWriter('simple.xlsx', engine='xlsxwriter')

df1.to_excel(writer, sheet_name='Dav')

#for each in datalist:
 #   print(each)



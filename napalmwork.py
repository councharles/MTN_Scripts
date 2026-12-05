from napalm import get_network_driver
from ncclient import manager

cisco = {
            'hostname': '192.168.20.21',
            'username': 'charleug',
            'password': '@ositac1212',
            'timeout': 100
        }

ncc_cisco = {
    'host':'192.168.20.27',
    'port':'22',
    'username':'charleug',
    'password':'@ositac1212',
    'hostkey_verify':False
            }


with manager.connect(**ncc_cisco) as m:
    [print(caps)for caps in m.client_capabilities]
import sys

import os

import os.path

import telnetlib

import time

import re

import smtplib

import json

import paramiko

from time import sleep

from paramiko import client

from paramiko.ssh_exception import AuthenticationException

import threading

# from driver import Driver, DriverError


# Modify as needed.

ASR = ['192.168.20.104']

login = 'charleug'

passw = '@ositac1212'

home = os.path.dirname(sys.argv[0]).replace('\\', '/')
fpath = home + "/Coun"
print(fpath)
if not os.path.exists(fpath):
    os.mkdir(fpath)


def send_email(text_to_NOC, hostname):
    try:

        # from user details (should be modified)

        from_user_email_id = "nmacharlz@gmail.com"

        from_user_email_pwd = "@ositac1ZZ"

        # Email Subject

        email_subject = "Errors on a link " + hostname

        # To user email ids (should be modified)

        to_user_email_id = "nmacharlz@gmail.com"

        # set up the SMTP server (here SMTP server of gmail.com domain is used)

        s = smtplib.SMTP_SSL('108.177.126.108', 465)

        s.ehlo()

        # login the SMTP server using from email id and password.

        s.login(from_user_email_id, from_user_email_pwd)

        # Preparing email message header and body.

        email_header = 'To:' + to_user_email_id + '\n' + 'From: ' + from_user_email_id + '\n' + 'Subject: ' + email_subject + '  \n'

        email_body = email_header + text_to_NOC

        # sending email

        s.sendmail(from_user_email_id, to_user_email_id, email_body)

        s.close()

    except:

        print("Cannot send an email message")

    return ()


# check if interface is being a part of a Bundle

def check_for_bundle(tn, interface):
    Bundle = False

    bundle_id = "Null"

    # check the interface's configuration

    tn.send("show running-config interface " + interface + "\r")

    time.sleep(3)

    output = tn.recv(1000)

    number_of_members_in_bundle = 0

    data = iter(output.split('\n'))

    try:

        for line in data:

            # check if LACP active mode is configured on interface

            if (("bundle id" in line) and ("mode active" in line)):

                BUNDLE_string = line.split(' ')

                bundle_id = BUNDLE_string[3]

                Bundle = True

                tn.send("show bundle bundle-ether " + bundle_id + "\r")

                time.sleep(3)

                output1 = tn.recv(5000)

                data1 = iter(output1.split('\n'))

                for subline in data1:

                    # check the number of active links in a Bundle

                    if ("Local links <active/standby/configured>:" in subline):
                        bundle_substring = subline.split(' ')

                        number_of_members_in_bundle = int(bundle_substring[-5])

    except StopIteration:

        pass

    # returning Bundle ID, number of active members in a bundle, and True/False result if the interface is a part of a Bundle

    return bundle_id, number_of_members_in_bundle, Bundle


# to remove the interface from Bundle, and send email notification

def removing_from_bundle(tn, interface, hostname):
    tn.send("conf t\r")

    time.sleep(3)

    tn.send("interface " + interface + "\r")

    time.sleep(1)

    tn.send("no bundle id\r")

    time.sleep(1)

    tn.send("commit\r")

    time.sleep(10)

    output = tn.recv(100)

    tn.send("end\r")

    print("Interface " + interface + " has been removed from Bundle")

    email_text = "Interface " + interface + " has been removed from Bundle"

    send_email(email_text, hostname)

    return ()


# to add the interface back to Bundle, and send email notification

def adding_back_to_bundle(tn, interface, bundle, hostname):
    tn.send("conf t\r")

    time.sleep(3)

    tn.send("interface " + interface + "\r")

    time.sleep(1)

    tn.send("bundle id  " + bundle + " mode active\r")

    time.sleep(1)

    tn.send("commit\r")

    time.sleep(10)

    output = tn.recv(100)

    tn.send("end\r")

    print("Interface " + interface + " has been added back to Bundle-Ether " + bundle)

    email_text = "Interface " + interface + " has been added back to Bundle-Ether " + bundle

    send_email(email_text, hostname)

    return ()


# this search is needed to try to find interfaces in earlier created distionary by using a key field

def search_dictionaries(key, value, list_of_dictionaries):
    return [element for element in list_of_dictionaries if element[key] == value]


# function to create a distionary of active interfaces

def first_snapshot(tn, output, end_of_output, filename, hostname):
    core_facing = bool(False)

    array_interfaces = []

    interfaces1 = {}

    interfaces = {}

    data = iter(output.split('\n'))

    try:

        for line in data:

            #  checking only active main interfaces

            if (("TenGigE" in line) or ("GigabitEthernet" in line) or ("FortyGigE" in line) or (
                    "HundredGigE" in line) or ("Serial" in line)) and (

                    "." not in line) and ("nVFabric" not in line) and ("line protocol is up" in line):

                line1 = line.split(' ')

                core_facing = True

                interface = line1[0]

                interfaces['interface'] = line1[0]

                interfaces['state'] = line1[-2]



            # checking errors string in the outputs for each of those interfaces

            elif ("input errors" in line) and core_facing:

                line2 = line.split(' ')

                interfaces['input_errors'] = int(line2[5])

                interfaces['CRC'] = int(line2[8])

                interfaces['frame_errors'] = int(line2[10])

                interfaces['overrun'] = int(line2[12])

                interfaces['ignored'] = int(line2[14])

                interfaces['abort'] = int(line2[16])

            # checking the number of link state changes

            elif ("Interface state transitions:" in line) and core_facing:

                line3 = line.split(' ')

                interfaces['number of state changes'] = int(line3[-1])

                try:

                    # checking do we have any members, removed from bundle earlier

                    if os.path.isfile(filename):

                        with open(filename) as removed_interfaces:

                            inf_in_file = json.load(removed_interfaces)

                            number_of_entries_in_file = len(inf_in_file)

                        for item in inf_in_file:

                            if (item['interface'] in interfaces['interface']):

                                # if interface is not flapping anymore (less than 10 flaps since it has been removed) adding it back to bundle

                                if ((interfaces['number of state changes'] - item['number of state changes']) < 10):

                                    adding_back_to_bundle(tn, interfaces['interface'], item['bundle id'], hostname)

                                    for i in xrange(len(inf_in_file)):

                                        if inf_in_file[i]['interface'] == interfaces['interface']:
                                            inf_in_file.pop(i)

                                            number_of_entries_in_file = number_of_entries_in_file - 1

                                            break

                        if number_of_entries_in_file > 0:

                            with open(filename, mode='w') as f:

                                f.write(json.dumps(inf_in_file, indent=2))

                        else:

                            os.remove(filename)



                except StopIteration:

                    pass



            elif (line == '\r') and core_facing:

                core_facing = False

                array_interfaces.append(interfaces)

                interfaces = {}

            else:

                continue



    except StopIteration:

        pass

    return array_interfaces


def main():
    print(
        "Script to check the status of interface and recommend to fix the issue if number of errors is increasing, or interface is flapping. If the interface is a part of bundle with more than one active members, flapping interface will be removed from bundle")

    # taking device from a list of devices

    for device in ASR:

        # establishing SSH session

        connect = paramiko.SSHClient()

        connect.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        connect.connect(hostname=device, username=login, password=passw, port=22)

        tn = connect.invoke_shell()

        time.sleep(1)

        first_output = tn.recv(100)

        end_of_output = first_output.split("\n")[-1]

        hostname = first_output.rstrip("#").split(":")[-1]

        # path to be corrected

        filename = fpath + '/problematic_interfaces_on_' + hostname + '.json'

        print("Checking all active physical interfaces on a device " + hostname + " ...")

        tn.send("term len 0\r")

        output = tn.recv(100)

        tn.send("show interfaces\r")

        time.sleep(30)

        output = tn.recv(1000000)

        array_interfaces = first_snapshot(tn, output, end_of_output, filename, hostname)

        count = 0

        while count < 2:

            # next round for show interfaces command to see the status

            a = []

            print("round " + str(count + 1))

            print("Waiting to check the same interfaces again...")

            # waiting 30 seconds

            time.sleep(30)

            count += 1

            errors_on_the_interface = False

            interface_flaps = False

            core_facing = False

            tn.send("show interfaces\r")

            time.sleep(30)

            output = tn.recv(1000000)

            interface = ''

            data = iter(output.split('\n'))

            try:

                for line in data:

                    # parsing output to compare with the initial

                    if (("TenGigE" in line) or ("GigabitEthernet" in line) or ("FortyGigE" in line) or (
                            "HundredGigE" in line) or ("Serial" in line)) and ("." not in line) and (
                            "nVFabric" not in line) and ("line protocol" in line):

                        errors_on_the_interface = False

                        interface_flaps = False

                        line1 = line.split(' ')

                        interface = line1[0]

                        core_facing = True

                    elif ("Interface state transitions:" in line) and core_facing:

                        line3 = line.split(' ')

                    elif ("input errors" in line) and core_facing:

                        line2 = line.split(' ')

                        core_facing = False

                        interfaces1 = search_dictionaries('interface', interface, array_interfaces)

                        if interfaces1:

                            if ((int(line3[-1]) - interfaces1[0]['number of state changes']) > 5):

                                interface_flaps = True

                            elif ((int(line2[5]) - interfaces1[0]['input_errors'] > 1000) and (
                                    'admin' not in line1[2])):

                                errors_on_the_interface = True

                        if interface_flaps:

                            # if we see flaps, and the link is a part of a bundle with more than 1 link in bundle, interface will be removed from bundle

                            print(
                                "The interface " + interface + " is not stable. Recommended to take a look at the interface")

                            email_text = "The interface " + interface + " is not stable. Recommended to take a look at the interface"

                            send_email(email_text, hostname)

                            bundle_id, number_of_members_in_bundle, Bundle = check_for_bundle(tn, interface)

                            if Bundle and (number_of_members_in_bundle > 1):

                                print("Removing interface " + interface + " from a bundle Bundle-Ether " + bundle_id)

                                removing_from_bundle(tn, interface, hostname)

                                interfaces1[0]['bundle id'] = bundle_id

                                # removed interface will be saved to JSON file

                                if not os.path.isfile(filename):

                                    a.append(interfaces1[0])

                                    with open(filename, mode='w') as f:

                                        f.write(json.dumps(a, indent=2))

                                else:

                                    with open(filename) as feedsjson:

                                        feeds = json.load(feedsjson)

                                    interface_in_json = False

                                    for item in feeds:

                                        if item['interface'] in interfaces1[0]['interface']:
                                            interface_in_json = True

                                            item['input errors'] = int(line2[5])

                                            item['number of state changes'] = int(line3[-1])

                                    if not interface_in_json:
                                        feeds.append(interfaces1[0])

                                    with open(filename, mode='w') as f:

                                        f.write(json.dumps(feeds, indent=2))

                        # if the errors are on the interface, email notification will be sent

                        elif errors_on_the_interface:

                            print(
                                "The number of input errors on " + interface + " is increasing. Recommended to take a look at the interface")

                            print("The total number of input errors on " + interface + " at this moment is " + str(
                                line2[5]) + ". When the script started the number of input errors was " + str(
                                interfaces1[0]['input_errors']) + " . The delta of errors is " + str(
                                int(line2[5]) - int(interfaces1[0]['input_errors'])))

                            email_text = "The total number of input errors on " + interface + " at this moment is " + str(
                                line2[5]) + ". When the script started the number of input errors was " + str(
                                interfaces1[0]['input_errors']) + " . The delta of errors is " + str(
                                int(line2[5]) - int(interfaces1[0]['input_errors']))

                            send_email(email_text, hostname)

                        else:

                            continue

                        interface = ''

                    else:

                        continue

            except StopIteration:

                pass

        connect.close()


if __name__ == "__main__":
    sys.exit(main())

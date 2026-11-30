#!/usr/bin/env python

import awkward as ak
import uproot
import vector


def analysis(ch, method, properties, body):
    print("Recieved:", body)

    encoding = 'utf-8'
    sample = body.decode(encoding)

    # Accessing the file from the online database (":analysis" opens the tree in a desired manner)
    tree = uproot.open(sample + ":analysis")

    # Define what variables are important to our analysis
    variables = ['lep_pt','lep_eta','lep_phi','lep_e','lep_charge','lep_type','trigE','trigM','lep_isTrigMatched',
                'lep_isLooseID','lep_isMediumID','lep_isLooseIso','lep_type']

    # Cut lepton type (electron type is 11,  muon type is 13)
    def cut_lep_type(lep_type):
        sum_lep_type = lep_type[:, 0] + lep_type[:, 1] + lep_type[:, 2] + lep_type[:, 3]
        lep_type_cut_bool = (sum_lep_type != 44) & (sum_lep_type != 48) & (sum_lep_type != 52)
        return lep_type_cut_bool # True means we should remove this entry (lepton type does not match)

    # Cut lepton charge
    def cut_lep_charge(lep_charge):
        # first lepton in each event is [:, 0], 2nd lepton is [:, 1] etc
        sum_lep_charge = lep_charge[:, 0] + lep_charge[:, 1] + lep_charge[:, 2] + lep_charge[:, 3] != 0
        return sum_lep_charge # True means we should remove this entry (sum of lepton charges is not equal to 0)

    # Calculate invariant mass of the 4-lepton state
    # [:, i] selects the i-th lepton in each event
    def calc_mass(lep_pt, lep_eta, lep_phi, lep_e):
        p4 = vector.zip({"pt": lep_pt, "eta": lep_eta, "phi": lep_phi, "E": lep_e})
        invariant_mass = (p4[:, 0] + p4[:, 1] + p4[:, 2] + p4[:, 3]).M # .M calculates the invariant mass
        return invariant_mass


    def cut_trig_match(lep_trigmatch):
        trigmatch = lep_trigmatch
        cut1 = ak.sum(trigmatch, axis=1) >= 1
        return cut1

    def cut_trig(trigE,trigM):
        return trigE | trigM


    def ID_iso_cut(IDel,IDmu,isoel,isomu,pid):
        thispid = pid
        return (ak.sum(((thispid == 13) & IDmu & isomu) | ((thispid == 11) & IDel & isoel), axis=1) == 4)

    # Define empty list to hold all data for this sample
    sample_data = []

    # Perform the cuts for each data entry in the tree
    for data in tree.iterate(variables, library="ak"): # the data will be in the form of an awkward array
        # We can use data[~boolean] to remove entries from the data set
        lep_type = data['lep_type']
        data = data[~cut_lep_type(lep_type)]
        lep_charge = data['lep_charge']
        data = data[~cut_lep_charge(lep_charge)]

        data['mass'] = calc_mass(data['lep_pt'], data['lep_eta'], data['lep_phi'], data['lep_e'])

        # Append data to the whole sample data list
        sample_data.append(data)

    # turns sample_data back into an awkward array
    data_A = ak.concatenate(sample_data)
    ak.to_json(data_A, "/outputs/dataA.json")

    print(data_A)

   
# def send_data(data):
#     channel.basic_publish(exchange='',
#     routing_key='data_out',
#     body='T')

#     print("Message Sent!")

    # connection.close()

# RABBITMQ
import pika

params = pika.ConnectionParameters('rabbitmq')
connection = pika.BlockingConnection(params)
channel = connection.channel()

channel.queue_declare(queue='data_in')

channel.basic_consume(queue='data_in',auto_ack=True,
on_message_callback=analysis)

print('Waiting for messages... (To exit press CTRL+C)')

channel.start_consuming()
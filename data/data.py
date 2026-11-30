import atlasopenmagic as atom

# Load dataset
atom.available_releases()
atom.set_release('2025e-13tev-beta')

lumi = 36.6 # fb-1 # data size of the full release
fraction = 1.0 # reduce this is if you want the code to run quicker

skim = "exactly4lep"

defs = {
    r'Data':{'dids':['data']},
    r'Background $Z,t\bar{t},t\bar{t}+V,VVV$':{'dids': [410470,410155,410218,
                                                        410219,412043,364243,
                                                        364242,364246,364248,
                                                        700320,700321,700322,
                                                        700323,700324,700325], 'color': "#6b59d3" }, # purple
    r'Background $ZZ^{*}$':     {'dids': [700600],'color': "#ff0000" },# red
    r'Signal ($m_H$ = 125 GeV)':  {'dids': [345060, 346228, 346310, 346311, 346312,
                                          346340, 346341, 346342],'color': "#00cdff" },# light blue
}

samples = atom.build_dataset(defs, skim=skim, protocol='https', cache=True)

sample = samples['Data']['list'][0]

# Send Data to Workers
import pika

params = pika.ConnectionParameters('rabbitmq')
connection = pika.BlockingConnection(params)
channel = connection.channel()

channel.queue_declare(queue='data_in')

channel.basic_publish(exchange='',
routing_key='data_in',
body=sample)

print("Samples Sent!")

connection.close()
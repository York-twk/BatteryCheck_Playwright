#導入paho-mqtt套件
import paho.mqtt.client as mqtt 
import time

class connect_MQTT_broker:

    def __init__(self, broker_host, port, on_message):
        print('')
        self.broker_host = broker_host
        self.port = port

        #定義回呼函式（Callback function），當客戶端在連線後會自動呼叫這個函式
        def on_connect(client, userdata, flags, rc): 
            if (rc == 0): #rc是連線結果的代碼，0表示連線成功
                print('MQTT Server:[{}] connected successfully'.format(self.broker_host))
            else:
                print(f'MQTT Server:[{self.broker_host}] connected unsuccessfully, 錯誤代碼={rc}')

        #建立MQTT客戶端的實例
        self.client = mqtt.Client() 
        #將回呼函數指定到client這個實例的on_connect的屬性上，使客戶端連線時會自動呼叫該函數
        self.client.on_connect = on_connect 
        self.client.on_message = on_message 
        #連線到Broker伺服器 .connect(host, port)
        self.client.connect(broker_host, port)
        #保持伺服器連線
        self.client.loop_start()
        #返回客戶端實例
        #return client

    def publish(self, topic, msg):
        result = self.client.publish(topic, msg)
        rc = result[0]
        if (rc == 0):
            print(f'Send topic: [{topic}] Msg:{msg}')
        else:
            print(f'fail to send msg to topic:[{topic}]')


    def subscribe(self, topic):                 
        self.client.subscribe(topic)      
        #self.client.loop_forever()

    def on_message(client, userdata, msg):
        print(f"receive {msg.payload.decode('utf-8')} from topic: [{msg.topic}]")

#mq = connect_MQTT_broker("broker.emqx.io", 1883)
#mq.subscribe('/yk/run')
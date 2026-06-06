import MqttObj, SetupConfig, LOG, threading
import json, time, os
from queue import Queue

import BatteryCheck_auto

config = SetupConfig.getConfig()
Qu = Queue()

# MQTT
def on_message(client, userdata, msg):
    payload = msg.payload.decode('utf-8')
    LOG.Add(f"topic:[{msg.topic}]  Payload:{payload} ")
    Qu.put(payload)        

mq = MqttObj.connect_MQTT_broker(config.GetMqttServer(), config.GetMqttPort(), on_message)
mq.subscribe(config.GetMqttTopic_get())


def BatteryJsonFromBot(payload):
    if not payload:
        LOG.Add('payload is empty')
        return

    taskObj = json.loads(payload)
    LOG.Add('TID:[{}] PicId:[{}]'.format(taskObj['TID'], taskObj['PicID']))

    file_path = 'D:/My_Works/vsCode/Python/linebot_20260528/pics/{}.jpg'.format(taskObj['PicID'])
    if not os.path.exists(file_path):  # 檢查檔案或目錄是否存在
        result = 'file:[{}] is not exist, return'.format(taskObj['PicID'])
        LOG.Add(result)
        mq.publish(config.GetMqttTopic_to(), result)
        return

    #BatteryCheck_auto.ocrPic('D:/My_Works/vsCode/Python/linebot_20260528/pics/{}.jpg'.format(taskObj['PicID']))
    result = BatteryCheck_auto.run(file_path)
    mq.publish(config.GetMqttTopic_to(), result)


# MsgRobot
def TaskRobot():
    LOG.Add('linebot task start')
    while True:
        if(Qu.not_empty):
            payload = Qu.get()
            mq.publish(config.GetMqttTopic_to(), 'Battery Task start:[{}]'.format(payload))
            BatteryJsonFromBot(payload)

        time.sleep(1)

robot = threading.Thread(target=TaskRobot)
robot.start()

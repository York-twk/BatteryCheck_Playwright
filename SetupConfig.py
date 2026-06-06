import json
import LOG

class getConfig:
    def __init__(self, configfile='ParameterConfig.config'):
        if not configfile:
            LOG.Add('Not find the file')
            return
        
        with open(configfile, 'r', encoding='utf-8') as f:
            content = f.read()         
            self.obj = json.loads(content)

    def GetMqttServer(self): 
        return self.obj['MQTT']['broker']
    
    def GetMqttPort(self): 
        return self.obj['MQTT']['port']
    
    def GetMqttTopic_to(self):    
        return self.obj['MQTT']['topic_to']
    
    def GetMqttTopic_get(self):    
        return self.obj['MQTT']['topic_get']
    
    def GetBatteryWebUrl(self):    
        return self.obj['BatteryWeb']['url']
    
    def GetBatteryWebUser(self):    
        return self.obj['BatteryWeb']['user']
    
    def GetBatteryWebPw(self):    
        return self.obj['BatteryWeb']['pw']
    

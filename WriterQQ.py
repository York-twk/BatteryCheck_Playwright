import datetime

class Writer:

    def __init__(self, save_path='./', save_name='default'):
        self.savePath = save_path
        self.saveName = save_name

    def CreateTxt(self, msg):
        with open('{}{}.txt'.format(self.savePath, self.saveName), 'w', encoding='utf-8') as f:
            f.write(msg)
            f.write('\n')

    def AddTxt(self, msg):
        with open('{}{}.txt'.format(self.savePath, self.saveName), 'a', encoding='utf-8') as f:
            f.write(msg)
            f.write('\n')
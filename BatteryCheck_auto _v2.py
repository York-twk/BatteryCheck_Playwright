from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth
import time, datetime, json

import LOG, OcrReader, WriterQQ, SetupConfig

config = SetupConfig.getConfig()

def run(pic_file):
    # Get battery information
    #batteryInfoObj = TxtToJson(FileRead('BatteryInfo.txt'))
    #batteryObj = InfoEditByJson(batteryInfoObj)
    #batteryObj = TxtToJson(FileRead('BatteryInfoByPic.txt'))

    batteryObj = ocrPic(pic_file)
    LOG.Add(batteryObj)

    # website automation >>>
    # 【核心改變】使用 Stealth().use_sync(...) 包裹原本的 sync_playwright()
    with Stealth().use_sync(sync_playwright()) as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()  # headless=True 產生的 page 會自動隱身！

        # 導覽至網頁
        LOG.Add("正在開啟網頁...")
        page.goto(config.GetBatteryWebUrl(), wait_until="load")
        time.sleep(1)

        # log in
        Page_Key_Pw(page)
        
        # 等待讀取並截圖
        #page.wait_for_load_state("networkidle")
        #page.screenshot(path="search_result.png")
        #print("截圖已存檔: search_result.png")

        
        # click options
        print('click options')
        page.locator('#xf2').click()
        time.sleep(1)

        # Exact match
        print('click 進入工作')
        page.locator('a[href="/index/index.html"]').click()
        time.sleep(2)

        # choose Battery type
        battery_no = batteryObj['BatteryTypeNo']
        if(battery_no < 0): # Error No, so finish this task 
            LOG.Add('battery No:[{}] is incorrect, return'.format(battery_no))
            return

        LOG.Add('Choose Battery Type:[{}] No:[{}]'.format(batteryObj['BatteryType'], battery_no))
        page.locator("[class='anniu']").nth(battery_no).click()
        time.sleep(2)      

        # 以下 steps 由 loop 執行 by time
        # 初始化 由第一項Item 執行 idx=0    
        idx = 0
        while True:

            # read real time
            nowDateime = page.locator('#now_datetime').text_content()
            LOG.Add('read time:[{}]'.format(nowDateime))
            datetime_now_obj = datetime.datetime.strptime(nowDateime, "%Y/%m/%d %H:%M:%S")
   
            # task information
            targetDate = batteryObj['Date']
            targetTime = batteryObj['CheckingItems'][idx]['Time']
            targetItem = batteryObj['CheckingItems'][idx]['Item']
            targetItemNo = batteryObj['CheckingItems'][idx]['ItemNo']

            # check if current target has passed
            LOG.Add('Check point A, idx:[{}]'.format(idx))           
            targetDateTime = datetime.datetime.strptime('{} {}'.format(targetDate, targetTime), "%Y/%m/%d %H:%M")            
            LOG.Add('compare real:[{}] target:[{}]'.format(datetime_now_obj.strftime('%H:%M'), targetTime))

            if(datetime_now_obj.strftime('%H:%M') == targetTime): # 同一分鐘
                time.sleep(1)  
            elif(datetime_now_obj > targetDateTime): # 已超過時間
                idx += 1
                # update information
                targetTime = batteryObj['CheckingItems'][idx]['Time']
                targetItem = batteryObj['CheckingItems'][idx]['Item']
                targetItemNo = batteryObj['CheckingItems'][idx]['ItemNo']
                LOG.Add('Check point B, idx:[{}]'.format(idx))
                LOG.Add(batteryObj['CheckingItems'][idx])
                continue
            else: # 時間尚未到達
                LOG.Add('Time is incorrect, wait 20s and check again')
                time.sleep(20)
                continue                 
        
            #choose check-item
            if(targetItemNo < 0): # get error No, so skip this step
                LOG.Add('targetItemNo:[{}] is incorrect, continue...'.format(targetItemNo))
                continue

            item_no = targetItemNo
            LOG.Add('Choose check-item:[{}]'.format(item_no))
            page.locator("[class='button']").nth(item_no).click()

            #click 檢驗
            page.locator("button:has-text('檢驗')").click()
            LOG.Add('Click 檢驗')
            time.sleep(2)

            #click 是
            page.locator("[class='z1']").get_by_text('是').click()
            LOG.Add('Click 是')
            time.sleep(2)

            # save snapshop
            try:    
                # save result
                svImgName = "checkResultImg_{}.png".format(datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
                page.screenshot(path="./pics/{}".format(svImgName))
                LOG.Add("Save Img: {}".format(svImgName))
            except Exception as e:
                LOG.Add_Exception(e)

            # done 1 item, move to next, max =9
            if(idx >= 9):
                break
            idx += 1
            time.sleep(1)

        LOG.Add('end of task, closing...')
        time.sleep(2)
        browser.close()

        return '{}檢驗完成'.format(batteryObj['BatteryType'])

def Page_Key_Pw(page):
    # by placeholder並填入文字
    LOG.Add('key in pw')
    page.get_by_placeholder("帳號").fill(config.GetBatteryWebUser())
    time.sleep(1)
    page.get_by_placeholder("密碼").fill(config.GetBatteryWebPw())
    LOG.Add('key in done')
    time.sleep(1)
    LOG.Add('press enter')
    page.keyboard.press("Enter")
    LOG.Add('wait page...')
    time.sleep(3)

def FileRead(file):
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()
    return content

def TxtToJson(txt):
    obj = {}
    try:
        obj = json.loads(txt)
    except Exception as e:
        LOG.Add_Exception(e)
    return obj

def BatteryTypeMatch(type):
    match type:
        case 'AA':
            return 0
        case 'BB':
            return 1
        case 'CC':
            return 2
        case 'DD':
            return 3
        case 'EE':
            return 4
        case _:          # default
            return -1
        
def BatteryItemNoMatch(item):
    match item:
        case 'aa':
            return 0
        case 'bb':
            return 1
        case 'cc':
            return 2
        case 'dd':
            return 3
        case 'ee':
            return 4
        case 'ff':
            return 5
        case _:          # default
            return -1
        
def InfoEditByJson(oriObj):
    nInfo = TxtToJson(FileRead('BatteryInfoEditFormat.txt'))
    nInfo['Date'] = oriObj['Date']
    nInfo['BatteryType'] = oriObj['BatteryType']
    nInfo['BatteryTypeNo'] = BatteryTypeMatch(nInfo['BatteryType'])

    for idx in range(len(oriObj['CheckingItems'])):
        nInfo['CheckingItems'][idx]['Time'] = oriObj['CheckingItems'][idx]['Time']
        nInfo['CheckingItems'][idx]['Item'] = oriObj['CheckingItems'][idx]['Item']
        nInfo['CheckingItems'][idx]['ItemNo'] = BatteryItemNoMatch(nInfo['CheckingItems'][idx]['Item'])
    
    return nInfo

def ocrPic(file):
    listMsg = OcrReader.RunEasyOcr(file)    
    
    listItem = []
    for i in range(len(listMsg)):
        line = listMsg[i]
        if(i == 1):
            listdate = line.split(":")[1].split('|')
            date = '{}/{}/{}'.format(listdate[0],listdate[1],listdate[2])
        elif(i == 2):
            bttype = line.split(":")[1].replace(' ','')
            btno = BatteryTypeMatch(bttype)
        elif(i >= 4):
            listT = line.rsplit(":", maxsplit=1)
            itamName = listT[1].replace(' ','')
            task = {'Time':listT[0], 'Item':itamName,'ItemNo':BatteryItemNoMatch(itamName)}
            listItem.append(task)
    obj = {'Date':date,'BatteryType':bttype,"BatteryTypeNo": btno,'CheckingItems':listItem}
    LOG.Add('OCR--->\n' + json.dumps(obj))        
    #wr = WriterQQ.Writer(save_name='BatteryInfoByPic')
    #wr.CreateTxt(json.dumps(obj))
    return obj

# do flow
#run()

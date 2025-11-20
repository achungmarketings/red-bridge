from flask import Flask, render_template,request #載入Flask
from flask_mqtt import Mqtt
import pandas as pd
import time
from time import sleep
# from selenium import webdriver

#計算螢幕寬度程式碼
# import tkinter as tk
# root = tk.Tk()          # 產生 tkinter 視窗
# width = root.winfo_screenwidth()
width = 1300

#啟動程式，並指定路徑給圖片使用
#app=Flask(__name__)#建立application 物件
app = Flask(__name__, static_folder="public", static_url_path="/")

#mqtt設定
app.config['MQTT_BROKER_URL'] = 'broker.emqx.io'
app.config['MQTT_BROKER_PORT'] = 1883
app.config['MQTT_REFRESH_TIME'] = 1.0
#建立mqtt 
mqtt = Mqtt(app)
topicx='device99'

#裝置虛擬位置資訊
img=[350,330,400,300,380,200,100]
imgx=[100,200,150,250,300,800,1000]
#裝置訊號資訊
imgdata=[1,0,1,1,0,0,1]

lista=['x1154245','雲林科技大學','x1154246','環球科技大學','x1154247','台大醫院']
listb=['x1154245','a','雲林科技大學','x1154246','a','環球科技大學','x1154247','a','台大醫院','x1154247','b','台大醫院雲林分院']
listc=['x1154245','a','雲林科技大學','a','管理學院大樓A棟','x1154245','a','雲林科技大學','a','管理學院大樓B棟','x1154245','a','雲林科技大學','a','管理學院大樓D棟','x1154245','a','雲林科技大學','a','資訊中心大樓','x1154245','a','雲林科技大學','a','人文學院一館','x1154245','a','雲林科技大學','a','人文學院二館','x1154246','a','環球科技大學','a','環球科技大學','x1154247','a','台大醫院','a','台大醫院','x1154247','b','台大醫院雲林分院','a','台大醫院雲林分院']
listd=['a','1','b','2','c','3','d','4','e','5','f','6']

#建立網站首頁的回應方式-----------------intest.html--------------------------------------------------ok
#抓出權限清單內為1的選單，準備展開--conx1為存放權限清單
conx1=[]
name1=""
nameida=""
@app.route("/")
@app.route("/index")
def index():
    global name1
    global nameida
    global conx1
    name1=""
    conx1=[]
    nameida=""
    return render_template('intest.html')
    #return "hello Flask1"


#===test0============================================================================================
@app.route("/test0", methods=['POST'])
def test0():
    str="歡迎使用本系統"
    global name1
    global nameida
    global conx1
    try:
        name1=request.form['account']
        passw=request.form['password']
        #print(name1)
        #print(passw)
        if name1=="" or name1==None:
            assert False, '無資料無法存檔'
        elif passw=="" or name1==None:
            assert False, '無資料無法存檔'
        else:            
            nameida=useriddata(name1,0)
            if nameida==""  or name1==None:
                assert False, '帳號輸入錯誤'
            else:
                print(nameida)

        passwa=useriddata(name1,2)
        if passw==passwa:
            ##抓出權限清單內為1的選單，準備展開
            conx1=funconn(nameida)
            
            str=f"{name1}=={passw}=={nameida}==歡迎使用本系統"
            return render_template('index.html',name=name1,conx=conx1, str1=str)
        else:
            str=name1+"=="+passw+"=="+"帳號或密碼錯誤"
            return render_template('intest.html', str1=str)
    except AssertionError as msg:
        str=msg
        # print(msg)
        return render_template('intest.html', str1=f"{name1}+{str}")
    except:
        print("error1")
        return render_template('intest.html', str1=str)    


# 在主目錄點選首頁按鈕執行此程式--建立網站主目錄的回應方式-------index.html--------------------ok
@app.route("/test0")
def teste0i():
    try:
        str=""
        # print(nameida)
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    except:
        return render_template('intest.html')

#===test101===使用者帳密設定=========================================================================================
#使用者帳密設定
@app.route("/test101")
def teste101():
    try:
        # print(nameida)
        return render_template('userset01.html' ,conx=conx1)
    except:
        return render_template('intest.html')

#執行form的確定按鈕時，會來執行此function
@app.route("/test101a" , methods=['POST'])
def test101a():
    try:
        uid1=request.form['userid']
        uname1=request.form['username']
        upassw1=request.form['userpass']
        if uid1=="":
            assert False, '無資料無法存檔'
        elif uname1=="":
            assert False, '無資料無法存檔'
        elif upassw1=="":
            assert False, '無資料無法存檔'
        else:
            str="存檔成功"
            #新增資料到使用者            
            insert(uid1,uname1,upassw1)
    except AssertionError as msg:
        str=msg
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    except Exception as e:
        str=name1+"存檔資料錯誤"
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    else:
        try:
            #建立使用者時新增資料到程式清單
            insertprogram(uid1)
        except Exception as e:   
            str=name1+ "複製使用者到權限清單資料錯誤"
            return render_template('index.html',name=name1,conx=conx1, str1=str)
        finally:
            # str=str+""    
            return render_template('index.html',cname=name1,conx=conx1, str1=str)

#點選取消按鈕時執行--回到主畫面
@app.route("/test101c")
def test101c():
    try:
        str=name1+"作業取消"
        # print(conx1)
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    except:
        return render_template('intest.html')

#===test102======程式清單建立======================================================================================
#程式清單建立    
@app.route("/test102")
def teste102():
    try:
        # print(nameida)
        return render_template('programset01.html'  ,name=name1,conx=conx1, str1=str)
    except:
        return render_template('intest.html')

#執行form的確定按鈕時，會來執行此function
@app.route("/test102a", methods=['POST'])
def test102a():
    try:
        proid1=request.form['proid']
        proname1=request.form['proname']
        proexc1=request.form['proexc']
        if proid1=="":
            assert False, '無資料無法存檔'
        elif proname1=="":
            assert False, '無資料無法存檔'
        elif proexc1=="":
            assert False, '無資料無法存檔'
        else:
            str="存檔成功"
            #新增資料到程式清單            
            insertp(proid1,proname1,proexc1)
    except AssertionError as msg:
        str=msg
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    except Exception as e:
        str= name1+"存檔資料錯誤"
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    else:
        try:
            ##建立程式list時新增資料到使用者
            insertuser(proid1)
        except Exception as e:   
            str= name1+"複製使用者到權限清單資料錯誤"
            return render_template('index.html',cname=name1,conx=conx1, str1=str)
        finally:
            # str=""    
            return render_template('index.html',cname=name1,conx=conx1, str1=str)

#好像用不到
@app.route("/test102b", methods=['POST'])
def test102b():
    try:
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    except:
        return render_template('intest.html')

#點選取消按鈕時執行--回到主畫面    
@app.route("/test102c")
def test102c():
    try:
        str=name1+"作業取消"
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    except:
        return render_template('intest.html')

#===test103======程式權限設定暨清單查詢======================================================================================
#程式權限設定暨清單查詢
@app.route("/test103")
def teste103():
    try:
        columnpower=['poweruserid','powerpid','pcheck']
        data=powerlistdata()
        print(nameida)
        return render_template('powerset01.html' ,columnpower1=columnpower,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')
#似乎用不到
@app.route("/test103a")
def test103a():
    try:
        uid1=request.form['userid']
        uname1=request.form['username']
        upassw1=request.form['userpass']
        print(uid1,uname1,upassw1)
        str=""
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    except:
        return render_template('intest.html')
#似乎用不到
@app.route("/test103b")
def test103b():
    try:
        str=""
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    except:
        return render_template('intest.html')

#點按刪除按鈕執行
@app.route("/test103del")
def test103del():
    poweruserid=request.args.get('poweruserid')
    powerpid=request.args.get('powerpid')
    # print("poweruserid=",poweruserid,"  powerpid=",powerpid)
    # print("test")
    try:
        columnpower=['poweruserid','powerpid','pcheck']
        data=powerlistdata()
        print(nameida)
        return render_template('powerset01.html' ,columnpower1=columnpower,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')    

#點按編輯按鈕執行    
@app.route("/test103editf", methods=['POST'])
def test103editf():
    radio1=request.form['radio1']

    poweruserid=request.args.get('poweruserid')
    powerpid=request.args.get('powerpid')
    # textpcheck=request.args.get('textpcheck')

    # print("poweruserid=",poweruserid,"  powerpid=",powerpid,"  textpcheck=",textpcheck, "  radio1=",radio1)
    # print("")
    powerlistedit(poweruserid,powerpid,radio1)

    try:
        columnpower=['poweruserid','powerpid','pcheck']
        data=powerlistdata()
        print(nameida)
        return render_template('powerset01.html' ,columnpower1=columnpower,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#===test104===使用者清單查詢暨帳密修改=========================================================================================
#使用者清單查詢暨帳密修改    
@app.route("/test104")
def teste104():
    # try:
        columnuser=['userid','username','passw']
        
        #抓取使用者清單做查詢用
        data=userlistdata()
        print(nameida)
        return render_template('userslist01.html' ,columnuser1=columnuser,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    
    # except:
    #     return render_template('intest.html')

#點按刪除按鈕執行
@app.route("/test104del")
def test104del():
    userid1=request.args.get('userid')
    print("userid=",userid1)

    userdel(userid1)
    prgmlistdel(userid1)
    try:
        columnuser=['userid','username','passw']
        data=userlistdata()
        print(nameida)
        return render_template('userslist01.html' ,columnuser1=columnuser,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html') 

#點按編輯按鈕執行     
@app.route("/test104editf", methods=['POST'])
def test104editf():
    username=request.form['text1']

    userid=request.args.get('userid')
    # powerpid=request.args.get('powerpid')
    # textpcheck=request.args.get('textpcheck')

    print("userid=",userid,"  username=",username, "   len=",len(username))
    # print("")
    if len(username)>0:
        userlistedit(userid,username)
        print("")

    try:
        columnuser=['userid','username','passw']
        data=userlistdata()
        print(nameida)
        return render_template('userslist01.html' ,columnuser1=columnuser,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#===test105===程式清單查詢暨名稱修改=========================================================================================
#程式清單查詢暨名稱修改    
@app.route("/test105")
def teste105():
    try:
        columnprgm=['pid','pname','pconn']
        data=prgmlistdata()
        print(nameida)
        return render_template('programlist01.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#點按刪除按鈕執行
@app.route("/test105del")
def test105del():
    pid=request.args.get('pid')

    print("pid=",pid)
    programdel(pid)
    prgmlistdeldepp(pid)

    try:
        columnprgm=['pid','pname','pconn']
        data=prgmlistdata()
        print(nameida)
        return render_template('programlist01.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')  

#點按編輯按鈕執行    
@app.route("/test105editf", methods=['POST'])
def test105editf():
    text1=request.form['text1']

    pid=request.args.get('pid')
    # powerpid=request.args.get('powerpid')
    # textpcheck=request.args.get('textpcheck')

    print("pid=",pid,"  text1=",text1, "   len=",len(text1))
    # print("")
    if len(text1)>0:
        programlistedit(pid,text1)

    try:
        columnprgm=['pid','pname','pconn']
        data=prgmlistdata()
        print(nameida)
        return render_template('programlist01.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#點按編輯按鈕執行    
@app.route("/test105editp", methods=['POST'])
def test105editp():
    text2=request.form['text2']

    pid=request.args.get('pid')
    # powerpid=request.args.get('powerpid')
    # textpcheck=request.args.get('textpcheck')

    print("pid=",pid,"  text2=",text2, "   len=",len(text2))
    # print("")
    if len(text2)>0:
        programlisteditp(pid,text2)

    try:
        columnprgm=['pid','pname','pconn']
        data=prgmlistdata()
        print(nameida)
        return render_template('programlist01.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#===test106=============================================================================================
#程式權限設定暨清單查詢-測試用    
@app.route("/test106")
def teste106():
    try:
        columnpower=['poweruserid','powerpid','pcheck']
        data=powerlistdata()
        print(nameida)
        return render_template('powerlist01.html' ,columnpower1=columnpower,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

@app.route("/test106del")
def test106del():
    poweruserid=request.args.get('poweruserid')
    powerpid=request.args.get('powerpid')
    print("poweruserid=",poweruserid,"  powerpid=",powerpid)
    # print("test")
    try:
        columnpower=['poweruserid','powerpid','pcheck']
        data=powerlistdata()
        print(nameida)
        return render_template('powerlist01.html' ,columnpower1=columnpower,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')    

@app.route("/test106edit")
def test106edit():
    poweruserid=request.args.get('poweruserid')
    powerpid=request.args.get('powerpid')
    textpcheck=request.args.get('textpcheck')
    textpcheck1=request.args.get('textpcheck1')
    print("poweruserid=",poweruserid,"  powerpid=",powerpid,"  textpcheck=",textpcheck,"  textpcheck1=",textpcheck1)
    print("")
    try:
        columnpower=['poweruserid','powerpid','pcheck']
        data=powerlistdata()
        print(nameida)
        return render_template('powerlist01.html' ,columnpower1=columnpower,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

@app.route("/test106editf", methods=['POST'])
def test106editf():
    radio1=request.form['radio1']

    poweruserid=request.args.get('poweruserid')
    powerpid=request.args.get('powerpid')
    textpcheck=request.args.get('textpcheck')

    print("poweruserid=",poweruserid,"  powerpid=",powerpid,"  textpcheck=",textpcheck, "  radio1=",radio1)
    print("")
    powerlistedit(poweruserid,powerpid,radio1)

    try:
        columnpower=['poweruserid','powerpid','pcheck']
        data=powerlistdata()
        print(nameida)
        return render_template('powerlist01.html' ,columnpower1=columnpower,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')
#===pro101===客戶資料新增==========================================================================================
#客戶資料新增
@app.route("/pro101")
def program101():
    try:
        print(nameida)
        return render_template('customset01.html', conx=conx1)
    except:
        return render_template('intest.html')

#執行form的確定按鈕時，會來執行此function
@app.route("/pro101insert" , methods=['POST'])
def pro101insert():
    try:
        customid=request.form['customid']
        customname=request.form['customname']
        cmanname=request.form['cmanname']
        cmanline_id=request.form['cmanline_id']
        cmantel=request.form['cmantel']
        cadd=request.form['cadd']
        ccoordinate=request.form['ccoordinate']
        if customid=="":
            assert False, '無資料無法存檔'
        elif customname=="":
            assert False, '無資料無法存檔'
        elif cmanname=="":
            assert False, '無資料無法存檔'
        else:
            str="存檔成功"
            #新增資料到使用者            
            insertcustomer(customid,customname,cmanname,cmanline_id,cmantel,cadd,ccoordinate)
            return render_template('index.html',cname=name1,conx=conx1, str1=str)
    except AssertionError as msg:
        str=msg
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    except Exception as e:
        str=name1+"存檔資料錯誤"
        return render_template('index.html',name=name1,conx=conx1, str1=str)
#===pro102====客戶分公司建立===================================================================================        
#客戶分公司建立
@app.route("/pro102")
def program102():
    try:
        print(nameida)
        return render_template('subcompany1.html', conx=conx1)
    except:
        return render_template('intest.html')

#執行form的確定按鈕時，會來執行此function-@app.route("/pro102insert" , methods=['GET', 'POST'])
@app.route("/pro102insert" , methods=['POST'])
def pro102insert():
    print("")
    customid=request.form['customid']
    subcid=request.form['subcid']
    subcompanyname=request.form['subcompanyname']
    print("customid=",customid,"  subcid=",subcid,"  subcompanyname=",subcompanyname)
    if customid=="":
        print('無資料無法存檔')
    elif subcid=="":
        print('無資料無法存檔')
    elif subcompanyname=="":
        print('無資料無法存檔')
    else:
        str="存檔成功"
        #新增資料到使用者            
        insertsubcompany(customid,subcid,subcompanyname)
        return render_template('index.html',name=name1,conx=conx1, str1=str)

#===pro105===樓層代號維護&建立====================================================================================
#樓層代號維護&建立
@app.route("/pro105")
def program105():
    try:
        columnprgm=['subcbfloorid','subcbflrname']
        data=floordata()
        print(nameida)
        return render_template('floor_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    
    except:
        return render_template('intest.html')

#執行form的確定按鈕時，會來執行此function
@app.route("/pro105insert" , methods=['POST'])
def pro105insert():
    columnprgm=['subcbfloorid','subcbflrname']
    try:
        subcbfloorid=request.form['subcbfloorid']
        subcbflrname=request.form['subcbflrname']
        if subcbfloorid=="":
            assert False, '無資料無法存檔'
        elif subcbflrname=="":
            assert False, '無資料無法存檔'
        else:
            str="存檔成功"
            #新增資料到使用者            
            insertfloor(subcbfloorid,subcbflrname)

            columnprgm=['subcbfloorid','subcbflrname']
            data=floordata()
            print(nameida)
            return render_template('floor_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
                
    except AssertionError as msg:
        str=msg
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    except Exception as e:
        str=name1+"存檔資料錯誤"
        return render_template('index.html',name=name1,conx=conx1, str1=e)        

#點按編輯按鈕執行    
@app.route("/pro105editf", methods=['POST'])
def pro105editf():
    text1=request.form['text1']

    pid=request.args.get('pid')
    # powerpid=request.args.get('powerpid')
    # textpcheck=request.args.get('textpcheck')

    print("pid=",pid,"  text1=",text1, "   len=",len(text1))
    # print("")
    if len(text1)>0:
        flooredit(pid,text1)
    
    try:
        columnprgm=['subcbfloorid','subcbflrname']
        data=floordata()
        print(nameida)
        return render_template('floor_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    
    except:
        return render_template('intest.html')

@app.route("/pro105del")
def pro105del():
    pid=request.args.get('pid')

    print("pid=",pid)
    floordel(pid)

    try:
        columnprgm=['subcbfloorid','subcbflrname']
        data=floordata()
        print(nameida)
        return render_template('floor_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    
    except:
        return render_template('intest.html')

#===pro106===客戶資料新增==========================================================================================
#客戶資料新增
@app.route("/pro106")
def program106():
    try:
        columnprgm=['customid','customname','cmanname','cmanline_id','cmantel','cadd','ccoordinate']
        data=customerdata()
        print(nameida)
        return render_template('customer_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#執行form的確定按鈕時，會來執行此function
@app.route("/pro106insert" , methods=['POST'])
def pro106insert():
    try:
        columnprgm=['customid','customname','cmanname','cmanline_id','cmantel','cadd','ccoordinate']
        customid=request.form['customid']
        customname=request.form['customname']
        cmanname=request.form['cmanname']
        cmanline_id=request.form['cmanline_id']
        cmantel=request.form['cmantel']
        cadd=request.form['cadd']
        ccoordinate=request.form['ccoordinate']
        print("customid=",customid,"  customname=",customname,"  cmanname=",cmanname,"  cmanline_id=",cmanline_id,"  cmantel=",cmantel,"  cadd=",cadd,"  ccoordinate=",ccoordinate)
        if customid=="":
            assert False, '無資料無法存檔'
        elif customname=="":
            assert False, '無資料無法存檔'
        else:
            str="存檔成功"
            #新增資料到使用者            
            insertcustomer(customid,customname,cmanname,cmanline_id,cmantel,cadd,ccoordinate)
            columnprgm=['customid','customname','cmanname','cmanline_id','cmantel','cadd','ccoordinate']
            data=customerdata()
            return render_template('customer_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)

    except AssertionError as msg:
        str=msg
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    except Exception as e:
        str=name1+"存檔資料錯誤"

        return render_template('index.html',name=name1,conx=conx1, str1=e)        

#點按編輯按鈕執行    
@app.route("/pro106editf", methods=['POST'])
def pro106editf():
    text1=request.form['text1']

    pid=request.args.get('pid')
    # powerpid=request.args.get('powerpid')
    # textpcheck=request.args.get('textpcheck')

    print("pid=",pid,"  text1=",text1, "   len=",len(text1))
    # print("")
    if len(text1)>0:
        customeredit(pid,text1)
    
    try:
        columnprgm=['customid','customname','cmanname','cmanline_id','cmantel','cadd','ccoordinate']
        data=customerdata()
        print(nameida)
        return render_template('customer_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

@app.route("/pro106newsub")
def pro106newsub():
    pid=request.args.get('pid')

    print("pid=",pid)
    # customerdel(pid)

    try:
        columnprgm=['customid','subcid','subcompanyname']
        data=subcompanydataselect(pid)
        print(nameida)
        return render_template('subcompany_create_only.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width,subid=pid)
    except:
        return render_template('intest.html')


@app.route("/pro106del")
def pro106del():
    pid=request.args.get('pid')

    print("pid=",pid)
    customerdel(pid)

    try:
        columnprgm=['customid','customname','cmanname','cmanline_id','cmantel','cadd','ccoordinate']
        data=customerdata()
        print(nameida)
        return render_template('customer_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')


#===pro107===客戶分公司subcompany資料新增==========================================================================================
#客戶資料新增
@app.route("/pro107")
def program107():
    try:
        columnprgm=['customid','subcid','subcompanyname']
        data=subcompanydata()
        print(nameida)
        return render_template('subcompany_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#執行form的確定按鈕時，會來執行此function
@app.route("/pro107insert" , methods=['POST'])
def pro107insert():
    try:

        customid=request.form['customid']
        subcid=request.form['subcid']
        subcompanyname=request.form['subcompanyname']
        print("customid=",customid,"  subcid=",subcid,"  subcompanyname=",subcompanyname)
        if customid=="":
            print('無資料無法存檔')
        elif subcid=="":
            print('無資料無法存檔')
        elif subcompanyname=="":
            print('無資料無法存檔')
        else:
            str="存檔成功"
            #新增資料到使用者            
            insertsubcompany(customid,subcid,subcompanyname)
            columnprgm=['customid','subcid','subcompanyname']
            data=subcompanydata()
            print(nameida)
            return render_template('subcompany_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)

    except AssertionError as msg:
        str=msg
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    except Exception as e:
        str=name1+"存檔資料錯誤"
        return render_template('index.html',name=name1,conx=conx1, str1=e)        

#執行form的確定按鈕時，會來執行此function
@app.route("/pro107insertonly" , methods=['POST'])
def pro107insertonly():
    try:

        customid=request.form['customid']
        subcid=request.form['subcid']
        subcompanyname=request.form['subcompanyname']
        print("customid=",customid,"  subcid=",subcid,"  subcompanyname=",subcompanyname)
        if customid=="":
            print('無資料無法存檔')
        elif subcid=="":
            print('無資料無法存檔')
        elif subcompanyname=="":
            print('無資料無法存檔')
        else:
            str="存檔成功"
            #新增資料到使用者            
            insertsubcompany(customid,subcid,subcompanyname)
            columnprgm=['customid','subcid','subcompanyname']
            # data=subcompanydata()
            data=subcompanydataselect(customid)
            print("nameida=",nameida)
            # print("customid=",customid)
            return render_template('subcompany_create_only.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width,subid=customid)

    except AssertionError as msg:
        str=msg
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    except Exception as e:
        str=name1+"存檔資料錯誤"
        return render_template('index.html',name=name1,conx=conx1, str1=e)        

#點按編輯按鈕執行    
@app.route("/pro107editf", methods=['POST'])
def pro107editf():
    text1=request.form['text1']

    pid=request.args.get('pid')
    subcompany1=request.args.get('subcompany')
    # powerpid=request.args.get('powerpid')
    # textpcheck=request.args.get('textpcheck')

    print("pid=",pid,"subcompany1=",subcompany1,"  text1=",text1, "   len=",len(text1))
    # print("")
    if len(text1)>0:
        subcompanyedit(pid,subcompany1,text1)
        # print("pid=",pid,"subcompany1=",subcompany1,"  text1=",text1, "   len=",len(text1))
    
    try:
        columnprgm=['customid','subcid','subcompanyname']
        data=subcompanydata()
        print(nameida)
        return render_template('subcompany_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

@app.route("/pro107editonly", methods=['POST'])
def pro107editonly():
    text1=request.form['text1']

    pid=request.args.get('pid')
    subcompany1=request.args.get('subcompany')
    # powerpid=request.args.get('powerpid')
    # textpcheck=request.args.get('textpcheck')

    print("pid=",pid,"subcompany1=",subcompany1,"  text1=",text1, "   len=",len(text1))
    # print("")
    if len(text1)>0:
        subcompanyedit(pid,subcompany1,text1)

        # print("pid=",pid,"subcompany1=",subcompany1,"  text1=",text1, "   len=",len(text1))
    
    try:
        columnprgm=['customid','subcid','subcompanyname']
        # data=subcompanydata()
        data=subcompanydataselect(pid)
        print(nameida)
        # return render_template('subcompany_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
        return render_template('subcompany_create_only.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width,subid=pid)
    except:
        return render_template('intest.html')

@app.route("/pro107del")
def pro107del():
    pid=request.args.get('pid')
    subcompany1=request.args.get('subcompany')

    print("pid=",pid)
    subcompanydel(pid,subcompany1)

    try:
        columnprgm=['customid','subcid','subcompanyname']
        data=subcompanydata()
        print(nameida)
        return render_template('subcompany_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

@app.route("/pro107delonly")
def pro107delonly():
    pid=request.args.get('pid')
    subcompany1=request.args.get('subcompany')

    print("pid=",pid)
    subcompanydel(pid,subcompany1)

    try:
        columnprgm=['customid','subcid','subcompanyname']
        data=subcompanydataselect(pid)
        # data=subcompanydata()
        print(nameida)
        return render_template('subcompany_create_only.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

@app.route("/pro107newbuilding")
def pro107newbuilding():
    pid=request.args.get('pid')
    subcompany=request.args.get('subcompany')

    print("pid=",pid)

    try:
        columnprgm=['customid','subcid','subcbuildid','subcbname']
        data=buildingdataselect(pid,subcompany)
        # data=buildingdata()
        print(nameida)
        # print(data)
        # return render_template('building_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width,cutomerid=pid,subcompany=subcompany)
        return render_template('building_create_only.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width,cutomerid=pid,subcompany=subcompany)
    except:
        return render_template('intest.html')

#===pro108===客戶建築物資料新增==========================================================================================
#客戶建築物資料新增
@app.route("/pro108")
def program108():
    try:
        columnprgm=['customid','subcid','subcbuildid','subcbname']
        data=buildingdata()
        
        print(nameida)
        return render_template('building_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    
    except:
        return render_template('intest.html')
# pro108createbuilding
#執行form的確定按鈕時，會來執行此function
@app.route("/pro108insert" , methods=['POST'])
def pro108insert():
    try:
        columnprgm=['customid','subcid','subcbuildid','subcbname']
        customid=request.form['customid']
        subcid=request.form['subcid']
        subcbuildid=request.form['subcbuildid']
        subcbname=request.form['subcbname']

        subcbupfloor=request.form['subcbupfloor']
        subcbdownfloor=request.form['subcbdownfloor']
        print("customid=",customid,"  subcid=",subcid,"  subcbuildid=",subcbuildid,"  subcbname=",subcbname,"  subcbupfloor=",subcbupfloor,"  subcbdownfloor=",subcbdownfloor)
        
        if customid=="":
            assert False, '無資料無法存檔'
        elif subcid=="":
            assert False, '無資料無法存檔'
        else:
            str="存檔成功"
            #新增資料到建築物資料庫            
            insertbuilding(customid,subcid,subcbuildid,subcbname)
            #新增資料到floor
            if subcbupfloor!="":
                insertfloorup(customid,subcid,subcbuildid,subcbupfloor,subcbdownfloor)
            if subcbdownfloor!="":
                insertfloordown(customid,subcid,subcbuildid,subcbupfloor,subcbdownfloor)

            columnprgm=['customid','subcid','subcbuildid','subcbname']
            data=buildingdata()
        
            print(nameida)
            return render_template('building_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    
    except AssertionError as msg:
        str=msg
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    except Exception as e:
        str=name1+"存檔資料錯誤"
        return render_template('index.html',name=name1,conx=conx1, str1=e)         

#執行form的確定按鈕時，會來執行此function
@app.route("/pro108insertonly" , methods=['POST'])
def pro108insertonly():
    try:
        columnprgm=['customid','subcid','subcbuildid','subcbname']
        customid=request.form['customid']
        subcid=request.form['subcid']
        subcbuildid=request.form['subcbuildid']
        subcbname=request.form['subcbname']

        subcbupfloor=request.form['subcbupfloor']
        subcbdownfloor=request.form['subcbdownfloor']
        print("customid=",customid,"  subcid=",subcid,"  subcbuildid=",subcbuildid,"  subcbname=",subcbname,"  subcbupfloor=",subcbupfloor,"  subcbdownfloor=",subcbdownfloor)
        # print("customid=",customid,"  subcid=",subcid,"  subcbuildid=",subcbuildid,"  subcbname=",subcbname)
        if customid=="":
            assert False, '無資料無法存檔'
        elif subcid=="":
            assert False, '無資料無法存檔'
        else:
            str="存檔成功"
            #新增資料到使用者            
            insertbuilding(customid,subcid,subcbuildid,subcbname)
            #新增資料到floor
            if subcbupfloor!="":
                insertfloorup(customid,subcid,subcbuildid,subcbupfloor,subcbdownfloor)
            if subcbdownfloor!="":
                insertfloordown(customid,subcid,subcbuildid,subcbupfloor,subcbdownfloor)

            columnprgm=['customid','subcid','subcbuildid','subcbname']
            # data=buildingdata()
            data=buildingdataselect(customid,subcid)
        
            print(nameida)
            # return render_template('building_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
            return render_template('building_create_only.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width,cutomerid=customid,subcompany=subcid)
    except AssertionError as msg:
        str=msg
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    except Exception as e:
        str=name1+"存檔資料錯誤"
        return render_template('index.html',name=name1,conx=conx1, str1=e)         

#點按編輯按鈕執行    
@app.route("/pro108editf", methods=['POST'])
def pro108editf():
    text1=request.form['text1']

    pid=request.args.get('pid')
    subcompany=request.args.get('subcompany')
    building=request.args.get('building')

    print("pid=",pid,"  subcompany=",subcompany,"  building=",building,"  text1=",text1, "   len=",len(text1))
    # print("")
    if len(text1)>0:
        buildingedit(pid,subcompany,building,text1)
    
    try:
        columnprgm=['customid','subcid','subcbuildid','subcbname']
        data=buildingdata()
        
        print(nameida)
        return render_template('building_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    
    except:
        return render_template('intest.html')

#點按編輯按鈕執行    
@app.route("/pro108editonly", methods=['POST'])
def pro108editonly():
    text1=request.form['text1']

    pid=request.args.get('pid')
    subcompany=request.args.get('subcompany')
    building=request.args.get('building')

    print("pid=",pid,"  subcompany=",subcompany,"  building=",building,"  text1=",text1, "   len=",len(text1))
    # print("")
    if len(text1)>0:
        buildingedit(pid,subcompany,building,text1)
    
    try:
        columnprgm=['customid','subcid','subcbuildid','subcbname']
        # data=buildingdata()
        data=buildingdataselect(pid,subcompany)
        print(nameida)
        # return render_template('building_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
        return render_template('building_create_only.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width,cutomerid=pid,subcompany=subcompany)

    except:
        return render_template('intest.html')

@app.route("/pro108del")
def pro108del():
    pid=request.args.get('pid')

    subcompany=request.args.get('subcompany')
    building=request.args.get('building')

    print("pid=",pid)
    #刪除建築物
    buildingdel(pid,subcompany,building)
    #刪除建築物，順便刪除樓層
    buildingaddfloordel(pid,subcompany,building)

    try:
        columnprgm=['customid','subcid','subcbuildid','subcbname']
        data=buildingdata()
        
        print(nameida)
        return render_template('building_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    
    except:
        return render_template('intest.html')

@app.route("/pro108delonly")
def pro108delonly():
    pid=request.args.get('pid')

    subcompany=request.args.get('subcompany')
    building=request.args.get('building')

    print("pid=",pid)
    #刪除建築物
    buildingdel(pid,subcompany,building)
    #刪除建築物，順便刪除樓層
    buildingaddfloordel(pid,subcompany,building)

    try:
        columnprgm=['customid','subcid','subcbuildid','subcbname']
        # data=buildingdata()
        data=buildingdataselect(pid,subcompany)
        print(nameida)
        # return render_template('building_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
        return render_template('building_create_only.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width,cutomerid=pid,subcompany=subcompany)

    except:
        return render_template('intest.html')

#===pro109===客戶建築物樓層locatedinfo資料新增==========================================================================================
#客戶建築物樓層資料新增
@app.route("/pro109")
def program109():
    try:
        columnprgm=['customid','subcid','subcbuildid','subcbfloorid','subcbflrname','locationid']
        data=locatedinfodata()
        
        print(nameida)
        return render_template('locatedinfo_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    
    except:
        return render_template('intest.html')

#執行form的確定按鈕時，會來執行此function
@app.route("/pro109insert" , methods=['POST'])
def pro109insert():
    try:
        columnprgm=['customid','subcid','subcbuildid','subcbfloorid','subcbflrname','locationid']
        customid=request.form['customid']
        subcid=request.form['subcid']
        subcbuildid=request.form['subcbuildid']
        subcbfloorid=request.form['subcbfloorid']
        subcbflrname=request.form['subcbflrname']
        locationid=request.form['locationid']
        
        print("customid=",customid,
              "  subcid=",subcid,
              "  subcbuildid=",subcbuildid,
              "  subcbfloorid=",subcbfloorid,
              "  subcbflrname=",subcbflrname,
              "  locationid=",locationid)

        if customid=="":
            assert False, '無資料無法存檔'
        elif subcid=="":
            assert False, '無資料無法存檔'
        elif subcbuildid=="":
            assert False, '無資料無法存檔'
        elif subcbfloorid=="":
            assert False, '無資料無法存檔'
        else:
            str="存檔成功"
            #新增資料到使用者            
            insertlocatedinfo(customid,subcid,subcbuildid,subcbfloorid,subcbflrname,locationid)

            columnprgm=['customid','subcid','subcbuildid','subcbfloorid','subcbflrname','locationid']
            data=locatedinfodata()
        
            print(nameida)
            return render_template('locatedinfo_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    
    except AssertionError as msg:
        str=msg
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    except Exception as e:
        str=name1+"存檔資料錯誤"

        return render_template('index.html',name=name1,conx=conx1, str1=e)        

#點按編輯按鈕執行    
@app.route("/pro109editf", methods=['POST'])
def pro109editf():
    text1=request.form['text1']

    pid=request.args.get('pid')
    subcompany=request.args.get('subcompany')
    building=request.args.get('building')
    floor=request.args.get('floor')

    print("pid=",pid," subcompany=",subcompany,"  building=",building," floor=",floor,"  text1=",text1, "   len=",len(text1))
    # print("")
    if len(text1)>0:
        locatedinfoedit(pid, subcompany, building, floor, text1)
    
    try:
        columnprgm=['customid','subcid','subcbuildid','subcbfloorid','subcbflrname','locationid']
        data=locatedinfodata()
        
        print(nameida)
        return render_template('locatedinfo_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

@app.route("/pro109del")
def pro109del():
    pid=request.args.get('pid')

    subcompany=request.args.get('subcompany')
    building=request.args.get('building')
    floor=request.args.get('floor')

    print("pid=",pid)
    locatedinfodel(pid,subcompany,building,floor)

    try:
        columnprgm=['customid','subcid','subcbuildid','subcbfloorid','subcbflrname','locationid']
        data=locatedinfodata()
        
        print(nameida)
        return render_template('locatedinfo_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#===pro201===裝置位置建立====================================================================================
#裝置位置建立
@app.route("/pro201")
def program201():
    try:
        columnprgm=['productid','locationid','a','b','c','d']
        data=productlocateddatax()
        # data=productlocateddata()
        print(nameida)
        return render_template('productlocated_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#執行form的確定按鈕時，會來執行此function
@app.route("/pro201insert" , methods=['POST'])
def pro201insert():
    columnprgm=['productid','locationid']
    try:
        productid=request.form['productid']
        locationid=request.form['locationid']
        if productid=="":
            assert False, '無資料無法存檔'
        elif locationid=="":
            assert False, '無資料無法存檔'
        else:
            str="存檔成功"
            #新增資料到使用者            
            insertproductlocated(productid,locationid)
            
            columnprgm=['productid','locationid','a','b','c','d']
            data=productlocateddatax()
            # data=productlocateddata()
            return render_template('productlocated_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
            # return render_template('productlocated_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except AssertionError as msg:
        str=msg
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    except Exception as e:
        str=name1+"存檔資料錯誤"
        return render_template('index.html',name=name1,conx=conx1, str1=str)        

#點按編輯按鈕執行    
@app.route("/pro201editf", methods=['POST'])
def pro201editf():
    text1=request.form['text1']

    pid=request.args.get('pid')
    # powerpid=request.args.get('powerpid')
    # textpcheck=request.args.get('textpcheck')

    print("pid=",pid,"  text1=",text1, "   len=",len(text1))
    # print("")
    if len(text1)>0:
        productlocatededit(pid,text1)
    
    try:
        columnprgm=['productid','locationid','a','b','c','d']
        data=productlocateddatax()
        # data=productlocateddata()
        print(nameida)
        return render_template('productlocated_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

@app.route("/pro201del")
def pro201del():
    pid=request.args.get('pid')

    print("pid=",pid)
    productlocateddel(pid)

    try:
        columnprgm=['productid','locationid','a','b','c','d']
        data=productlocateddatax()
        # data=productlocateddata()
        print(nameida)
        return render_template('productlocated_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

# @app.route("/pro201import")
# def pro201import():
#     #pro201import
#     try:
#         str=name1+"作業取消"
#         # print(conx1)
#         return render_template('index.html',name=name1,conx=conx1, str1=str)
#     except:
#         return render_template('intest.html')

@app.route("/pro201importx" , methods=['POST'])
def pro201importx():
    #pro201import
    file = request.files['file']
    # print("file=",file)
    data = pd.read_excel(file , header=None)#把檔案讀進來header=None
    # data = pd.read_excel(file , header=0)#把檔案讀進來header=None
    # data = pd.read_excel(file , , sheet_name=None)#把檔案讀進來
    # data = pd.read_excel(file , nrows=10)#把檔案讀進來
    # data = pd.read_excel(file,header=[0,1])#把檔案讀進來, header=2
    # print(data)
    # print(data.iloc[2])
    # print(data.head())
    # print("data['x'][0]=",data["x"])
    # i=0
    # print("len(data)=",len(data))
    for i in range(len(data)):
        # print(data.at[i,0],data.at[i,1])
        productid=data.at[i,0]
        locationid=data.at[i,1]
        productexist=productexistcheck(productid)
        if productexist==0:
            print("insert  ",productid,"  and  ",locationid)
            insertproductlocated(productid,locationid)
        else:
            print("productexist=",productexist)
    
    # print("data.at[0, 0]=",data.at[0, 0])  #無欄位名稱(欄位名稱為0,1,2,3.....)
    # print("data.at[0, x]=",data.at[0, "x"])  #有欄位名稱
    # print("data.iloc[0]=",data.iloc[0])  #第0筆資料列印

    try:
        columnprgm=['productid','locationid','a','b','c','d']
        data=productlocateddatax()
        # data=productlocateddata()
        print(nameida)
        return render_template('productlocated_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#===pro202===裝置虛擬位置建立====================================================================================
#裝置虛擬位置建立
@app.route("/pro202")
def program202():
    try:
        columnprgm=['productid','yrod','xrod']
        data=productcoordinatedata()
        print(nameida)
        return render_template('productcoordinate_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#執行form的確定按鈕時，會來執行此function
@app.route("/pro202insert" , methods=['POST'])
def pro202insert():
    columnprgm=['productid','yrod','xrod']
    try:
        productid=request.form['productid']
        yrod=request.form['yrod']
        xrod=request.form['xrod']
        if productid=="":
            assert False, '無資料無法存檔'
        elif yrod=="":
            assert False, '無資料無法存檔'
        elif xrod=="":
            assert False, '無資料無法存檔'
        else:
            str="存檔成功"
            #新增資料到使用者            
            insertproductcoordinate(productid,yrod,xrod)
            data=productcoordinatedata()
            return render_template('productcoordinate_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except AssertionError as msg:
        str=msg
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    except Exception as e:
        str=name1+"存檔資料錯誤"
        return render_template('index.html',name=name1,conx=conx1, str1=str)        

#點按編輯按鈕執行    
@app.route("/pro202editf", methods=['POST'])
def pro202editf():
    text1=request.form['text1']

    pid=request.args.get('pid')
    # powerpid=request.args.get('powerpid')
    # textpcheck=request.args.get('textpcheck')

    print("pid=",pid,"  text1=",text1, "   len=",len(text1))
    # print("")
    if len(text1)>0:
        productcoordinateedity(pid,text1)

    try:
        columnprgm=['productid','yrod','xrod']
        data=productcoordinatedata()
        print(nameida)
        return render_template('productcoordinate_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#點按編輯按鈕執行    
@app.route("/pro202editfx", methods=['POST'])
def pro202editfx():
    text2=request.form['text2']

    pid=request.args.get('pid')
    # powerpid=request.args.get('powerpid')
    # textpcheck=request.args.get('textpcheck')

    print("pid=",pid,"  text2=",text2, "   len=",len(text2))
    # print("")
    if len(text2)>0:
        productcoordinateeditx(pid,text2)

    try:
        columnprgm=['productid','yrod','xrod']
        data=productcoordinatedata()
        print(nameida)
        return render_template('productcoordinate_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

@app.route("/pro202del")
def pro202del():
    pid=request.args.get('pid')

    print("pid=",pid)
    productcoordinatedel(pid)

    try:
        columnprgm=['productid','yrod','xrod']
        data=productcoordinatedata()
        print(nameida)
        return render_template('productcoordinate_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

# @app.route("/pro202import")
# def pro202import():
#     try:
#         str=name1+"作業取消"
#         print(conx1)
#         return render_template('index.html',name=name1,conx=conx1, str1=str)
#     except:
#         return render_template('intest.html')

@app.route("/pro202importx" , methods=['POST'])
def pro202importx():
    #pro201import
    file = request.files['file']
    # print("file=",file)
    data = pd.read_excel(file , header=None)#把檔案讀進來header=None
    # data = pd.read_excel(file , header=0)#把檔案讀進來header=None
    # data = pd.read_excel(file , , sheet_name=None)#把檔案讀進來
    # data = pd.read_excel(file , nrows=10)#把檔案讀進來
    # data = pd.read_excel(file,header=[0,1])#把檔案讀進來, header=2
    print(data)
    # print(data.iloc[2])
    # print(data.head())
    # print("data['x'][0]=",data["x"])
    # i=0
    # print("len(data)=",len(data))
    for i in range(len(data)):
        print(data.at[i,0],data.at[i,1],data.at[i,2])
        productid=data.at[i,0]
        yrod=data.at[i,1]
        xrod=data.at[i,2]
        productcoordinateexist=productcoordinateexistcheck(productid)
        if productcoordinateexist==0:
            print("insert  ",productid,"  and yrod=",yrod,"  and xrod=",xrod)
            insertproductcoordinate(productid,yrod,xrod)
        else:
            print("productcoordinateexist=",productcoordinateexist)
    
    # print("data.at[0, 0]=",data.at[0, 0])  #無欄位名稱(欄位名稱為0,1,2,3.....)
    # print("data.at[0, x]=",data.at[0, "x"])  #有欄位名稱
    # print("data.iloc[0]=",data.iloc[0])  #第0筆資料列印

    try:
        columnprgm=['productid','yrod','xrod']
        data=productcoordinatedata()
        print(nameida)
        return render_template('productcoordinate_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#===pro203====裝置狀態資料建立===================================================================================
#裝置狀態資料建立
@app.route("/pro203")
def program203():
    try:
        columnprgm=['productid','status','sentdate']
        data=productststusdata()
        print(nameida)
        return render_template('productststus_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#執行form的確定按鈕時，會來執行此function
@app.route("/pro203insert" , methods=['POST'])
def pro203insert():
    columnprgm=['productid','status','sentdate']
    try:
        productid=request.form['productid']
        status=request.form['status']
        sentdate=request.form['sentdate']
        if productid=="":
            assert False, '無資料無法存檔'
        elif status=="":
            assert False, '無資料無法存檔'
        elif sentdate=="":
            assert False, '無資料無法存檔'
        else:
            str="存檔成功"
            #新增資料到使用者            
            insertproductststus(productid,status,sentdate)
            columnprgm=['productid','status','sentdate']
            data=productststusdata()
            return render_template('productststus_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
            # return render_template('productlocated_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except AssertionError as msg:
        str=msg
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    except Exception as e:
        str=name1+"存檔資料錯誤"
        return render_template('index.html',name=name1,conx=conx1, str1=str)        

#點按編輯按鈕執行    
@app.route("/pro203editf", methods=['POST'])
def pro203editf():
    text1=request.form['text1']

    pid=request.args.get('pid')
    # powerpid=request.args.get('powerpid')
    # textpcheck=request.args.get('textpcheck')

    print("pid=",pid,"  text1=",text1, "   len=",len(text1))
    # print("")
    if len(text1)>0:
        productststusedit(pid,text1)
    
    try:
        columnprgm=['productid','status','sentdate']
        data=productststusdata()
        print(nameida)
        return render_template('productststus_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

@app.route("/pro203del")
def pro203del():
    pid=request.args.get('pid')

    print("pid=",pid)
    productststusdel(pid)

    try:
        columnprgm=['productid','status','sentdate']
        data=productststusdata()
        print(nameida)
        return render_template('productststus_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#===pro204=======================================================================================
@app.route("/pro204")
def program204():
    try:
        columnprgm=['productid','locationid']
        data=productlocateddata()
        print(nameida)
        return render_template('productlocated01.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#點按編輯按鈕執行    
@app.route("/pro204editf", methods=['POST'])
def pro204editf():
    text1=request.form['text1']

    pid=request.args.get('pid')
    # powerpid=request.args.get('powerpid')
    # textpcheck=request.args.get('textpcheck')

    print("pid=",pid,"  text1=",text1, "   len=",len(text1))
    # print("")
    if len(text1)>0:
        productlocatededit(pid,text1)

    try:
        columnprgm=['productid','locationid']
        data=productlocateddata()
        print(nameida)
        return render_template('productlocated01.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#===pro205=======================================================================================
@app.route("/pro205")
def program205():
    try:
        columnprgm=['productid','yrod','xrod']
        data=productcoordinatedata()
        print(nameida)
        return render_template('productcoordinate01.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#點按編輯按鈕執行    
@app.route("/pro205editf", methods=['POST'])
def pro205editf():
    text1=request.form['text1']

    pid=request.args.get('pid')
    # powerpid=request.args.get('powerpid')
    # textpcheck=request.args.get('textpcheck')

    print("pid=",pid,"  text1=",text1, "   len=",len(text1))
    # print("")
    if len(text1)>0:
        productcoordinateedity(pid,text1)

    try:
        columnprgm=['productid','yrod','xrod']
        data=productcoordinatedata()
        print(nameida)
        return render_template('productcoordinate01.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#點按編輯按鈕執行    
@app.route("/pro205editfx", methods=['POST'])
def pro205editfx():
    text2=request.form['text2']

    pid=request.args.get('pid')
    # powerpid=request.args.get('powerpid')
    # textpcheck=request.args.get('textpcheck')

    print("pid=",pid,"  text2=",text2, "   len=",len(text2))
    # print("")
    if len(text2)>0:
        productcoordinateeditx(pid,text2)

    try:
        columnprgm=['productid','yrod','xrod']
        data=productcoordinatedata()
        print(nameida)
        return render_template('productcoordinate01.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#===pro206=======================================================================================
@app.route("/pro206")
def program206():
    try:
        columnprgm=['productid','status','sentdate']
        data=productstatusdata()
        print(nameida)
        return render_template('productststus01.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#點按編輯按鈕執行    
@app.route("/pro206editf", methods=['POST'])
def pro206editf():
    text1=request.form['text1']

    pid=request.args.get('pid')
    # powerpid=request.args.get('powerpid')
    # textpcheck=request.args.get('textpcheck')

    print("pid=",pid,"  text1=",text1, "   len=",len(text1))
    # print("")
    if len(text1)>0:
        productstatusedit(pid,text1)

    try:
        columnprgm=['productid','status','sentdate']
        data=productstatusdata()
        print(nameida)
        return render_template('productststus01.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#===pro501=======================================================================================
#燈具平面圖查詢-顯示查詢列
@app.route("/pro501")
def pro501():
    global lista,listb,listc,listd
    lista=getcustomtitle()
    listb=getsubcompanytitle()
    listc=getbuilding()
    listd=getfloor()
    try:
        print(nameida)
        return render_template('picture_query.html', conx=conx1, img=img, imgx=imgx, imgdata=imgdata,lista=lista,listb=listb,listc=listc,listd=listd)
    except:
        return render_template('intest.html')

#燈具平面圖查詢-平面圖顯示    
@app.route("/pro501post" , methods=['POST'])
def pro501post():
    global lista,listb,listc,listd
    lista=getcustomtitle()
    listb=getsubcompanytitle()
    listc=getbuilding()
    listd=getfloor()

    cutomer=request.form['cutomer']
    subcompany=request.form['subcompany']
    building=request.form['building']
    floor=request.form['floor']
    pictureida=cutomer+subcompany+building+floor
    pictureid=cutomer+subcompany+building+floor+".jpg"

    print("cutomer=",cutomer,"  subcompany=",subcompany,"  building=",building,"  floor=",floor,"  pictureid=",pictureid)
    # poweruserid=request.args.get('img')
    # print("poweruserid=",poweruserid, "  radio1=",radio1)

    #依據位置抓取裝置資料
    device=getdevice(pictureida)
    global img,imgx,imgdata
    #依據裝置編號抓取虛擬位置資訊
    img=getimgy(device)#y軸位置
    print("img=",img)

    #依據裝置編號抓取虛擬位置資訊
    imgx=getimgx(device)#y軸位置
    print("img=",imgx)

    #依據裝置編號抓取裝置訊號資訊
    imgdata=getimgdata(device)#y軸位置
    print("imgdata=",imgdata)

    try:
        print(nameida)
        #conx1為可以使用的權限清單
        return render_template('picture_resultqueryv2.html', conx=conx1, img=img, imgx=imgx, imgdata=imgdata, pictureid=pictureid,lista=lista,listb=listb,listc=listc,listd=listd)
    except:
        return render_template('intest.html')

#===pro502====裝置狀態資料篩選===================================================================================
#裝置狀態資料篩選
@app.route("/pro502")
def program502():
    global lista,listb,listc,listd
    lista=getcustomtitle()
    listb=getsubcompanytitle()
    listc=getbuilding()
    listd=getfloor()
    try:
        columnprgm=['productid','locationid','customname','subcompanyname','subcbname','subcbflrname','status','sentdate']
        data=productststusdataquery()
        print(nameida)
        return render_template('productststus_query.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width,lista=lista,listb=listb,listc=listc,listd=listd)
    except:
        return render_template('intest.html')

#燈具平面圖查詢-平面圖顯示    
@app.route("/pro502post" , methods=['POST'])
def pro502post():
    global lista,listb,listc,listd
    lista=getcustomtitle()
    listb=getsubcompanytitle()
    listc=getbuilding()
    listd=getfloor()

    cutomer=request.form['cutomer']
    subcompany=request.form['subcompany']
    building=request.form['building']
    floor=request.form['floor']

    print("cutomer=",cutomer,"  subcompany=",subcompany,"  building=",building,"  floor=",floor)

    try:
        columnprgm=['productid','locationid','customname','subcompanyname','subcbname','subcbflrname','status','sentdate']
        data=productststusdataqueryx(cutomer,subcompany,building,floor)
        print(nameida)
        return render_template('productststus_query.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width,lista=lista,listb=listb,listc=listc,listd=listd)
    except:
        return render_template('intest.html')

#pro502print
@app.route("/pro502print")
def pro502print():
    global lista,listb,listc,listd
    lista=getcustomtitle()
    listb=getsubcompanytitle()
    listc=getbuilding()
    listd=getfloor()
    try:
        columnprgm=['productid','locationid','customname','subcompanyname','subcbname','subcbflrname','status','sentdate']
        data=productststusdataquery()
        print(nameida)
        return render_template('productststus_query.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width,lista=lista,listb=listb,listc=listc,listd=listd)
    except:
        return render_template('intest.html')

#===pro503=======================================================================================
#燈具平面圖查詢-顯示查詢列
@app.route("/pro503")
@app.route("/test107")
def pro503():
    global lista,listb,listc,listd
    lista=getcustomtitle()
    listb=getsubcompanytitle()
    listc=getbuilding()
    listd=getfloor()
    try:
        print(nameida)
        return render_template('pictures.html', conx=conx1, img=img, imgx=imgx, imgdata=imgdata,lista=lista,listb=listb,listc=listc,listd=listd)
    except:
        return render_template('intest.html')

#===pro901===使用者user資料新增&查詢維護==========================================================================================
#客戶資料新增
@app.route("/pro901")
def program901():
    try:
        columnprgm=['userid','username','passw']
        data=userlistdata()
        print(nameida)
        return render_template('user_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    
    except:
        return render_template('intest.html')

#執行form的確定按鈕時，會來執行此function
@app.route("/pro901insert", methods=['POST'])
def pro901insert():
    try:
        uid1=request.form['userid']
        uname1=request.form['username']
        upassw1=request.form['passw']
        print("uid1=",uid1,"  uname1=",uname1,"  upassw1=",upassw1)
        if uid1=="":
            assert False, '無資料無法存檔'
        elif uname1=="":
            assert False, '無資料無法存檔'
        elif upassw1=="":
            assert False, '無資料無法存檔'
        else:
            str="存檔成功"
            #新增資料到使用者            
            insertuserpass(uid1,uname1,upassw1)
            #建立使用者時新增資料到程式清單
            insertprogram(uid1)

            columnprgm=['userid','username','passw']
            data=userlistdata()
            print(nameida)
            return render_template('user_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)  

    except AssertionError as msg:
        str=msg
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    except Exception as e:
        str=name1+"存檔資料錯誤"
        return render_template('index.html',name=name1,conx=conx1, str1=e)
    # else:
    #     try:
    #         #建立使用者時新增資料到程式清單
    #         insertprogram(uid1)
    #     except Exception as e:   
    #         str=name1+ "複製使用者到權限清單資料錯誤"
    #         return render_template('index.html',name=name1,conx=conx1, str1=str)
    #     finally:
    #         # str=str+""    
    #         return render_template('index.html',cname=name1,conx=conx1, str1=str)

#點按編輯按鈕執行    
@app.route("/pro901editf", methods=['POST'])
def pro901editf():
    text1=request.form['text1']

    pid=request.args.get('pid')
    # powerpid=request.args.get('powerpid')
    # textpcheck=request.args.get('textpcheck')

    print("pid=",pid,"  text1=",text1, "   len=",len(text1))
    # print("")
    if len(text1)>0:
        userlistedit(pid,text1)
        # subcompanyedit(pid,text1)
    
    try:
        columnprgm=['userid','username','passw']
        data=userlistdata()
        print(nameida)
        return render_template('user_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#點按編輯按鈕執行    
@app.route("/pro901editpass", methods=['POST'])
def pro901editpass():
    text2=request.form['text2']

    pid=request.args.get('pid')
    # powerpid=request.args.get('powerpid')
    # textpcheck=request.args.get('textpcheck')

    print("pid=",pid,"  text2=",text2, "   len=",len(text2))
    # print("")
    if len(text2)>0:
        userlisteditpass(pid,text2)
        # subcompanyedit(pid,text1)
    
    try:
        columnprgm=['userid','username','passw']
        data=userlistdata()
        print(nameida)
        return render_template('user_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

@app.route("/pro901del")
def pro901del():
    pid=request.args.get('pid')
    print("pid=",pid)

    userdel(pid)
    prgmlistdel(pid)

    try:
        columnprgm=['userid','username','passw']
        data=userlistdata()
        print(nameida)
        return render_template('user_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#===pro902===裝置虛擬位置建立====================================================================================
#裝置虛擬位置建立
@app.route("/pro902")
def program902():
    try:
        columnprgm=['pid','pname','pconn']
        data=prgmlistdata()
        print(nameida)
        return render_template('program_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    
    except:
        return render_template('intest.html')

#執行form的確定按鈕時，會來執行此function
@app.route("/pro902insert" , methods=['POST'])
def pro902insert():
    columnprgm=['pid','pname','pconn']
    try:
        pid=request.form['pid']
        pname=request.form['pname']
        pconn=request.form['pconn']
        if pid=="":
            assert False, '無資料無法存檔'
        elif pname=="":
            assert False, '無資料無法存檔'
        elif pconn=="":
            assert False, '無資料無法存檔'
        else:
            str="存檔成功"
            #新增資料到程式清單
            insertp(pid,pname,pconn)
            ##建立程式list時新增資料到使用者
            insertuser(pid)
            #新增資料到使用者            
            # insertproductcoordinate(productid,yrod,xrod)

            columnprgm=['pid','pname','pconn']
            data=prgmlistdata()
            print(nameida)
            return render_template('program_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    

            # data=productcoordinatedata()
            # return render_template('productcoordinate_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except AssertionError as msg:
        str=msg
        return render_template('index.html',name=name1,conx=conx1, str1=str)
    except Exception as e:
        str=name1+"存檔資料錯誤"
        return render_template('index.html',name=name1,conx=conx1, str1=str)        

#點按編輯按鈕執行    
@app.route("/pro902editf", methods=['POST'])
def pro902editf():
    text1=request.form['text1']

    pid=request.args.get('pid')
    # powerpid=request.args.get('powerpid')
    # textpcheck=request.args.get('textpcheck')

    print("pid=",pid,"  text1=",text1, "   len=",len(text1))
    # print("")
    if len(text1)>0:
        programlistedit(pid,text1)
        # productcoordinateedity(pid,text1)

    try:
        columnprgm=['pid','pname','pconn']
        data=prgmlistdata()
        print(nameida)
        return render_template('program_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    
    except:
        return render_template('intest.html')

#點按編輯按鈕執行    
@app.route("/pro902editconn", methods=['POST'])
def pro902editconn():
    text2=request.form['text2']

    pid=request.args.get('pid')
    # powerpid=request.args.get('powerpid')
    # textpcheck=request.args.get('textpcheck')

    print("pid=",pid,"  text2=",text2, "   len=",len(text2))
    # print("")
    if len(text2)>0:
        programlisteditp(pid,text2)
        # productcoordinateeditx(pid,text2)

    try:
        columnprgm=['pid','pname','pconn']
        data=prgmlistdata()
        # print(nameida)
        return render_template('program_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    
    except:
        return render_template('intest.html')

@app.route("/pro902del")
def pro902del():
    pid=request.args.get('pid')

    print("pid=",pid)
    programdel(pid)
    prgmlistdeldepp(pid)
    # productcoordinatedel(pid)

    try:
        columnprgm=['pid','pname','pconn']
        data=prgmlistdata()
        # print(nameida)
        return render_template('program_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    
    except:
        return render_template('intest.html')

#===pro903======程式權限設定暨清單查詢======================================================================================
#程式權限設定暨清單查詢
@app.route("/pro903")
def pro903():
    try:
        columnprgm=['poweruserid','a','powerpid','s','pcheck']
        # data=powerlistdata()
        data=powerdata()
        # print(nameida)
        # return render_template('program_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
        return render_template('power_setup.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#點按編輯按鈕執行    
@app.route("/pro903editf", methods=['POST'])
def pro903editf():
    radio1=request.form['radio1']

    poweruserid=request.args.get('pid')
    powerpid=request.args.get('powerpid')
    # textpcheck=request.args.get('textpcheck')

    # print("poweruserid=",poweruserid,"  powerpid=",powerpid,"  textpcheck=",textpcheck, "  radio1=",radio1)
    # print("")
    powerlistedit(poweruserid,powerpid,radio1)

    try:
        columnprgm=['poweruserid','a','powerpid','s','pcheck']
        # data=powerlistdata()
        data=powerdata()
        # print(nameida)
        # return render_template('program_create.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
        return render_template('power_setup.html' ,columnprgm1=columnprgm,data1=data,name=name1,conx=conx1, str1=str,width1=width)
    except:
        return render_template('intest.html')

#燈具平面圖查詢-平面圖顯示    
@app.route("/test107post" , methods=['POST'])
def teste107post():
    global lista,listb,listc,listd
    lista=getcustomtitle()
    listb=getsubcompanytitle()
    listc=getbuilding()
    listd=getfloor()

    cutomer=request.form['cutomer']
    subcompany=request.form['subcompany']
    building=request.form['building']
    floor=request.form['floor']
    pictureida=cutomer+subcompany+building+floor
    pictureid=cutomer+subcompany+building+floor+".jpg"

    print("cutomer=",cutomer,"  subcompany=",subcompany,"  building=",building,"  floor=",floor,"  pictureid=",pictureid)
    # poweruserid=request.args.get('img')
    # print("poweruserid=",poweruserid, "  radio1=",radio1)

    #依據位置抓取裝置資料
    device=getdevice(pictureida)
    global img,imgx,imgdata
    #依據裝置編號抓取虛擬位置資訊
    img=getimgy(device)#y軸位置
    # print("img=",img)

    #依據裝置編號抓取虛擬位置資訊
    imgx=getimgx(device)#y軸位置
    # print("img=",imgx)

    #依據裝置編號抓取裝置訊號資訊
    imgdata=getimgdata(device)#y軸位置
    # print("imgdata=",imgdata)

    try:
        print(nameida)
        #conx1為可以使用的權限清單
        return render_template('picture.html', conx=conx1, img=img, imgx=imgx, imgdata=imgdata, pictureid=pictureid,lista=lista,listb=listb,listc=listc,listd=listd)
    except:
        return render_template('intest.html')

@app.route("/test108" , methods=['POST'])
def teste108():
    radio1=request.form['radio1']
    poweruserid=request.args.get('img')
    # print("poweruserid=",poweruserid, "  radio1=",radio1)
    try:
        print(nameida)
        return render_template('picture.html', conx=conx1, img=img, imgx=imgx, imgdata=imgdata)
    except:
        return render_template('intest.html')

#===新增insert=======================================================================================
#新增資料到使用者(test101使用)                        
def insert(x,y,z):#insertuser
    import sqlite3
    conn = sqlite3.connect('tutorial.db')
    cursor = conn.cursor()
    # 插入數據
    cursor.execute("INSERT INTO userpass (userid, username, passw) VALUES (?, ?, ?)", (x, y,z))
    # cursor.execute("INSERT INTO users (name, age) VALUES (?, ?)", ('Bob', 25))
    # 提交改變
    conn.commit()
    conn.close()

#insertuserpass
def insertuserpass(x,y,z):
    import sqlite3
    conn = sqlite3.connect('tutorial.db')
    cursor = conn.cursor()
    # 插入數據
    cursor.execute("INSERT INTO userpass (userid, username, passw) VALUES (?, ?, ?)", (x, y,z))
    # cursor.execute("INSERT INTO users (name, age) VALUES (?, ?)", ('Bob', 25))
    # 提交改變
    conn.commit()
    conn.close()

#新增資料到使用者(test101使用)                        
def insertcustomer(x,y,z,a,b,c,d):
    import sqlite3
    conn = sqlite3.connect('tutorial.db')
    cursor = conn.cursor()
    # 插入數據
    cursor.execute("INSERT INTO customer (customid, customname, cmanname, cmanline_id, cmantel, cadd, ccoordinate) VALUES (?, ?, ?, ?, ?, ?, ?)", (x, y,z,a,b,c,d))
    # cursor.execute("INSERT INTO users (name, age) VALUES (?, ?)", ('Bob', 25))
    # 提交改變
    conn.commit()
    conn.close()

#insertbuilding
def insertbuilding(x,y,z,a):
    import sqlite3
    conn = sqlite3.connect('tutorial.db')
    cursor = conn.cursor()
    # 插入數據
    cursor.execute("INSERT INTO building (customid, subcid, subcbuildid, subcbname) VALUES (?, ?, ?,?)", (x, y,z,a))
    # cursor.execute("INSERT INTO users (name, age) VALUES (?, ?)", ('Bob', 25))
    # 提交改變
    conn.commit()
    conn.close()

#insertlocatedinfo
def insertlocatedinfo(x,y,z,a,b,c):
    import sqlite3
    conn = sqlite3.connect('tutorial.db')
    cursor = conn.cursor()
    # 插入數據
    cursor.execute("INSERT INTO locatedinfo (customid, subcid, subcbuildid, subcbfloorid,subcbflrname,locationid) VALUES (?, ?, ?,?,?,?)", (x, y,z,a,b,c))
    conn.commit()
    conn.close()
#********************************************************************************************************
#insertfloor(customid,subcid,subcbuildid,subcbupfloor,subcbdownfloor)
def insertfloorup(x,y,z,a,b):
    import sqlite3
    #先把樓層編號及樓層抓出來，再配合前面資料，一筆一筆新增
    subcbupfloor=int(a)
    subcbdownfloor=int(b)
    if subcbupfloor>52:
        subcbupfloor=52
    print("x=",x,"  y=",y,"  z=",z,"  subcbupfloor=",subcbupfloor,"  subcbdownfloor=",subcbdownfloor)
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT subcbflrname,subcbfloorid FROM floor")
        rows = cursor.fetchall()       
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)
                # x+=1
        for row in range(0,len(data1),2):
            c=x+y+z+data1[row+1]
            cursor.execute("INSERT INTO locatedinfo (customid, subcid, subcbuildid, subcbfloorid,subcbflrname,locationid) VALUES (?, ?, ?,?,?,?)", (x, y,z,data1[row+1],data1[row],c))
            conn.commit()
            if int(data1[row])>= subcbupfloor:
                break
        # print(data1)
    return 1

#insertfloor(customid,subcid,subcbuildid,subcbupfloor,subcbdownfloor)
def insertfloordown(x,y,z,a,b):
    import sqlite3
    #先把樓層編號及樓層抓出來，再配合前面資料，一筆一筆新增
    subcbupfloor=int(a)
    subcbdownfloor=int(b)
    if subcbupfloor>9:
        subcbupfloor=9
    print("x=",x,"  y=",y,"  z=",z,"  subcbupfloor=",subcbupfloor,"  subcbdownfloor=",subcbdownfloor)
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT subcbflrname,subcbfloorid FROM floor")
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                # print(column)
                if column[0]=='B' and len(column)==2:
                    # print("column=",column)
                    data1.insert(len(data1),column)
                # x+=1
        for row in range(0,len(data1)):
            c=x+y+z+data1[row][1]
            cursor.execute("INSERT INTO locatedinfo (customid, subcid, subcbuildid, subcbfloorid,subcbflrname,locationid) VALUES (?, ?, ?,?,?,?)", (x, y,z,data1[row][1],data1[row],c))
            conn.commit()
            if int(data1[row][1])>= subcbdownfloor:
                break
        # print(data1)
    return 1

# insertproductlocated
def insertproductlocated(x,y):
    # print("x=", x, "y=", y)
    import sqlite3
    conn = sqlite3.connect('tutorial.db')
    cursor = conn.cursor()
    # 插入數據
    str1=f"INSERT INTO productlocated (productid, locationid) VALUES ('{x}', '{y}')"
    cursor.execute(str1)
    # cursor.execute("INSERT INTO productlocated (productid, locationid) VALUES (?, ?)", (x, y))
    # cursor.execute("INSERT INTO users (name, age) VALUES (?, ?)", ('Bob', 25))
    # 提交改變
    conn.commit()
    conn.close()

#insertproductcoordinate
#新增資料到使用者(test101使用)                        
def insertproductcoordinate(x,y,z):
    import sqlite3
    conn = sqlite3.connect('tutorial.db')
    cursor = conn.cursor()
    # 插入數據
    str1=f"INSERT INTO productcoordinate (productid, yrod, xrod) VALUES ('{x}', '{y}', '{z}')"
    cursor.execute(str1)
    # cursor.execute("INSERT INTO productcoordinate (productid, yrod, xrod) VALUES (?, ?, ?)", (x, y,z))
    # cursor.execute("INSERT INTO users (name, age) VALUES (?, ?)", ('Bob', 25))
    # 提交改變
    conn.commit()
    conn.close()

#insertfloor
def insertfloor(x,y):
    import sqlite3
    conn = sqlite3.connect('tutorial.db')
    cursor = conn.cursor()
    # 插入數據
    cursor.execute("INSERT INTO floor (subcbfloorid, subcbflrname) VALUES (?, ?)", (x, y))
    # cursor.execute("INSERT INTO users (name, age) VALUES (?, ?)", ('Bob', 25))
    # 提交改變
    conn.commit()
    conn.close()

#insertproductststus
#新增資料到使用者(test101使用)                        
def insertproductststus(x,y,z):
    import sqlite3
    conn = sqlite3.connect('tutorial.db')
    cursor = conn.cursor()
    # 插入數據
    cursor.execute("INSERT INTO productststus (productid, status, sentdate) VALUES (?, ?, ?)", (x, y,z))
    # cursor.execute("INSERT INTO users (name, age) VALUES (?, ?)", ('Bob', 25))
    # 提交改變
    conn.commit()
    conn.close()

#新增資料到使用者(test101使用)                        
def insertsubcompany(x,y,z):
    import sqlite3
    conn = sqlite3.connect('tutorial.db')
    cursor = conn.cursor()
    # print("customid=",x,"  subcid=",y,"  subcompanyname=",z)
    # 插入數據
    cursor.execute("INSERT INTO subcompany (customid, subcid, subcompanyname) VALUES (?, ?, ?)", (x, y, z))
    # cursor.execute("INSERT INTO users (name, age) VALUES (?, ?)", ('Bob', 25))
    # 提交改變
    conn.commit()
    conn.close()

#新增資料到程式清單
def insertp(x,y,z):
    import sqlite3
    conn = sqlite3.connect('tutorial.db')
    cursor = conn.cursor()
    # 插入數據
    cursor.execute("INSERT INTO program (pid, pname, pconn) VALUES (?, ?, ?)", (x, y,z))
    conn.commit()
    conn.close()

#建立使用者時新增資料到程式清單
def insertprogram(uid1):
    import sqlite3
    data=[]
    if uid1==10000:
        bool1=1
    else:
        bool1=0

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM program")
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data.insert(len(data),column)
                # print(data)
    if len(data)>0:
        conn = sqlite3.connect('tutorial.db')
        cursor = conn.cursor()
        for i in range(0,len(data),3):
            cursor.execute("INSERT INTO powerlist (poweruserid, powerpid, pcheck) VALUES (?, ?, ?)", (uid1, data[i],bool1))

            conn.commit()
        conn.close()    
    else:
        print("none")

#建立程式list時新增資料到使用者(102使用)
def insertuser(proid1):
    import sqlite3
    data=[]
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM userpass")
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data.insert(len(data),column)
                #print(data)
    if len(data)>0:
        conn = sqlite3.connect('tutorial.db')
        cursor = conn.cursor()
        for i in range(0,len(data),3):
            if data[i]==10000:
                bool1=1
            else:
                bool1=0
            cursor.execute("INSERT INTO powerlist (poweruserid, powerpid, pcheck) VALUES (?, ?, ?)", (data[i],proid1,bool1))

            conn.commit()
        conn.close()    
    else:
        print("none")

#新增資料到裝置狀態清單
def insertproductststus1(x,y,z):
    import sqlite3
    conn = sqlite3.connect('tutorial.db')
    cursor = conn.cursor()
    # 插入數據
    cursor.execute("INSERT INTO productststus1 (productid, status, sentdate) VALUES (?, ?, ?)", (x, y, z))
    conn.commit()
    conn.close()

#===抓取資料查詢data=======================================================================================
#subcompanydata

#抓取使用者清單做查詢用
def useriddata(name1,n):
    # name1="admin"
    x=[]
    #print(len(x))
    import sqlite3
    # data=[]
    try:
        with sqlite3.connect('tutorial.db') as conn:
            cursor2 = conn.cursor()
            strx=f"SELECT * FROM userpass where username = '{name1}'"
            cursor2.execute(strx)
            rows1 = cursor2.fetchall()
            for row in rows1:
                for column in row:
                    x.insert(len(x),column)
                #print(x[0])
            #print(len(x))

            if len(x)==0:
                assert False, '資料輸入錯誤'
            return x[n]
        
    except AssertionError as msg:
        str=msg
        print(msg)
    except:
        print("error2")
    #print("")
    # return x[n]

#抓出權限清單內為1的選單，準備展開
def funconn(id):
    # id=10000
    x=[]
    import sqlite3
    data=[]
    data1=[]
    try:
        with sqlite3.connect('tutorial.db') as conn:
            cursor1 = conn.cursor()
            str1=f"SELECT * FROM powerlist where pcheck = 1 and poweruserid ={id}" 
            cursor1.execute(str1)
            rows = cursor1.fetchall()
            for row in rows:
                for column in row:
                    data.insert(len(data),column)
            #print(data)
            for i in range(1,len(data),3):
                x.insert(len(x),data[i])
            #print(x)

            cursor3 = conn.cursor()
            for u in x:        
                str1=f"SELECT * FROM program where pid ={u}"
                cursor3.execute(str1)
                rows2 = cursor3.fetchall()
                for row in rows2:
                    for column in row:
                        data1.insert(len(data1),column)
            
            #print(data1)
            if len(data1)==0:
                data1.insert(len(data1),2000)
                data1.insert(len(data1),"none")
                data1.insert(len(data1),"none")
        return data1
    except:
        print("error3")

#subcompanydata--subcompanydataselect
def subcompanydataselect(a):
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        strx=f"SELECT * FROM subcompany where customid = '{a}'"
        cursor.execute(strx)
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
            # print(data1)
    return data1

#subcompanydata
def subcompanydata():
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM subcompany")
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
            # print(data1)
    return data1

# customerdata
def customerdata():
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM customer")
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
            # print(data1)
    return data1

#buildingdataselect(pid,subcompany)
def buildingdataselect(pid,subcompany):
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT customid,subcid,subcbuildid,subcbname FROM building WHERE customid = ? and subcid = ?" , (pid, subcompany))
        #WHERE customid = ?", (customname, customid)
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
            # print(data1)
    return data1

#buildingdata
def buildingdata():
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT customid,subcid,subcbuildid,subcbname FROM building")
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
            # print(data1)
    return data1

#locatedinfodata
def locatedinfodata():
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT customid,subcid,subcbuildid,subcbfloorid,subcbflrname,locationid FROM locatedinfo")
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
            # print(data1)
    return data1

#floordata
def floordata():
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM floor")
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
            # print(data1)
    return data1

#productlocateddata
#裝置位置資料顯示
def productlocateddata():
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM productlocated")
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
            # print(data1)
    return data1

#productlocateddata
#裝置位置資料顯示加上客戶名稱等內容
def productlocateddatax():
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        # cursor.execute("SELECT * FROM productlocated")
        cursor.execute('''SELECT productlocated.productid, productlocated.locationid, customer.customname, subcompany.subcompanyname, building.subcbname, locatedinfo.subcbflrname 
                          FROM (((productlocated INNER JOIN locatedinfo ON productlocated.locationid = locatedinfo.locationid) 
                                  INNER JOIN customer ON locatedinfo.customid = customer.customid) 
                                  INNER JOIN subcompany ON (locatedinfo.customid = subcompany.customid) AND (locatedinfo.subcid = subcompany.subcid)) 
                                  INNER JOIN building ON (locatedinfo.customid = building.customid) AND (locatedinfo.subcid = building.subcid) AND (locatedinfo.subcbuildid = building.subcbuildid)''')
        
        #SELECT productlocated.productid, productlocated.locationid, customer.customname, subcompany.subcompanyname, building.subcbname, locatedinfo.subcbflrname FROM (((productlocated INNER JOIN locatedinfo ON productlocated.locationid = locatedinfo.locationid) INNER JOIN customer ON locatedinfo.customid = customer.customid) INNER JOIN subcompany ON (locatedinfo.customid = subcompany.customid) AND (locatedinfo.subcid = subcompany.subcid)) INNER JOIN building ON (locatedinfo.customid = building.customid) AND (locatedinfo.subcid = building.subcid) AND (locatedinfo.subcbuildid = building.subcbuildid);
        
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
            # print(data1)
    return data1

#使用者清單顯示
def userlistdata():
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM userpass")
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
            # print(data1)
    return data1

#productststusdata
#裝置狀態清單顯示
def productststusdata():
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM productststus")
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
            # print(data1)
    return data1

#裝置位置清單顯示
def productlocateddata():
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM productlocated")
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
            # print(data1)
    return data1

#裝置虛擬位置清單顯示
def productcoordinatedata():
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM productcoordinate")
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
            # print(data1)
    return data1

#productststusdataquery
#裝置狀態清單顯示
def productststusdataquery():
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        # cursor.execute("SELECT * FROM productststus")
        cursor.execute('''SELECT productlocated.productid, 
                                 productlocated.locationid, 
                                 customer.customname, 
                                 subcompany.subcompanyname, 
                                 building.subcbname, 
                                 locatedinfo.subcbflrname, 
                                 productststus.status, 
                                 productststus.sentdate
                          FROM productststus INNER JOIN ((((productlocated INNER JOIN locatedinfo ON productlocated.locationid = locatedinfo.locationid) 
                                             INNER JOIN customer ON locatedinfo.customid = customer.customid) 
                                             INNER JOIN subcompany ON (locatedinfo.customid = subcompany.customid) AND (locatedinfo.subcid = subcompany.subcid)) 
                                             INNER JOIN building ON (locatedinfo.customid = building.customid) AND (locatedinfo.subcid = building.subcid) AND (locatedinfo.subcbuildid = building.subcbuildid)) ON productststus.productid = productlocated.productid;
                       ''')
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
            # print(data1)
    return data1
#目前沒用到
#idchangename
def idchangename(a,b,c,d):
    data1=[]
    import sqlite3
    # print("a=",a,"  b=",b,"  c=",c,"  d=",d)
    # a="雲林科技大學"
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        # cursor.execute("SELECT * FROM productststus")
        #strx=f"SELECT * FROM userpass where username = '{name1}'"
        strx=f'''SELECT productlocated.productid, 
                                 productlocated.locationid, 
                                 customer.customname, 
                                 subcompany.subcompanyname, 
                                 building.subcbname, 
                                 locatedinfo.subcbflrname, 
                                 productststus.status, 
                                 productststus.sentdate
                          FROM productststus INNER JOIN ((((productlocated INNER JOIN locatedinfo ON productlocated.locationid = locatedinfo.locationid) 
                                             INNER JOIN customer ON locatedinfo.customid = customer.customid) 
                                             INNER JOIN subcompany ON (locatedinfo.customid = subcompany.customid) AND (locatedinfo.subcid = subcompany.subcid)) 
                                             INNER JOIN building ON (locatedinfo.customid = building.customid) AND (locatedinfo.subcid = building.subcid) AND (locatedinfo.subcbuildid = building.subcbuildid)) ON productststus.productid = productlocated.productid                    
                       '''
        strx=strx+f"WHERE productststus.status=0"
        if a!='0':
            a="雲林科技大學"
            strx=strx+f" and customer.customname='{a}'"
        if b=='0':
            pass
        else:
            b="雲林科技大學"
            strx=strx+f" and subcompany.subcompanyname='{b}'"
        if c!="0":
            strx=strx+f" and building.subcbname='{c}'"
        if d!="0":
            strx=strx+f" and locatedinfo.subcbflrname='{d}'"
        cursor.execute(strx)


        '''
        SELECT productlocated.productid, 
               productlocated.locationid, 
               locatedinfo.customid, 
               customer.customname, 
               locatedinfo.subcid, 
               subcompany.subcompanyname, 
               locatedinfo.subcbuildid, 
               building.subcbname, 
               locatedinfo.subcbfloorid, 
               locatedinfo.subcbflrname, 
               productststus.status, 
               productststus.sentdate 
        FROM productststus INNER JOIN ((((productlocated INNER JOIN locatedinfo ON productlocated.locationid = locatedinfo.locationid) 
                           INNER JOIN customer ON locatedinfo.customid = customer.customid) 
                           INNER JOIN subcompany ON (locatedinfo.customid = subcompany.customid) AND (locatedinfo.subcid = subcompany.subcid)) 
                           INNER JOIN building ON (locatedinfo.customid = building.customid) AND (locatedinfo.subcid = building.subcid) AND (locatedinfo.subcbuildid = building.subcbuildid)) ON productststus.productid = productlocated.productid 
        WHERE (((locatedinfo.customid)="x1154245") AND ((locatedinfo.subcid)="a") AND ((locatedinfo.subcbuildid)="a") AND ((locatedinfo.subcbfloorid)="a"));

        '''


        # cursor.execute('''SELECT productlocated.productid, 
        #                          productlocated.locationid, 
        #                          customer.customname, 
        #                          subcompany.subcompanyname, 
        #                          building.subcbname, 
        #                          locatedinfo.subcbflrname, 
        #                          productststus.status, 
        #                          productststus.sentdate
        #                   FROM productststus INNER JOIN ((((productlocated INNER JOIN locatedinfo ON productlocated.locationid = locatedinfo.locationid) 
        #                                      INNER JOIN customer ON locatedinfo.customid = customer.customid) 
        #                                      INNER JOIN subcompany ON (locatedinfo.customid = subcompany.customid) AND (locatedinfo.subcid = subcompany.subcid)) 
        #                                      INNER JOIN building ON (locatedinfo.customid = building.customid) AND (locatedinfo.subcid = building.subcid) AND (locatedinfo.subcbuildid = building.subcbuildid)) ON productststus.productid = productlocated.productid
        #                   WHERE productststus.status=0                    
        #                ''')
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
            # print(data1)
    return data1
#productststusdataquery
#裝置狀態清單顯示
def productststusdataqueryx(a,b,c,d):
    data1=[]
    import sqlite3
    # print("a=",a,"  b=",b,"  c=",c,"  d=",d)
    # a="雲林科技大學"
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        # cursor.execute("SELECT * FROM productststus")
        #strx=f"SELECT * FROM userpass where username = '{name1}'"
        strx=f'''SELECT productlocated.productid, 
                                 productlocated.locationid, 
                                 customer.customname, 
                                 subcompany.subcompanyname, 
                                 building.subcbname, 
                                 locatedinfo.subcbflrname, 
                                 productststus.status, 
                                 productststus.sentdate
                          FROM productststus INNER JOIN ((((productlocated INNER JOIN locatedinfo ON productlocated.locationid = locatedinfo.locationid) 
                                             INNER JOIN customer ON locatedinfo.customid = customer.customid) 
                                             INNER JOIN subcompany ON (locatedinfo.customid = subcompany.customid) AND (locatedinfo.subcid = subcompany.subcid)) 
                                             INNER JOIN building ON (locatedinfo.customid = building.customid) AND (locatedinfo.subcid = building.subcid) AND (locatedinfo.subcbuildid = building.subcbuildid)) ON productststus.productid = productlocated.productid                    
                       '''
        strx=strx+f"WHERE productststus.status=0"
        if a!='0':
            # a="雲林科技大學"
            strx=strx+f" and customer.customname='{a}'"
        if b=='0':
            pass
        else:
            # b="雲林科技大學"
            strx=strx+f" and subcompany.subcompanyname='{b}'"
        if c!="0":
            strx=strx+f" and building.subcbname='{c}'"
        if d!="0":
            strx=strx+f" and locatedinfo.subcbflrname='{d}'"
        cursor.execute(strx)

        # cursor.execute('''SELECT productlocated.productid, 
        #                          productlocated.locationid, 
        #                          customer.customname, 
        #                          subcompany.subcompanyname, 
        #                          building.subcbname, 
        #                          locatedinfo.subcbflrname, 
        #                          productststus.status, 
        #                          productststus.sentdate
        #                   FROM productststus INNER JOIN ((((productlocated INNER JOIN locatedinfo ON productlocated.locationid = locatedinfo.locationid) 
        #                                      INNER JOIN customer ON locatedinfo.customid = customer.customid) 
        #                                      INNER JOIN subcompany ON (locatedinfo.customid = subcompany.customid) AND (locatedinfo.subcid = subcompany.subcid)) 
        #                                      INNER JOIN building ON (locatedinfo.customid = building.customid) AND (locatedinfo.subcid = building.subcid) AND (locatedinfo.subcbuildid = building.subcbuildid)) ON productststus.productid = productlocated.productid
        #                   WHERE productststus.status=0                    
        #                ''')
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
            # print(data1)
    return data1

#裝置狀態清單顯示
def productstatusdata():
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM productststus")
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
            # print(data1)
    return data1

#程式清單顯示
def prgmlistdata():
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM program")
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
            # print(data1)
    return data1

#powerdata權限清單顯示，包括顯示使用者名稱及程式名稱
def powerdata():
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        #cursor.execute("SELECT * FROM powerlist ORDER BY poweruserid ASC")
        cursor.execute("SELECT powerlist.poweruserid, userpass.username, powerlist.powerpid, program.pname, powerlist.pcheck FROM program INNER JOIN (userpass INNER JOIN powerlist ON userpass.userid = powerlist.poweruserid) ON program.pid = powerlist.powerpid ORDER BY powerlist.poweruserid ASC")

        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
            #print(data1)
    return data1

#權限清單顯示
def powerlistdata():
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM powerlist ORDER BY poweruserid ASC")
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
            #print(data1)
    return data1

#依據位置(某一樓層)，抓取裝置資料        
def getdevice(locatedida):
    #img=[350,330,400,300,380,200,100]#y軸位置
    #imgx=[100,200,150,250,300,800,1000]#x軸位置
    #裝置訊號資訊
    #imgdata=[1,0,1,1,0,0,1]
    # print("locatedida=",locatedida)
    import sqlite3
    devicedata=[]
    try:
        with sqlite3.connect('tutorial.db') as conn:
            cursor1 = conn.cursor()
            str1=f"SELECT productid FROM productlocated where locationid ='{locatedida}'"
            cursor1.execute(str1)
            rows = cursor1.fetchall()
            #抓取該位置內的所有裝置
            for row in rows:
                for column in row:
                    devicedata.insert(len(devicedata),column)
            #print(devicedata)
        return devicedata
    except:
        print("error39")

#依據裝置資料，抓取虛擬位置資料-y軸        
def getimgy(devicedata1):
    #img=[350,330,400,300,380,200,100]#y軸位置
    #imgx=[100,200,150,250,300,800,1000]#x軸位置
    #裝置訊號資訊
    #imgdata=[1,0,1,1,0,0,1]
    print("devicedata1=",devicedata1)
    import sqlite3
    locatedvdata=[]
    try:
        with sqlite3.connect('tutorial.db') as conn:
            cursor3 = conn.cursor()
            for u in devicedata1:        
                str1=f"SELECT yrod FROM productcoordinate where productid ='{u}'"
                cursor3.execute(str1)
                rows2 = cursor3.fetchall()
                for row in rows2:
                    for column in row:
                        locatedvdata.insert(len(locatedvdata),column)
            #print(locatedvdata)
        return locatedvdata
    except:
        print("getimgy-error")

#依據裝置資料，抓取虛擬位置資料-x軸        
def getimgx(devicedata1):
    #img=[350,330,400,300,380,200,100]#y軸位置
    #imgx=[100,200,150,250,300,800,1000]#x軸位置
    #裝置訊號資訊
    #imgdata=[1,0,1,1,0,0,1]
    # print("devicedata1=",devicedata1)
    import sqlite3
    locatedvdata=[]
    try:
        with sqlite3.connect('tutorial.db') as conn:
            cursor3 = conn.cursor()
            for u in devicedata1:        
                str1=f"SELECT xrod FROM productcoordinate where productid ='{u}'"
                cursor3.execute(str1)
                rows2 = cursor3.fetchall()
                for row in rows2:
                    for column in row:
                        locatedvdata.insert(len(locatedvdata),column)
            #print(locatedvdata)
        return locatedvdata
    except:
        print("getimgx-error")

def getimgdata(devicedata1):
    #imgx=[100,200,150,250,300,800,1000]#x軸位置
    #裝置訊號資訊
    #imgdata=[1,0,1,1,0,0,1]
    # print("devicedata1=",devicedata1)
    import sqlite3
    imginfo=[]
    try:
        with sqlite3.connect('tutorial.db') as conn:
            cursor3 = conn.cursor()
            for u in devicedata1:        
                str1=f"SELECT status FROM productststus where productid ='{u}'"
                cursor3.execute(str1)
                rows2 = cursor3.fetchall()
                for row in rows2:
                    for column in row:
                        imginfo.insert(len(imginfo),column)
            #print(imginfo)
        return imginfo
    except:
        print("getimgdata-error")

def getcustomtitle():
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT customid,customname FROM customer ORDER BY customid ASC")
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
        #print(data1)
    return data1

#getcompanytitle
def getsubcompanytitle():
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM subcompany ORDER BY customid ASC")
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
        #print(data1)
    return data1

#getbuilding
def getbuilding():
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM building ORDER BY customid ASC")
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
        #print(data1)
    return data1

#locatedinfo
def getlocatedinfo():
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT subcbfloorid,subcbflrname FROM locatedinfo ORDER BY subcbfloorid ASC")
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
        #print(data1)
    return data1

#floor
def getfloor():
    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM floor")
        rows = cursor.fetchall()
        for row in rows:
            for column in row:
                data1.insert(len(data1),column)            
        #print(data1)
    return data1

#===編輯修改資料edit=======================================================================================
#customeredit
def customeredit(x,y):
    # data1=[]
    customid=x
    customname=y
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE customer SET customname = ? WHERE customid = ?", (customname, customid))
        conn.commit()

# subcompanyedit
def subcompanyedit(x,y,z):
    # data1=[]
    customid=x
    subcompanyid=y
    customname=z
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE subcompany SET subcompanyname = ? WHERE customid = ? and subcid = ?", (customname, customid, subcompanyid))
        conn.commit()

#buildingedit
def buildingedit(x,y,z,a):
    # data1=[]
    customid=x
    subcompany=y
    building=z
    buildingname=a
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE building SET subcbname = ? WHERE customid = ? and subcid = ? and subcbuildid = ? ", (buildingname, customid, subcompany, building))
        conn.commit()

#locatedinfoedit
def locatedinfoedit(x,y,z,a,b):
    # data1=[]
    customid=x
    subcompany=y
    building=z
    floor=a
    subcbflrname=b

    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE locatedinfo SET subcbflrname = ? WHERE customid = ? and subcid = ? and subcbuildid = ? and subcbfloorid = ?", (subcbflrname, customid, subcompany, building, floor))
        conn.commit()

#flooredit
def flooredit(x,y):
    # data1=[]
    subcbfloorid=x
    subcbflrname=y
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE floor SET subcbflrname = ? WHERE subcbfloorid = ?", (subcbflrname, subcbfloorid))
        conn.commit()

#productlocatededit
def productststusedit(x,y):
    # data1=[]
    pid=int(x)
    pname=y
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE productlocated SET locationid = ? WHERE productid = ?", (pname, pid))
        conn.commit()

#productststusedit
#維護裝置位置清單
def productststusedit(x,y):
    # data1=[]
    pid=int(x)
    pname=y
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE productststus SET status = ? WHERE productid = ?", (pname, pid))
        conn.commit()

#維護裝置位置清單
def productlocatededit(x,y):
    # data1=[]
    pid=int(x)
    pname=y
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE productlocated SET locationid = ? WHERE productid = ?", (pname, pid))
        conn.commit()


#維護裝置虛擬位置清單y
def productcoordinateedity(x,y):
    # data1=[]
    pid=int(x)
    pname=y
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE productcoordinate SET yrod = ? WHERE productid = ?", (pname, pid))
        conn.commit()

#維護裝置虛擬位置清單y
def productcoordinateeditx(x,y):
    # data1=[]
    pid=int(x)
    pname=y
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE productcoordinate SET xrod = ? WHERE productid = ?", (pname, pid))
        conn.commit()



#維護產品狀態清單
def productstatusedit(x,y):
    # data1=[]
    pid=int(x)
    pname=y
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE productststus SET status = ? WHERE productid = ?", (pname, pid))
        conn.commit()


#維護權限清單
def powerlistedit(x,y,z):
    # data1=[]
    poweruserid=int(x)
    powerpid=int(y)
    pcheck=int(z)
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE powerlist SET pcheck = ? WHERE poweruserid = ? and powerpid = ?", (pcheck, poweruserid, powerpid))
        conn.commit()

#維護程式清單
def programlistedit(x,y):
    # data1=[]
    pid=int(x)
    pname=y
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE program SET pname = ? WHERE pid = ?", (pname, pid))
        conn.commit()

#programlisteditp-修改程式連結
def programlisteditp(x,y):
    # data1=[]
    pid=int(x)
    pname=y
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE program SET pconn = ? WHERE pid = ?", (pname, pid))
        conn.commit()

#維護使用者清單
def userlistedit(x,y):
    userid=int(x)
    username=y
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE userpass SET username = ? WHERE userid = ?", (username, userid))
        conn.commit()

#userlisteditpass
#維護使用者清單
def userlisteditpass(x,y):
    userid=int(x)
    userpass=y
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE userpass SET passw = ? WHERE userid = ?", (userpass, userid))
        conn.commit()

#更新資料到裝置狀態清單
def updtproductststus(x,y,z):
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        str2=f"UPDATE productststus SET status ={y}, sentdate ={z}  WHERE productid ={x}"
        #cursor.execute("UPDATE productststus SET status = ?, sentdate = ? WHERE userid = ?", (y, z, x))
        cursor.execute(str2)
        conn.commit()

#===刪除資料del=======================================================================================
#customerdel
def customerdel(x):
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM customer WHERE customid = ?", (x,))
        conn.commit()

#subcompanydel
def subcompanydel(x,y):
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM subcompany WHERE customid = ? and subcid = ? ", (x,y))
        conn.commit()

#buildingdel
def buildingdel(x,y,z):
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM building WHERE customid = ? and subcid = ? and subcbuildid = ?", (x,y,z))
        conn.commit()

#locatedinfodel
def locatedinfodel(x,y,z,a):
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM locatedinfo WHERE customid = ? and subcid = ? and subcbuildid = ? and subcbfloorid = ?", (x,y,z,a))
        conn.commit()

# buildingaddfloordel(pid,subcompany,building)
def buildingaddfloordel(pid,subcompany,building):
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM locatedinfo WHERE customid = ? and subcid = ? and subcbuildid = ?", (pid,subcompany,building))
        conn.commit()

#floordel
def floordel(x):
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM floor WHERE subcbfloorid = ?", (x,))
        conn.commit()

#productlocateddel
def productlocateddel(x):
    pid1=int(x)

    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM productlocated WHERE productid = ?", (pid1,))
        conn.commit()

#productststusdel
#刪除使用者
def productststusdel(x):
    pid1=int(x)

    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM productststus WHERE productid = ?", (pid1,))
        conn.commit()

#刪除使用者
def userdel(x):
    userid1=x

    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM userpass WHERE userid = ?", (userid1,))
        conn.commit()

#productcoordinatedel
def productcoordinatedel(x):
    productid1=int(x)

    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM productcoordinate WHERE productid = ?", (productid1,))
        conn.commit()

#刪除程式項目
def prgmlistdel(x):
    poweruserid=x
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM powerlist WHERE poweruserid = ?", (poweruserid,))
        conn.commit()

#刪除程式項目
def programdel(x):
    pid=int(x)
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM program WHERE pid = ?", (pid,))
        conn.commit()

def prgmlistdeldepp(x):
    pid=int(x)
    import sqlite3
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM powerlist WHERE powerpid = ?", (pid,))
        conn.commit()

#===process======================================================================================
def productexistcheck(productid):
    # print("select")
    data1=[]
    import sqlite3
    # print("productid=",productid)
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        # cursor.execute("SELECT COUNT(productid) FROM productlocated WHERE productid=?",(productid,))
        str1=f"SELECT count(productid) FROM productlocated where productid ='{productid}'"
        # str1=f"SELECT * FROM productlocated where productid ='{productid}'"
        cursor.execute(str1)
        # rows = cursor.fetchall()
        # result = cursor.fetchall()
        result = cursor.fetchone()
        # print("list(cursor)=",list(cursor))
        # print("result=",result[0])
        # for row in rows:
        #     for column in row:
        #         data1.insert(len(data1),column)            
        #     print(data1)
    return result[0]

def productcoordinateexistcheck(productid):
    import sqlite3
    print("productid=",productid)
    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        # cursor.execute("SELECT COUNT(productid) FROM productlocated WHERE productid=?",(productid,))
        str1=f"SELECT count(productid) FROM productcoordinate where productid ='{productid}'"
        # str1=f"SELECT * FROM productlocated where productid ='{productid}'"
        cursor.execute(str1)
        # rows = cursor.fetchall()
        # result = cursor.fetchall()
        result = cursor.fetchone()
        # print("list(cursor)=",list(cursor))
        # print("result=",result[0])
        # for row in rows:
        #     for column in row:
        #         data1.insert(len(data1),column)            
        #     print(data1)
    return result[0]

#linebotpush(data1[0])
def linebotpush(x):
    import requests, json
    str_CHANNEL_ACCESS_TOKEN ="WGAFbr2xJwHUnCbDgGnqSgVxRUpNjGqY3lTFzflkwfjslFyTkQZp9SyLI49gs2z8HSKViomMzJdI0EldjTJmPLkWLR4QbYvCHGrKIlZjBbhty7QnkG5VGtfoF3Dod+gg8GKtx80Ccr4+hXAPJbJCpwdB04t89/1O/w1cDnyilFU="
    #機器人測試用-muchung咖啡館
    # str_CHANNEL_ACCESS_TOKEN ="WGAFbr2xJwHUnCbDgGnqSgVxRUpNjGqY3lTFzflkwfjslFyTkQZp9SyLI49gs2z8HSKViomMzJdI0EldjTJmPLkWLR4QbYvCHGrKIlZjBbhty7QnkG5VGtfoF3Dod+gg8GKtx80Ccr4+hXAPJbJCpwdB04t89/1O/w1cDnyilFU="
    
    #機器人測試用
    str_CHANNEL_ACCESS_TOKEN ="XEql+gBO3JK9XUp3Dqc5nWx+EXmGHeekNn2FsEiIoSQMsjyfddmZr7pk+lg93+Da9HkNEAMLLjefzlAqma6PqURHmzONTYYkHDb2lPI7tPuxJl9rHqguhJ1ke+R64te7TV4ezEVm5jrD1/qRml0Y4AdB04t89/1O/w1cDnyilFU="
    str_user_id1 ="U53852f46143869012a3d0def4a79a583"#陳木中---機器人測試用
    # str_user_id1 ="U25175ce8f6cbeccc4398ac5d68d668d5"#陳木中---muchung咖啡館
    # str_user_id ="U25175ce8f6cbeccc4398ac5d68d668d5"#陳木中-----muchung咖啡館
    # secret = '9cf0a422fd06eb53aabcf2b7e8b6cbfe'
    message="危險，有緊急狀況!!!"
    deviceid=x

    data1=[]
    import sqlite3

    with sqlite3.connect('tutorial.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT locationid FROM productlocated where productid=?",(deviceid,))
        rows = cursor.fetchone()
        locationid=rows[0]
        # print("locationid=",rows[0])
        customerid=locationid[0:8]
        cursor.execute("SELECT cmanline_id FROM customer where customid=?",(customerid,))
        rows = cursor.fetchone()
        cmanline_id=rows[0]
        # print("cmanline_id=",cmanline_id)
        str_user_id = cmanline_id

    # 注意前方要有 Bearer
    # str_CHANNEL_ACCESS_TOKEN='Bearer '+ str_CHANNEL_ACCESS_TOKEN
    headers = {'Authorization':'Bearer '+ str_CHANNEL_ACCESS_TOKEN,'Content-Type':'application/json'}

    body = {
        'to':str_user_id,
        'messages':[{
                'type': 'text',
                'text': message
            }]
        }
    # 向指定網址發送 request
    req = requests.request('POST', 'https://api.line.me/v2/bot/message/push',headers=headers,data=json.dumps(body).encode('utf-8'))
    # 印出得到的結果
    print(req.text)

    # driver = webdriver.Chrome()
    # driver.get("/pro203")
    # driver.refresh()

#linebotpush(data1[0])
def linebotpushx(str_user_id):
    import requests, json
    #機器人測試用-muchung咖啡館
    # str_CHANNEL_ACCESS_TOKEN ="WGAFbr2xJwHUnCbDgGnqSgVxRUpNjGqY3lTFzflkwfjslFyTkQZp9SyLI49gs2z8HSKViomMzJdI0EldjTJmPLkWLR4QbYvCHGrKIlZjBbhty7QnkG5VGtfoF3Dod+gg8GKtx80Ccr4+hXAPJbJCpwdB04t89/1O/w1cDnyilFU="
    #機器人測試用
    str_CHANNEL_ACCESS_TOKEN ="XEql+gBO3JK9XUp3Dqc5nWx+EXmGHeekNn2FsEiIoSQMsjyfddmZr7pk+lg93+Da9HkNEAMLLjefzlAqma6PqURHmzONTYYkHDb2lPI7tPuxJl9rHqguhJ1ke+R64te7TV4ezEVm5jrD1/qRml0Y4AdB04t89/1O/w1cDnyilFU="

    # str_user_id ="U53852f46143869012a3d0def4a79a583"

    # secret = '9cf0a422fd06eb53aabcf2b7e8b6cbfe'
    message="危險，有緊急狀況!!!"
    # str_user_id=x

    # 注意前方要有 Bearer
    # str_CHANNEL_ACCESS_TOKEN='Bearer '+ str_CHANNEL_ACCESS_TOKEN
    headers = {'Authorization':'Bearer '+ str_CHANNEL_ACCESS_TOKEN,'Content-Type':'application/json'}

    body = {
        'to':str_user_id,
        'messages':[{
                'type': 'text',
                'text': message
            }]
        }
    # 向指定網址發送 request
    req = requests.request('POST', 'https://api.line.me/v2/bot/message/push',headers=headers,data=json.dumps(body).encode('utf-8'))
    # 印出得到的結果
    print(req.text)

#===mqtt=======================================================================================
@app.route('/api/v1.0/mqtt/pub/<want_to_pub>', methods=['GET'])
def pub_my_msg(want_to_pub):
    if len(want_to_pub) == 0:
        abort(404)
    mqtt.publish(topicx,want_to_pub )
    '''
    使用說明：
    接著localhost:5000/api/v1.0/mqtt/pub/後面加上任何想發送的訊息
    例如我想傳送mymsg：127.0.0.1:5000/api/v1.0/mqtt/pub/mymsg
    可以看到網頁端的內容
    以及在終端機會收到mymsg的內容
    127.0.0.1:5000/api/v1.0/mqtt/pub/20002,1,2025/9/30  20:03:33
    http://127.0.0.1:5000/api/v1.0/mqtt/pub/20002,9,'2025-11-26%2010:30:30'
    http://127.0.0.1:5000/api/v1.0/mqtt/pub/20002,8,'2025-12-26 2010:31:31'    
    '''
    return want_to_pub

@mqtt.on_connect()
def handle_connect(client, userdata, flags, rc):
    mqtt.subscribe(topicx)

@mqtt.on_message()
def handle_mqtt_message(client, userdata, message):
    topic=message.topic
    payload1=message.payload.decode('utf-8')
    # str=message.payload.decode('utf-8')
    # print(msg.topic+" "+ msg.payload.decode('utf-8'))
    print(topic + " " + payload1)
    data1=[]
    data=payload1.split(',')
    for i in data:
        # print(i)
        data1.insert(len(data1),i)
    # insertproductststus1(data1[0],data1[1],data1[2])
    updtproductststus(data1[0],data1[1],data1[2])
    print("data1[x]=",data1[1])
    
    str_user_id =["U53852f46143869012a3d0def4a79a583",
                    "U57156b9b68286ffe23f1b1920ad781a9",
                    "Uf66af6853759474b280a602f7c421a48",
                    "U56d998440976bc6c9a37b2235a8cabd3",                                
                    "U4defa22ebfc4189c01951c95855eeb01",
                    "U79b2c880b6b6076b6fc34c802cad0a6c",
                    "U0225e74575caf21ffc9792925fc5b1b1",
                    "U7d56f92a39d242477e4171572ef8b61a",
                    "Ud27b392a733db09f80cdacece4a42d08"]
    str_user_id1 ="U53852f46143869012a3d0def4a79a583"#陳木中---機器人測試用
    # str_user_id1 ="U25175ce8f6cbeccc4398ac5d68d668d5"#陳木中---muchung咖啡館
    str_user_id2 ="U57156b9b68286ffe23f1b1920ad781a9"#羅渝婷---機器人測試用
    str_user_id3 ="Uf66af6853759474b280a602f7c421a48"#包桓瑋---機器人測試用
    str_user_id4 ="U56d998440976bc6c9a37b2235a8cabd3"#曾昱彰---機器人測試用
    str_user_id5 ="U4defa22ebfc4189c01951c95855eeb01"#羅思韻---機器人測試用
    str_user_id6 ="U79b2c880b6b6076b6fc34c802cad0a6c"#昱彰---機器人測試用
    str_user_id7 ="U0225e74575caf21ffc9792925fc5b1b1"#瓔---機器人測試用
    str_user_id8 ="U7d56f92a39d242477e4171572ef8b61a"#黃敏雄---機器人測試用
    str_user_id9 ="Ud27b392a733db09f80cdacece4a42d08"#廖華山---機器人測試用
    if data1[1]=='0':
        # print("data1[1]=",data1[1])
        # linebotpush(data1[0])
        # linebotpushx('Uf66af6853759474b280a602f7c421a48')
        # print(str_user_id3)
        for x in str_user_id:
            linebotpushx(x)
            time.sleep(5)
            print(x)


if __name__=='__main__':
    # run_with_ngrok(app)
    # app.jinja_env.auto_reload=True
    # app.config['TEMPLATES_AUTO_RELOAD']=True
    #0.0.0.0表示可以用遠端聯網
    #debug=True表示程式碼更新後，程式會自動更新
    # app.run('0.0.0.0', debug=True)
    app.run(debug= True,host='0.0.0.0')




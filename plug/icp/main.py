import base64
import json
import requests
import hashlib
from urllib import parse
from plug.icp.crack import Crack
import uuid
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from time import sleep, time
from ast import literal_eval
from search.fofa.fofa import Api as FofaApi
from modules.logger import logger

class Api:
    def __init__(self):
        self.token = None
        self.crack = Crack()

    def auth(self):
        t = str(round(time()))
        data = {
            "authKey": hashlib.md5(("testtest" + t).encode()).hexdigest(),
            "timeStamp": t
        }
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Referer": "https://beian.miit.gov.cn/",
            "Content-Type": "application/x-www-form-urlencoded",
            "Connection": "keep-alive",
            "Accept": "application/json, text/plain, */*",
            "Accept-Encoding": "gzip, deflate, br",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Origin": "https://beian.miit.gov.cn"
        }
        try:
            resp = requests.post("https://hlwicpfwc.miit.gov.cn/icpproject_query/api/auth", headers=headers,
                                 data=parse.urlencode(data)).text
            return json.loads(resp)["params"]["bussiness"]
        except Exception:
            sleep(5)
            resp = requests.post("https://hlwicpfwc.miit.gov.cn/icpproject_query/api/auth", headers=headers,
                                 data=parse.urlencode(data)).text
            return json.loads(resp)["params"]["bussiness"]

    def getImage(self):
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Referer": "https://beian.miit.gov.cn/",
            "Token": self.token,
            "Connection": "keep-alive",
            "Accept": "application/json, text/plain, */*",
            "Accept-Encoding": "gzip, deflate, br",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Origin": "https://beian.miit.gov.cn"
        }
        payload = {
            "clientUid": "point-" + str(uuid.uuid4())
        }
        try:
            resp = requests.post("https://hlwicpfwc.miit.gov.cn/icpproject_query/api/image/getCheckImagePoint",
                                 headers=headers, json=payload).json()
            return resp["params"], payload["clientUid"]
        except Exception:
            sleep(5)
            resp = requests.post("https://hlwicpfwc.miit.gov.cn/icpproject_query/api/image/getCheckImagePoint",
                                 headers=headers, json=payload).json()
            return resp["params"], payload["clientUid"]

    def aes_ecb_encrypt(self, plaintext: bytes, key: bytes, block_size=16):
        backend = default_backend()
        cipher = Cipher(algorithms.AES(key), modes.ECB(), backend=backend)

        padding_length = block_size - (len(plaintext) % block_size)
        plaintext_padded = plaintext + bytes([padding_length]) * padding_length

        encryptor = cipher.encryptor()
        ciphertext = encryptor.update(plaintext_padded) + encryptor.finalize()

        return base64.b64encode(ciphertext).decode('utf-8')

    def generate_pointjson(self, big_img, small_img, secretKey):
        logger.log('INFOR', "<icp> 正在尝试绕过人机验证")
        boxes = self.crack.detect(big_img)
        if boxes:
            logger.log('INFOR', "<icp> 文字检测成功")
            points = self.crack.siamese(small_img, boxes)
            logger.log('INFOR', "<icp> 文字匹配成功")
            new_points = [[p[0] + 20, p[1] + 20] for p in points]
            pointJson = [{"x": p[0], "y": p[1]} for p in new_points]
            enc_pointJson = self.aes_ecb_encrypt(json.dumps(pointJson).replace(" ", "").encode(), secretKey.encode())
            return enc_pointJson
        else:
            logger.log('ERROR', "<icp> 文字检测失败, 请过几分钟后重试")
            sleep(1)
            return False
            # raise Exception("文字检测失败,请重试")

    def checkImage(self, uuid_token, secretKey, clientUid, pointJson):
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Referer": "https://beian.miit.gov.cn/",
            "Token": self.token,
            "Connection": "keep-alive",
            "Accept": "application/json, text/plain, */*",
            "Accept-Encoding": "gzip, deflate, br",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Origin": "https://beian.miit.gov.cn"
        }
        data = {
            "token": uuid_token,
            "secretKey": secretKey,
            "clientUid": clientUid,
            "pointJson": pointJson
        }
        resp = requests.post("https://hlwicpfwc.miit.gov.cn/icpproject_query/api/image/checkImage", headers=headers,
                             json=data).json()
        if resp["code"] == 200:
            try:
                _sign = resp["params"]["sign"]
                return _sign
            except Exception as e:
                logger.log('DEBUG', "<icp> " + str(e))
                return False
        return False

    def query(self, sign, uuid_token, domain, page=1, pageSize=100, serviceType=1):
        """
        :param sign:
        :param uuid_token:
        :param domain:
        :param page:
        :param pageSize:
        :param serviceType: 1 -> 搜索备案域名; 7 -> 搜索备案小程序
        :return:
        """
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Referer": "https://beian.miit.gov.cn/",
            "Token": self.token,
            "Sign": sign,
            "Uuid": uuid_token,
            "Connection": "keep-alive",
            "Accept": "application/json, text/plain, */*",
            "Accept-Encoding": "gzip, deflate, br",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Origin": "https://beian.miit.gov.cn",
            "Content-Type": "application/json",
            "Cookie": "__jsluid_s="+str(uuid.uuid4().hex[:32])
        }
        data = {"pageNum": str(page), "pageSize": str(pageSize), "unitName": domain, "serviceType": serviceType}
        resp = requests.post("https://hlwicpfwc.miit.gov.cn/icpproject_query/api/icpAbbreviateInfo/queryByCondition",
                             headers=headers, data=json.dumps(data).replace(" ","")).text
        sleep(2)
        return json.loads(json.dumps(literal_eval(FofaApi.jsonReplace(resp))))

    def search(self, name: str, page=1, pageSize=100, serviceType=1) -> json:
        self.token = self.auth()
        sleep(0.1)
        params, clientUid = self.getImage()
        pointJson = self.generate_pointjson(params["bigImage"], params["smallImage"], params["secretKey"])
        if pointJson:
            sleep(0.5)
            _sign = self.checkImage(params["uuid"], params["secretKey"], clientUid, pointJson)
            sleep(0.5)
            if _sign:
                return self.query(_sign, params["uuid"], name, page, pageSize, serviceType)
            else:
                return False
        else:
            return False

    # FIXME: 可以成功请求并获取页面, 但是还没有爬取页面中小程序名字
    def searchApplet(self, name: str, page=1, pageSize=100, serviceType=7) -> json:
        self.search(name, page, pageSize, serviceType)

if __name__ == '__main__':
    api = Api()
    from modules.table import Table
    table = Table()
    tempData = []
    table.setHead(["domain", "unitName", "natureName", "mainLicence"])
    res = api.search("北京百度网讯科技有限公司", pageSize=1000)
    print(res)
    if res:
        for value in res["params"]["list"]:
            tempData.append(value["domain"])
            tempData.append(value["unitName"])
            tempData.append(value["natureName"])
            tempData.append(value["mainLicence"])
            table.setColumns(tempData)
            tempData = []
            table.addRow()
        print(table.table)
from plug.icp.main import Api
from modules.logger import logger

class ICP:
    def __init__(self):
        self.icp = Api()
        self.domainList = []

    def searchDomainByCompanyName(self, companyName: str, page=1, pageSize=1000) -> bool:
        try:
            logger.log('INFOR', f"<icp> 正在搜索<< {companyName} >>相关资产")
            res = self.icp.search(companyName, page, pageSize)
            if res:
                logger.log('INFOR', "<icp> 正在整理搜索到的域名")
                for value in res["params"]["list"]:
                    self.domainList.append(value["domain"])
                logger.log('DEBUG', "<icp> 资产整理完毕, 如有需要请调用[domainList]查看资产结果")
                return True
            else:
                logger.log('ERROR', f"<icp> 搜索失败<< {companyName} >>")
                return False
        except Exception as e:
            logger.log('ERROR', "可能没搜索到资产, 具体报错:" + e)
            return False
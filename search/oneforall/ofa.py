from plug.OneForAll.oneforall import OneForAll
from modules.logger import logger

def oneforall(domain: str) -> list:
    logger.log('INFOR', f"<oneforall> {domain} -- 正在使用oneforall进行搜索")
    ofa = OneForAll(target=domain)
    ofa.dns = True
    ofa.brute = True
    ofa.req = True
    ofa.takeover = True
    ofa.run()
    return ofa.datas

if __name__ == '__main__':
    print(oneforall("freebuf.com"))
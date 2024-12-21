class GEN:
    def __init__(self):
        self.ipSyntax = 'ip="{{syntax}}"'
        self.domainSyntax = 'domain="{{syntax}}"'

    def genSearchIpSyntax(self, syntax: str) -> str:
        return self.ipSyntax.replace("{{syntax}}", syntax)

    def genSearchDomainSyntax(self, syntax: str) -> str:
        return self.domainSyntax.replace("{{syntax}}", syntax)

    def genFofaSearchIpSyntax(self, syntax: str) -> str:
        return self.genSearchIpSyntax(syntax)

    def genFofaSearchDomainSyntax(self, syntax: str) -> str:
        return self.genSearchDomainSyntax(syntax)

    def genHunterSearchIpSyntax(self, syntax: str) -> str:
        return self.genSearchIpSyntax(syntax)

    def genHunterSearchDomainSyntax(self, syntax: str) -> str:
        return self.genSearchDomainSyntax(syntax)

if __name__ == '__main__':
    gen = GEN()
    print(gen.genFofaSearchIpSyntax("127.0.0.1/24"))
    print(gen.genFofaSearchDomainSyntax("baidu.com"))
    print(gen.genHunterSearchIpSyntax("127.0.0.1/24"))
    print(gen.genHunterSearchDomainSyntax("baidu.com"))
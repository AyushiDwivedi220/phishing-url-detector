# feature.py  (REPLACE entire file with this)
import re
import ipaddress
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from datetime import datetime
import socket

class FeatureExtraction:
    def __init__(self, url):
        self.url = url if url else ""
        self.domain = ""
        self.response = None
        self.soup = None
        
        # Normalize URL: add scheme if missing
        if self.url and not self.url.startswith(("http://","https://")):
            self.url = "http://" + self.url

        # URL parsing
        try:
            self.parsed = urlparse(self.url)
            self.domain = self.parsed.netloc.lower()
        except:
            self.parsed = None
        
        # Get HTML (safe timeout)
        try:
            self.response = requests.get(self.url, timeout=5, headers={"User-Agent":"Mozilla/5.0"})
            self.soup = BeautifulSoup(self.response.text, "html.parser")
        except:
            self.response = None
            self.soup = BeautifulSoup("", "html.parser")

        self.features = [
            self.UsingIP(),
            self.longURL(),
            self.shortURL(),
            self.hasAtSymbol(),
            self.redirecting(),
            self.prefixSuffix(),
            self.subDomains(),
            self.hasHTTPS(),
            self.domainLengthSafe(),
            self.hasFavicon(),

            self.nonStdPort(),
            self.httpsInDomain(),
            self.requestURL(),
            self.anchorURL(),
            self.linksInScriptTags(),
            self.serverFormHandler(),
            self.infoEmail(),
            self.abnormalURL(),
            self.websiteForwarding(),
            self.statusBarCustom(),

            self.disableRightClick(),
            self.popupWindow(),
            self.iframeRedirection(),
            self.ageOfDomain(),
            self.dnsRecord(),
            self.websiteTrafficDummy(),
            self.pageRankDummy(),
            self.googleIndexDummy(),
            self.linksPointingToPage(),
            self.statsReportDummy()
        ]

    # 1 Using IP
    def UsingIP(self):
        try:
            ipaddress.ip_address(self.domain)
            return -1
        except:
            return 1

    # 2 URL Length
    def longURL(self):
        length = len(self.url)
        if length < 54: return 1
        if 54 <= length <= 75: return 0
        return -1

    # 3 Short URL
    def shortURL(self):
        shorteners = r"(bit\.ly|tinyurl\.com|goo\.gl|t\.co|ow\.ly|short\.to|bit\.do)"
        return -1 if re.search(shorteners, self.url) else 1

    # 4 @ symbol
    def hasAtSymbol(self):
        return -1 if "@" in self.url else 1

    # 5 Redirecting //
    def redirecting(self):
        return -1 if self.url.count("//") > 1 else 1

    # 6 prefix-suffix
    def prefixSuffix(self):
        return -1 if "-" in self.domain else 1

    # 7 Subdomains
    def subDomains(self):
        count = self.domain.count(".")
        if count == 1: return 1
        if count == 2: return 0
        return -1

    # 8 HTTPS
    def hasHTTPS(self):
        return 1 if self.url.startswith("https") else -1

    # 9 DomainRegLen (dummy safe)
    def domainLengthSafe(self):
        return 1

    # 10 Favicon
    def hasFavicon(self):
        try:
            for link in self.soup.find_all("link", href=True):
                rel = link.get("rel") or []
                if any("icon" in r.lower() for r in rel):
                    return 1
                if "favicon" in link.get("href","").lower():
                    return 1
        except:
            pass
        return 0

    # 11 Non standard port
    def nonStdPort(self):
        return -1 if ":" in self.domain and not self.domain.count(":") == 1 and self.domain.split(":")[-1].isdigit() else 1

    # 12 https in domain
    def httpsInDomain(self):
        return -1 if "https" in self.domain else 1

    # 13 RequestURL (neutral)
    def requestURL(self):
        return 0

    # 14 AnchorURL
    def anchorURL(self):
        try:
            i, unsafe = 0, 0
            for a in self.soup.find_all('a', href=True):
                href = a['href'].lower()
                if "#" in href or "javascript" in href or "mailto" in href:
                    unsafe += 1
                elif not (self.domain and (self.domain in href or href.startswith(self.url))):
                    unsafe += 1
                i += 1
            if i == 0: return 0
            perc = unsafe / float(i) * 100
            if perc < 31.0: return 1
            if perc < 67.0: return 0
            return -1
        except:
            return 0

    # 15 LinksInScriptTags
    def linksInScriptTags(self):
        try:
            i, success = 0, 0
            for tag in self.soup.find_all(['script','link'], src=True):
                src = tag.get('src') or tag.get('href') or ""
                if self.domain and (self.domain in src or self.url in src):
                    success += 1
                i += 1
            if i == 0: return 0
            perc = success / float(i) * 100
            if perc < 17.0: return 1
            if perc < 81.0: return 0
            return -1
        except:
            return 0

    # 16 ServerFormHandler
    def serverFormHandler(self):
        try:
            forms = self.soup.find_all('form', action=True)
            if len(forms) == 0:
                return 1
            for form in forms:
                action = form.get('action','')
                if action in ["", "about:blank"]: return -1
                if self.domain and not (self.domain in action or action.startswith(self.url)):
                    return 0
            return 1
        except:
            return -1

    # 17 InfoEmail
    def infoEmail(self):
        try:
            return -1 if "mailto:" in (self.response.text if self.response else "") else 1
        except:
            return -1

    # 18 AbnormalURL
    def abnormalURL(self):
        return 1

    # 19 WebsiteForwarding
    def websiteForwarding(self):
        try:
            if self.response and len(self.response.history) > 2: return -1
            if self.response and len(self.response.history) > 0: return 0
            return 1
        except:
            return -1

    # 20 StatusBarCust
    def statusBarCustom(self):
        try:
            return -1 if "onmouseover" in (self.response.text if self.response else "") else 1
        except:
            return -1

    # 21 DisableRightClick
    def disableRightClick(self):
        try:
            return -1 if "event.button" in (self.response.text if self.response else "") else 1
        except:
            return -1

    # 22 PopupWindow
    def popupWindow(self):
        try:
            return -1 if "alert(" in (self.response.text if self.response else "") else 1
        except:
            return -1

    # 23 IframeRedirection
    def iframeRedirection(self):
        try:
            return -1 if self.soup.find('iframe') else 1
        except:
            return -1

    # 24 AgeOfDomain (dummy)
    def ageOfDomain(self):
        return 1

    # 25 DNSRecording (dummy)
    def dnsRecord(self):
        return 1

    # 26 WebsiteTraffic (dummy)
    def websiteTrafficDummy(self):
        return 0

    # 27 PageRank (dummy)
    def pageRankDummy(self):
        return 0

    # 28 GoogleIndex (dummy)
    def googleIndexDummy(self):
        return 1

    # 29 LinksPointingToPage
    def linksPointingToPage(self):
        try:
            text = self.response.text if self.response else ""
            count = text.lower().count("<a href=")
            if count == 0: return 1
            if count <= 2: return 0
            return -1
        except:
            return 0

    # 30 StatsReport (dummy)
    def statsReportDummy(self):
        return 1

    def getFeaturesList(self):
        return self.features

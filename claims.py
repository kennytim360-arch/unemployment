import requests, re, datetime as dt

def fetch_claims():
    """Returns (consensus, actual, revision=0) from free page"""
    url = "https://tradingeconomics.com/united-states/jobless-claims"
    hdr = {"User-Agent": "Mozilla/5.0"}
    resp = requests.get(url, headers=hdr, timeout=10)
    resp.raise_for_status()
    # regex grabs first "Consensus XXX" and "Actual XXX" blocks
    c = re.search(r'Consensus.*?(\d+)', resp.text)
    a = re.search(r'Actual.*?(\d+)', resp.text)
    if not (c and a):
        raise RuntimeError("Regex fail – page format changed")
    return int(c.group(1)), int(a.group(1)), 0

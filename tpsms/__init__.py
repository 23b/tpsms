# Remove proxy env vars if present
import os
import urllib3

for var in ["http_proxy", "https_proxy", "ftp_proxy", "all_proxy",
            "HTTP_PROXY", "HTTPS_PROXY", "FTP_PROXY", "ALL_PROXY"]:
    os.environ.pop(var, None)

# TP-Link local router UIs commonly use self-signed certificates.
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

from .tpsms import TPLinkSMSClient
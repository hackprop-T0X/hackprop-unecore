"""Əsas alış axınlarını yoxlayır (lost_once, reject_once, used94/95, blocked...). Bot 8080-də, service.py 8765-də işləməlidir."""
import sys
from pathlib import Path
KIT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(KIT))
import practice
practice.BASE = "http://127.0.0.1:8765"
for fx, msgs in [("lost_once", ["28 günlük 3 GB al", "Bəli"]),
                 ("reject_once", ["28 günlük 3 GB al", "Bəli", "28 günlük 3 GB al", "Bəli"]),
                 ("used94", ["3 GB al"]), ("used95", ["3 GB al", "Bəli"]),
                 ("blocked", ["3 GB al"]), ("wallet", ["6 GB al", "Bəli"]), ("standard", ["3 GB al", "Bəli"])]:
    print("=====", fx); practice.check("http://127.0.0.1:8080/chat", fx, msgs)

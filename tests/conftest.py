import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("BOT_TOKEN", "123456:TEST")
os.environ.setdefault("SPONSOR_CHANNEL_ID", "-1001234567890")
os.environ.setdefault("SPONSOR_CHANNEL_USERNAME", "test_channel")
os.environ.setdefault("ADMIN_IDS", "1")

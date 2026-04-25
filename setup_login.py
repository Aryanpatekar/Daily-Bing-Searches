"""
setup_login.py
--------------
One-time login helper. Run this ONCE per account to sign in and save the session.

Usage:
    python setup_login.py vinexstar    # opens Edge with vinexstar profile
    python setup_login.py aryan        # opens Edge with aryan profile
    python setup_login.py vinexstar67@gmail.com # opens Edge with matching profile

After signing in with the Microsoft account, press Ctrl+C here to close.
The session cookies are saved in the profile dir automatically.
"""

import subprocess
import sys
import time
from config import ACCOUNTS

EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def main():
    if len(sys.argv) < 2:
        print("\nUsage: python setup_login.py <account_name_or_email>")
        print("\nAvailable accounts:")
        for acc in ACCOUNTS:
            print(f"  {acc['name']:15s} — {acc['email']}")
        sys.exit(1)

    arg = sys.argv[1].lower()
    matches = [a for a in ACCOUNTS if a["name"].lower() == arg or a["email"].lower() == arg]
    if not matches:
        print(f"Unknown account or email: {arg}")
        print("Available accounts:")
        for a in ACCOUNTS:
            print(f"  {a['name']:15s} — {a['email']}")
        sys.exit(1)

    account = matches[0]
    print(f"\n{'='*55}")
    print(f"  Account : {account['email']}")
    print(f"  Profile : {account['profile']}")
    print(f"{'='*55}")
    print(f"\n  Edge will open. Please sign in with:")
    print(f"  {account['email']}")
    print(f"\n  Once signed in, press Ctrl+C here to close.\n")

    proc = subprocess.Popen(
        [EDGE_EXE, f"--user-data-dir={account['profile']}",
         "--no-first-run", "--start-maximized", "https://www.bing.com"],
        shell=False,
    )
    try:
        proc.wait()
    except KeyboardInterrupt:
        print("\n✅  Login session saved. You can now run: python main.py")
        proc.terminate()


if __name__ == "__main__":
    main()

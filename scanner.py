import subprocess
import platform
import winreg
import os

def check_firewall():
    result = subprocess.run(
        ["netsh", "advfirewall", "show", "allprofiles"],
        capture_output=True, text=True
    )
    is_on = "State ON" in result.stdout
    return {
        "name": "Windows Firewall",
        "status": "ok" if is_on else "warning",
        "detail": "Firewall is enabled." if is_on else "Firewall is OFF on one or more profiles."
    }

def check_windows_update():
    try:
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
            r"SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update")
        val, _ = winreg.QueryValueEx(key, "AUOptions")
        is_auto = val == 4
        return {
            "name": "Automatic Updates",
            "status": "ok" if is_auto else "warning",
            "detail": "Auto-updates enabled." if is_auto else "Automatic updates are not fully enabled."
        }
    except Exception:
        return {"name": "Automatic Updates", "status": "unknown", "detail": "Could not read update settings."}

def check_guest_account():
    result = subprocess.run(
        ["net", "user", "guest"],
        capture_output=True, text=True
    )
    is_active = "Account active               Yes" in result.stdout
    return {
        "name": "Guest Account",
        "status": "warning" if is_active else "ok",
        "detail": "Guest account is ENABLED (security risk)." if is_active else "Guest account is disabled."
    }

def check_open_ports():
    result = subprocess.run(
        ["netstat", "-an"],
        capture_output=True, text=True
    )
    risky_ports = ["23", "21", "3389"]
    found = [p for p in risky_ports if f":{p} " in result.stdout]
    return {
        "name": "Risky Open Ports",
        "status": "warning" if found else "ok",
        "detail": f"Risky ports open: {', '.join(found)}" if found else "No commonly risky ports detected."
    }

def check_antivirus():
    result = subprocess.run(
        ["powershell", "-Command",
         "Get-MpComputerStatus | Select-Object -ExpandProperty AntivirusEnabled"],
        capture_output=True, text=True
    )
    is_on = "True" in result.stdout
    return {
        "name": "Antivirus (Windows Defender)",
        "status": "ok" if is_on else "warning",
        "detail": "Windows Defender is active." if is_on else "Antivirus appears to be OFF."
    }

def check_password_policy():
    result = subprocess.run(["net", "accounts"], capture_output=True, text=True)
    lines = result.stdout
    no_expire = "Never" in lines
    return {
        "name": "Password Expiry Policy",
        "status": "warning" if no_expire else "ok",
        "detail": "Passwords never expire — consider setting a max age." if no_expire else "Password expiry policy is set."
    }

def run_all_checks():
    return [
        check_firewall(),
        check_windows_update(),
        check_guest_account(),
        check_open_ports(),
        check_antivirus(),
        check_password_policy()
    ]
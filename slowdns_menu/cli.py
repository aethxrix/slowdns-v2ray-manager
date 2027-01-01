"""Interactive dashboard & CLI entrypoint — Script by Terousd."""

import argparse
import datetime
import os
import re
import shutil
import subprocess
import sys
import time
import uuid

from . import core, ui
from .ui import (
    BLUE, BOLD, CYAN, DIM, GREEN, MAGENTA, ORANGE, RED, RESET, SLATE, WHITE, YELLOW,
    badge, box_bottom, box_cols, box_row, box_sep, box_split_sep, box_top,
    clear_screen, pause,
)


def pick_user(users, prompt="Select user number or username: "):
    if not users:
        print(f"\n{YELLOW}No users available.{RESET}")
        return None
    ui.print_users_table(users)
    choice = input(f"\n  {CYAN}▸{RESET} {prompt}").strip()
    if not choice:
        return None
    if choice.isdigit() and 1 <= int(choice) <= len(users):
        return int(choice) - 1
    for idx, u in enumerate(users):
        if u["username"].lower() == choice.lower():
            return idx
    print(f"{RED}User not found.{RESET}")
    return None


def action_create_user():
    print(f"\n{BOLD}{GREEN}--- Create New User ---{RESET}")
    raw_u = input("Username (2-32 letters/numbers/-/_): ").strip()
    try:
        username = core.validate_username(raw_u)
    except ValueError as e:
        print(f"{RED}{e}{RESET}")
        return
    if any(u["username"].lower() == username.lower() for u in core.load_users()):
        print(f"{RED}User '{username}' already exists.{RESET}")
        return

    print("\nProtocol: 1) All (VLESS + VMess + SS, Recommended)  2) VLESS  3) VMess  4) Shadowsocks")
    p_map = {"1": "both", "2": "vless", "3": "vmess", "4": "ss"}
    p_ch = input("Choose [1-4] (default 1): ").strip() or "1"
    if p_ch not in p_map:
        print(f"{RED}Invalid protocol choice.{RESET}")
        return
    days_s = input("Valid for how many days? (0 = unlimited, default 30): ").strip()
    try:
        days = 30 if days_s == "" else int(days_s)
        if days < 0:
            raise ValueError()
    except ValueError:
        print(f"{RED}Invalid number of days.{RESET}")
        return
    q_s = input("Data quota in GB? (0 = unlimited, default 0): ").strip()
    try:
        quota_gb = 0.0 if q_s == "" else float(q_s)
        if quota_gb < 0:
            raise ValueError()
    except ValueError:
        print(f"{RED}Invalid quota value.{RESET}")
        return

    raw_uid = input("Custom UUID or text (e.g. name / @handle, Enter for random): ").strip()
    resolved_uid, uid_note = core.resolve_custom_uuid(raw_uid)
    if uid_note:
        print(f"{YELLOW}{uid_note}{RESET}")

    dl_s = input("Device limit? (0 = unlimited, 1+ = freeze on extra device, default 0): ").strip()
    try:
        max_devices = 0 if dl_s == "" else int(dl_s)
        if max_devices < 0:
            raise ValueError()
    except ValueError:
        print(f"{RED}Invalid device limit.{RESET}")
        return

    today = datetime.date.today()
    expires = "unlimited" if days == 0 else (today + datetime.timedelta(days=days)).isoformat()
    user = core.normalize_user({
        "username": username, "uuid": resolved_uid, "protocol": p_map[p_ch],
        "created": today.isoformat(), "expires": expires, "enabled": True,
        "quota_gb": quota_gb, "used_bytes": 0, "disable_reason": "",
        "max_devices": max_devices, "qx_key": core.generate_user_qx_key(),
    })
    try:
        with core.state_lock():
            cfg, users = core.load_config(), core.load_users()
            if any(u["username"].lower() == username.lower() for u in users):
                print(f"{RED}User '{username}' already exists.{RESET}")
                return
            users.append(user)
            core.sync_xray(cfg, users, restart=True)
            core.save_json_atomic(core.USERS_FILE, users)
        ui.print_user_config(cfg, user)
    except Exception as e:
        print(f"{RED}Error creating user: {e}{RESET}")


def action_show_user():
    cfg, users = core.load_config(), core.load_users()
    idx = pick_user(users, "Enter user number or username to view config: ")
    if idx is None:
        return
    qr = input("Show QR code too? [y/N]: ").strip().lower() == "y"
    ui.print_user_config(cfg, users[idx], show_qr=qr)


def action_manage_user():
    users = core.load_users()
    idx = pick_user(users, "Enter user number or username to manage: ")
    if idx is None:
        return
    u = users[idx]
    st_lbl = f"{GREEN}ENABLED{RESET}" if u.get("enabled", True) else f"{RED}DISABLED{RESET}"
    print()
    print(box_top(f"MANAGE USER: {u['username']}", color=BLUE))
    print(box_row(f"  {badge(1, GREEN)} {WHITE}Renew / Extend Expiry      {RESET} {YELLOW}[{u['expires']}]{RESET}", color=BLUE))
    print(box_row(f"  {badge(2, YELLOW)} {WHITE}Toggle Enable / Disable    {RESET} [{st_lbl}]", color=BLUE))
    print(box_row(f"  {badge(3, CYAN)} {WHITE}Set Data Quota (GB)        {RESET} {CYAN}[{core.format_quota(u.get('quota_gb', 0))}]{RESET}", color=BLUE))
    print(box_row(f"  {badge(4, ORANGE)} {WHITE}Reset Traffic Counter to 0 {RESET} {SLATE}[{core.format_bytes(u.get('used_bytes', 0))}]{RESET}", color=BLUE))
    print(box_row(f"  {badge(5, MAGENTA)} {WHITE}Change Protocol            {RESET} {MAGENTA}[{u.get('protocol', 'both').upper()}]{RESET}", color=BLUE))
    qst = core.get_user_qx_status(u)
    dl_lbl = f"{RED}FROZEN {len(qst['devices'])}/{qst['maxDevices']}{RESET}" if qst["frozen"] else (f"{len(qst['devices'])}/{qst['maxDevices']}" if qst["maxDevices"] > 0 else "unlimited")
    print(box_row(f"  {badge(6, RED)} {RED}Change / Custom UUID{RESET}        {SLATE}(breaks old links){RESET}", color=BLUE))
    print(box_row(f"  {badge(7, CYAN)} {WHITE}Change Device Limit        {RESET} {CYAN}[{dl_lbl}]{RESET}", color=BLUE))
    print(box_row(f"  {badge(8, GREEN)} {WHITE}Unfreeze / Reset Devices   {RESET} {SLATE}(clears seen phones){RESET}", color=BLUE))
    print(box_row(f"  {badge(9, YELLOW)} {WHITE}Rotate User QX Lock Key    {RESET} {SLATE}(cuts off old key){RESET}", color=BLUE))
    print(box_row(f"  {badge(0, SLATE)} {WHITE}Back{RESET}", color=BLUE))
    print(box_bottom(color=BLUE))
    ch = input(f"  {BLUE}▸{RESET} {BOLD}Select option [0-9]:{RESET} ").strip()

    if ch == "1":
        try:
            days = int(input("Add how many days? (0 = unlimited): ").strip())
            if days < 0:
                raise ValueError()
        except ValueError:
            print(f"{RED}Invalid days.{RESET}")
            return
        today = datetime.date.today()
        if days == 0:
            u["expires"] = "unlimited"
        else:
            base = today
            if u.get("expires") not in (None, "", "unlimited"):
                try:
                    p = datetime.date.fromisoformat(u["expires"])
                    if p > today:
                        base = p
                except ValueError:
                    pass
            u["expires"] = (base + datetime.timedelta(days=days)).isoformat()
        u["enabled"] = True
        if u.get("disable_reason") == "expired":
            u["disable_reason"] = ""
    elif ch == "2":
        u["enabled"] = not bool(u.get("enabled", True))
        u["disable_reason"] = "" if u["enabled"] else "manual"
    elif ch == "3":
        try:
            q = float(input("New quota in GB (0 = unlimited): ").strip())
            if q < 0:
                raise ValueError()
        except ValueError:
            print(f"{RED}Invalid quota.{RESET}")
            return
        u["quota_gb"] = q
        if not core.is_user_over_quota(u) and u.get("disable_reason") == "quota":
            u["enabled"] = True
            u["disable_reason"] = ""
    elif ch == "4":
        u["used_bytes"] = 0
        if u.get("disable_reason") == "quota":
            u["enabled"] = True
            u["disable_reason"] = ""
    elif ch == "5":
        pmap = {"1": "both", "2": "vless", "3": "vmess"}
        pc = input("1) Both  2) VLESS  3) VMess: ").strip()
        if pc not in pmap:
            print(f"{RED}Invalid protocol.{RESET}")
            return
        u["protocol"] = pmap[pc]
    elif ch == "6":
        raw_uid = input(f"{YELLOW}Enter custom UUID/text (or press Enter for random, 'c' to cancel): {RESET}").strip()
        if raw_uid.lower() == "c":
            return
        resolved_uid, uid_note = core.resolve_custom_uuid(raw_uid)
        if uid_note:
            print(f"{YELLOW}{uid_note}{RESET}")
        u["uuid"] = resolved_uid
    elif ch == "7":
        try:
            dl = int(input("New device limit (0 = unlimited, 1+ = freeze on extra device): ").strip())
            if dl < 0:
                raise ValueError()
        except ValueError:
            print(f"{RED}Invalid device limit.{RESET}")
            return
        u["max_devices"] = dl
        if not u.get("qx_key"):
            u["qx_key"] = core.generate_user_qx_key()
    elif ch == "8":
        if not u.get("qx_key"):
            print(f"{YELLOW}This user uses the legacy shared key (set a device limit first to assign a per-user key).{RESET}")
            return
        mode = input("  1) Unfreeze only (keep seen phones)   2) Reset phones & unfreeze [default 2]: ").strip() or "2"
        core.reset_user_qx_devices(u, unfreeze_only=(mode == "1"))
        print(f"{GREEN}Updated device state for '{u['username']}'.{RESET}")
        return
    elif ch == "9":
        if input(f"{YELLOW}Rotate QX Lock Key for '{u['username']}'? Old key stops working. [y/N]: {RESET}").strip().lower() != "y":
            return
        u["qx_key"] = core.generate_user_qx_key()
    else:
        return

    try:
        with core.state_lock():
            cfg, fresh = core.load_config(), core.load_users()
            for i, fu in enumerate(fresh):
                if fu["username"] == u["username"]:
                    if ch != "4":
                        u["used_bytes"] = fu.get("used_bytes", u.get("used_bytes", 0))
                    fresh[i] = u
                    break
            flush = ch != "4"
            if ch == "4" and core.is_service_active("xray"):
                core.query_xray_user_stats(cfg, reset=True)
            core.sync_xray(cfg, fresh, restart=True, flush_stats=flush)
            core.save_json_atomic(core.USERS_FILE, fresh)
        print(f"{GREEN}Updated user '{u['username']}' successfully.{RESET}")
        if ch in ("5", "6", "7", "9"):
            ui.print_user_config(cfg, u)
    except Exception as e:
        print(f"{RED}Error updating user: {e}{RESET}")


def action_delete_user():
    users = core.load_users()
    idx = pick_user(users, "Enter user number or username to delete: ")
    if idx is None:
        return
    target = users[idx]
    if input(f"{YELLOW}Delete user '{target['username']}' permanently? [y/N]: {RESET}").strip().lower() != "y":
        print("Cancelled.")
        return
    try:
        with core.state_lock():
            cfg = core.load_config()
            rem = [u for u in core.load_users() if u["username"].lower() != target["username"].lower()]
            core.sync_xray(cfg, rem, restart=True)
            core.save_json_atomic(core.USERS_FILE, rem)
        print(f"{GREEN}Deleted user '{target['username']}'.{RESET}")
    except Exception as e:
        print(f"{RED}Error deleting user: {e}{RESET}")


def action_port_manager():
    while True:
        cfg = core.load_config()
        ui.print_ports_table(cfg)
        bind_tag = f"{YELLOW}PUBLIC 0.0.0.0{RESET}" if cfg.get("v2ray_bind", "0.0.0.0") == "0.0.0.0" else f"{GREEN}LOCAL-ONLY 127.0.0.1{RESET}"
        print(box_top("PORT MANAGER OPTIONS", color=YELLOW))
        print(box_row(f"  {badge(1, CYAN)} {WHITE}Change SlowDNS Port (UDP){RESET}            {YELLOW}[{cfg['slowdns_port']}]{RESET}", color=YELLOW))
        print(box_row(f"  {badge(2, CYAN)} {WHITE}Change V2Ray / Xray Main Port (TCP){RESET}  {YELLOW}[{cfg['v2ray_port']}]{RESET}", color=YELLOW))
        print(box_row(f"  {badge(3, BLUE)} {WHITE}Change VLESS WS Internal Port (TCP){RESET}  {SLATE}[{cfg['vless_ws_port']}]{RESET}", color=YELLOW))
        print(box_row(f"  {badge(4, BLUE)} {WHITE}Change VMess WS Internal Port (TCP){RESET}  {SLATE}[{cfg['vmess_ws_port']}]{RESET}", color=YELLOW))
        print(box_row(f"  {badge(5, BLUE)} {WHITE}Change VMess TCP Internal Port (TCP){RESET} {SLATE}[{cfg['vmess_tcp_port']}]{RESET}", color=YELLOW))
        print(box_row(f"  {badge(6, BLUE)} {WHITE}Change Xray Stats API Port (TCP){RESET}     {SLATE}[{cfg['api_port']}]{RESET}", color=YELLOW))
        print(box_sep(color=YELLOW))
        print(box_row(f"  {badge(7, GREEN)} {WHITE}Toggle UDP 53 → SlowDNS Port iptables Redirect{RESET}", color=YELLOW))
        print(box_row(f"  {badge(8, MAGENTA)} {WHITE}Toggle V2Ray Bind (Public ↔ SlowDNS-Only){RESET} [{bind_tag}]", color=YELLOW))
        print(box_row(f"  {badge(9, ORANGE)} {WHITE}Reset All Ports to Defaults (53, 80, 10001-10003, 10085){RESET}", color=YELLOW))
        print(box_row(f"  {badge(10, CYAN)} {WHITE}Show All System Listening Ports (ss -tulnp){RESET}", color=YELLOW))
        print(box_row(f"  {badge(0, RED)} {WHITE}Back to Main Menu{RESET}", color=YELLOW))
        print(box_bottom(color=YELLOW))
        choice = input(f"  {YELLOW}▸{RESET} {BOLD}Select option [0-10]:{RESET} ").strip()
        if choice in ("0", ""):
            break
        elif choice in ("1", "2", "3", "4", "5", "6"):
            key, label, proto, bind, desc = core.PORT_FIELDS[int(choice) - 1]
            cur_p = int(cfg[key])
            print(f"\n{BOLD}{YELLOW}Change {label} ({proto.upper()}, {bind}){RESET}\n{DIM}{desc}{RESET}")
            raw = input(f"New port [1-65535] (current {cur_p}, blank to cancel): ").strip()
            if not raw:
                continue
            try:
                np = core.validate_port_number(raw)
                redir = None
                if key == "slowdns_port" and np != 53:
                    redir = input(f"Auto-redirect UDP 53 -> {np} via iptables? [Y/n]: ").strip().lower() != "n"
                _, _, chg = core.apply_port_changes({key: np}, udp53_redirect=redir)
                print(f"{GREEN}Updated {label}: {cur_p} -> {np}.{RESET}" if chg else f"{YELLOW}Port unchanged.{RESET}")
            except Exception as e:
                print(f"{RED}Error: {e}{RESET}")
            pause()
        elif choice == "7":
            if int(cfg["slowdns_port"]) == 53:
                print(f"{YELLOW}SlowDNS is already on UDP 53; redirect is only for non-53 ports.{RESET}")
            else:
                try:
                    ns = not bool(cfg.get("udp53_redirect", False))
                    core.apply_port_changes({}, udp53_redirect=ns)
                    print(f"{GREEN}UDP 53 Redirect {'ENABLED' if ns else 'DISABLED'}.{RESET}")
                except Exception as e:
                    print(f"{RED}Error: {e}{RESET}")
            pause()
        elif choice == "8":
            nb = "127.0.0.1" if cfg.get("v2ray_bind", "0.0.0.0") == "0.0.0.0" else "0.0.0.0"
            try:
                core.apply_port_changes({}, v2ray_bind=nb)
                print(f"{GREEN}V2Ray bind switched to {nb}.{RESET}")
            except Exception as e:
                print(f"{RED}Error: {e}{RESET}")
            pause()
        elif choice == "9":
            if input(f"{YELLOW}Reset all ports to defaults? [y/N]: {RESET}").strip().lower() == "y":
                try:
                    core.apply_port_changes({f[0]: core.DEFAULT_CONFIG[f[0]] for f in core.PORT_FIELDS}, udp53_redirect=False)
                    print(f"{GREEN}All ports reset to defaults.{RESET}")
                except Exception as e:
                    print(f"{RED}Error: {e}{RESET}")
            pause()
        elif choice == "10":
            print(subprocess.run(["ss", "-tulnp"], capture_output=True, text=True).stdout.strip())
            pause()


def action_slowdns_settings():
    while True:
        cfg = core.load_config()
        exp_m = f"{GREEN}Auto-Disable{RESET}" if cfg.get("auto_disable_expired", True) else f"{RED}Auto-Delete{RESET}"
        backend = cfg.get("slowdns_backend", "v2ray")
        be_lbl = f"{GREEN}Shadowsocks ({cfg.get('ss_method', 'aes-128-gcm')}){RESET}" if backend == "ss" else f"{CYAN}VLESS / VMess (:{cfg['v2ray_port']}){RESET}"
        print()
        print(box_top("SLOWDNS & TRANSPORT SETTINGS", color=CYAN))
        print(box_row(f"  {badge(1, CYAN)} {WHITE}Change NS Domain        {RESET} {YELLOW}{cfg['ns_domain']}{RESET}", color=CYAN))
        print(box_row(f"  {badge(2, CYAN)} {WHITE}Change A / Host Domain  {RESET} {YELLOW}{cfg['a_domain']}{RESET}", color=CYAN))
        print(box_row(f"  {badge(3, CYAN)} {WHITE}Change / Auto-Detect IP {RESET} {YELLOW}{cfg['server_ip']}{RESET}", color=CYAN))
        print(box_row(f"  {badge(4, MAGENTA)} {WHITE}Tune SlowDNS MTU        {RESET} {MAGENTA}{cfg['dns_mtu']}{RESET}", color=CYAN))
        print(box_row(f"  {badge(5, BLUE)} {WHITE}Change VLESS WS Path    {RESET} {CYAN}{cfg['vless_ws_path']}{RESET}", color=CYAN))
        print(box_row(f"  {badge(6, BLUE)} {WHITE}Change VMess WS Path    {RESET} {CYAN}{cfg['vmess_ws_path']}{RESET}", color=CYAN))
        print(box_row(f"  {badge(7, GREEN)} {WHITE}Expiry Policy Mode      {RESET} {exp_m}", color=CYAN))
        print(box_row(f"  {badge(8, YELLOW)} {WHITE}Rotate QX Lock Key      {RESET} {SLATE}(cuts off old QXA1 configs){RESET}", color=CYAN))
        print(box_row(f"  {badge(9, MAGENTA)} {WHITE}SlowDNS Backend         {RESET} {be_lbl}", color=CYAN))
        print(box_sep(color=CYAN))
        print(box_row(f"  {badge(10, RED)} {RED}Regenerate SlowDNS Keypair{RESET} {SLATE}(breaks existing client keys){RESET}", color=CYAN))
        print(box_row(f"  {badge(0, SLATE)} {WHITE}Back to Main Menu{RESET}", color=CYAN))
        print(box_bottom(color=CYAN))
        ch = input(f"  {CYAN}▸{RESET} {BOLD}Select option [0-10]:{RESET} ").strip()
        if ch in ("0", ""):
            break
        elif ch == "1":
            ns = input("New NS Domain: ").strip()
            if not ns or " " in ns or "." not in ns:
                print(f"{RED}Invalid domain.{RESET}")
            else:
                ok_dns, info_dns = core.verify_slowdns_dns(ns, cfg.get("server_ip", ""))
                proceed = True
                resolved_a = info_dns if ok_dns and info_dns else cfg.get("a_domain", "")
                if not ok_dns:
                    print(f"{RED}{info_dns}{RESET}")
                    proceed = input("Save this NS Domain anyway? [y/N]: ").strip().lower() == "y"
                if proceed:
                    with core.state_lock():
                        old = core.load_config()
                        nc = dict(old, ns_domain=ns, a_domain=resolved_a or old.get("a_domain", ""))
                        try:
                            core.update_dnstt_service(nc, restart=True)
                            time.sleep(0.5)
                            if not core.is_service_active("dnstt-server"):
                                raise RuntimeError("dnstt-server failed to start")
                            core.save_json_atomic(core.CONFIG_FILE, nc, mode=0o644)
                            print(f"{GREEN}NS Domain updated to {ns}.{RESET}")
                        except Exception as e:
                            core.update_dnstt_service(old, restart=True)
                            print(f"{RED}Failed ({e}); rolled back.{RESET}")
            pause()
        elif ch == "2":
            na = input("New Host / A Domain: ").strip()
            if na and " " not in na:
                with core.state_lock():
                    c = core.load_config()
                    c["a_domain"] = na
                    core.save_json_atomic(core.CONFIG_FILE, c, mode=0o644)
                print(f"{GREEN}Host/A Domain updated to {na}.{RESET}")
            else:
                print(f"{RED}Invalid host/domain.{RESET}")
            pause()
        elif ch == "3":
            det = core.detect_public_ip()
            nip = input(f"New Server IP (Enter for {det}): ").strip() or det
            if nip and re.match(r"^[0-9a-fA-F.:]+$", nip):
                with core.state_lock():
                    c = core.load_config()
                    c["server_ip"] = nip
                    core.save_json_atomic(core.CONFIG_FILE, c, mode=0o644)
                print(f"{GREEN}Server IP updated to {nip}.{RESET}")
            else:
                print(f"{RED}Invalid IP.{RESET}")
            pause()
        elif ch == "4":
            print("  Presets: 512 (strict ISPs), 900, 1100 (Normal), 1232 (Fast), 1452 (Super Fast)")
            try:
                mtu = int(input(f"New MTU [512-1452] (current {cfg['dns_mtu']}): ").strip())
                if not (512 <= mtu <= 1452):
                    raise ValueError("MTU must be 512-1452.")
            except ValueError as e:
                print(f"{RED}{e}{RESET}")
                pause()
                continue
            with core.state_lock():
                old = core.load_config()
                nc = dict(old, dns_mtu=mtu)
                try:
                    core.update_dnstt_service(nc, restart=True)
                    time.sleep(0.5)
                    if not core.is_service_active("dnstt-server"):
                        raise RuntimeError("dnstt-server failed to start")
                    core.save_json_atomic(core.CONFIG_FILE, nc, mode=0o644)
                    print(f"{GREEN}SlowDNS MTU updated to {mtu}.{RESET}")
                except Exception as e:
                    core.update_dnstt_service(old, restart=True)
                    print(f"{RED}Failed ({e}); rolled back to {old['dns_mtu']}.{RESET}")
            pause()
        elif ch in ("5", "6"):
            k = "vless_ws_path" if ch == "5" else "vmess_ws_path"
            ok = "vmess_ws_path" if ch == "5" else "vless_ws_path"
            rp = input(f"New path starting with '/' (current {cfg[k]}): ").strip()
            if not rp.startswith("/") or " " in rp or len(rp) < 2 or rp == cfg[ok]:
                print(f"{RED}Invalid or duplicate WS path.{RESET}")
            else:
                try:
                    with core.state_lock():
                        c, u = core.load_config(), core.load_users()
                        c[k] = rp
                        core.sync_xray(c, u, restart=True)
                        core.save_json_atomic(core.USERS_FILE, u)
                        core.save_json_atomic(core.CONFIG_FILE, c, mode=0o644)
                    print(f"{GREEN}Updated {k} to {rp}.{RESET}")
                except Exception as e:
                    print(f"{RED}Error: {e}{RESET}")
            pause()
        elif ch == "7":
            with core.state_lock():
                c = core.load_config()
                c["auto_disable_expired"] = not bool(c.get("auto_disable_expired", True))
                core.save_json_atomic(core.CONFIG_FILE, c, mode=0o644)
            print(f"{GREEN}Expiry mode updated.{RESET}")
            pause()
        elif ch == "8":
            if input(f"{YELLOW}Rotate QX Lock Key? Old QXA1 configs will stop working. [y/N]: {RESET}").strip().lower() == "y":
                with core.state_lock():
                    new_k = core.rotate_qxkey()
                    c = core.load_config()
                    core.update_dnstt_service(c, restart=True)
                print(f"{GREEN}New QX Lock Key: {new_k}{RESET}")
            pause()
        elif ch == "9":
            print(f"\n  {BOLD}SlowDNS Backend:{RESET}")
            print("    1) VLESS / VMess  (default, port 80 — both work together)")
            print("    2) Shadowsocks    (port 10004 — aes-128-gcm / chacha20-ietf-poly1305)")
            b_ch = input("  Choose [1-2] (Enter to cancel): ").strip()
            if b_ch not in ("1", "2"):
                continue
            new_be = "ss" if b_ch == "2" else "v2ray"
            new_method = cfg.get("ss_method", "aes-128-gcm")
            if new_be == "ss":
                print(f"\n  {BOLD}Shadowsocks Cipher:{RESET}")
                print("    1) aes-128-gcm              (default, fastest avg)")
                print("    2) chacha20-ietf-poly1305")
                m_ch = input("  Choose [1-2, default 1]: ").strip() or "1"
                new_method = "chacha20-ietf-poly1305" if m_ch == "2" else "aes-128-gcm"
            with core.state_lock():
                old = core.load_config()
                users = core.load_users()
                nc = dict(old, slowdns_backend=new_be, ss_method=new_method)
                try:
                    core.sync_xray(nc, users, restart=True)
                    core.update_dnstt_service(nc, restart=True)
                    time.sleep(0.5)
                    if not core.is_service_active("dnstt-server"):
                        raise RuntimeError("dnstt-server failed to start")
                    core.save_json_atomic(core.CONFIG_FILE, nc, mode=0o644)
                    label = f"Shadowsocks ({new_method})" if new_be == "ss" else "VLESS / VMess"
                    print(f"{GREEN}SlowDNS backend switched to {label}.{RESET}")
                except Exception as e:
                    core.sync_xray(old, users, restart=True)
                    core.update_dnstt_service(old, restart=True)
                    print(f"{RED}Failed ({e}); rolled back.{RESET}")
            pause()
        elif ch == "10":
            if input(f"{RED}Regenerate SlowDNS keys? [y/N]: {RESET}").strip().lower() == "y":
                with core.state_lock():
                    gen_bin = core.QXDNSTT_BIN if os.path.isfile(core.QXDNSTT_BIN) else core.DNSTT_BIN
                    cmd = [gen_bin, "-gen-key", "-privkey-file", core.PRIVKEY_FILE, "-pubkey-file", core.PUBKEY_FILE]
                    if gen_bin == core.QXDNSTT_BIN:
                        cmd += ["-qxkey-file", core.QXKEY_FILE]
                    subprocess.run(cmd, check=True)
                    os.chmod(core.PRIVKEY_FILE, 0o600)
                    os.chmod(core.PUBKEY_FILE, 0o644)
                    core.ensure_dnstt_user_and_perms()
                    subprocess.run([core.find_bin("systemctl"), "restart", "dnstt-server"], check=True)
                print(f"{GREEN}New Public Key: {core.get_pubkey()}{RESET}")
                if os.path.isfile(core.QXKEY_FILE):
                    print(f"{GREEN}New QX Lock Key: {core.get_qxkey()}{RESET}")
            pause()


def action_performance_boost():
    while True:
        cfg = core.load_config()
        cur = cfg.get("tweak_profile", "normal")
        ui.print_boost_status()
        print(box_top("CHOOSE PERFORMANCE PROFILE", color=MAGENTA))
        cols = {"normal": GREEN, "fast": YELLOW, "superfast": MAGENTA}
        short = {
            "normal": "MTU 1100 │ 16MB buf │ Nice 0   (Balanced)",
            "fast": "MTU 1200 │ 25MB buf │ Nice -5  (High Speed)",
            "superfast": "MTU 1232 │ 32MB buf │ Nice -10 (Max Boost)",
        }
        for i, key in enumerate(("normal", "fast", "superfast"), 1):
            p = core.TWEAK_PROFILES[key]
            mark = f" {GREEN}● ACTIVE{RESET}" if key == cur else ""
            print(box_row(f"  {badge(i, cols[key])} {BOLD}{cols[key]}{p['label']:<10}{RESET} {SLATE}{short[key]}{RESET}{mark}", color=MAGENTA))
        print(box_sep(color=MAGENTA))
        print(box_row(f"  {badge(4, CYAN)} {WHITE}Clear RAM Cache Now (sync + drop_caches){RESET}", color=MAGENTA))
        print(box_row(f"  {badge(0, RED)} {WHITE}Back to Main Menu{RESET}", color=MAGENTA))
        print(box_bottom(color=MAGENTA))
        ch = input(f"  {MAGENTA}▸{RESET} {BOLD}Select profile [0-4]:{RESET} ").strip()
        if ch in ("0", ""):
            break
        elif ch in ("1", "2", "3"):
            key = ("normal", "fast", "superfast")[int(ch) - 1]
            t_mtu = core.TWEAK_PROFILES[key]["dns_mtu"]
            keep = False
            if int(cfg["dns_mtu"]) != t_mtu:
                keep = input(f"  Update SlowDNS MTU {cfg['dns_mtu']} -> {t_mtu}? [Y/n]: ").strip().lower() == "n"
            try:
                prof, cnt = core.apply_tweak_profile(key, keep_mtu=keep)
                print(f"{GREEN}Applied '{prof['label']}' ({cnt} kernel params, MTU={core.load_config()['dns_mtu']}).{RESET}")
            except Exception as e:
                print(f"{RED}Failed: {e}{RESET}")
            pause()
        elif ch == "4":
            try:
                subprocess.run(["sync"], check=True)
                open("/proc/sys/vm/drop_caches", "w").write("3\n")
                print(f"{GREEN}RAM caches cleared. {core.get_mem_summary()}{RESET}")
            except Exception as e:
                print(f"{RED}Error: {e}{RESET}")
            pause()


def action_auto_reboot():
    while True:
        cfg = core.load_config()
        ar = cfg["auto_reboot"]
        tz = core.get_server_timezone()
        now_s = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        m_lbl = f"{CYAN}Soft Restart (Xray + SlowDNS){RESET}" if ar.get("soft_only") else f"{ORANGE}Full VPS Reboot (stats flushed){RESET}"
        print()
        print(box_top("AUTO REBOOT SYSTEM", color=ORANGE))
        print(box_row(f"  {SLATE}Status      {RESET} {ui.format_autoreboot_summary(cfg)}", color=ORANGE))
        print(box_row(f"  {SLATE}Server Time {RESET} {WHITE}{now_s}{RESET} {CYAN}({tz}){RESET}", color=ORANGE))
        print(box_row(f"  {SLATE}Reboot Type {RESET} {m_lbl}", color=ORANGE))
        print(box_sep(color=ORANGE))
        print(box_row(f"  {badge(1, GREEN)} {WHITE}Enable Daily Auto Reboot (e.g. 04:00){RESET}", color=ORANGE))
        print(box_row(f"  {badge(2, GREEN)} {WHITE}Enable Every N Hours Auto Reboot (1/2/3/4/6/8/12/24h){RESET}", color=ORANGE))
        print(box_row(f"  {badge(3, GREEN)} {WHITE}Enable Weekly Auto Reboot (day + time){RESET}", color=ORANGE))
        print(box_row(f"  {badge(4, YELLOW)} {WHITE}Toggle Reboot Type (Full VPS ↔ Soft Service Restart){RESET}", color=ORANGE))
        print(box_row(f"  {badge(5, RED)} {WHITE}Disable Auto Reboot{RESET}", color=ORANGE))
        print(box_sep(color=ORANGE))
        print(box_row(f"  {badge(6, CYAN)} {WHITE}Change Server Timezone (Asia/Dhaka / Etc/UTC){RESET}", color=ORANGE))
        print(box_row(f"  {badge(7, BLUE)} {WHITE}View Auto Reboot Log{RESET}", color=ORANGE))
        print(box_row(f"  {badge(8, RED)} {BOLD}{RED}Reboot VPS Now{RESET} {SLATE}(flushes traffic stats first){RESET}", color=ORANGE))
        print(box_row(f"  {badge(0, SLATE)} {WHITE}Back to Main Menu{RESET}", color=ORANGE))
        print(box_bottom(color=ORANGE))
        ch = input(f"  {ORANGE}▸{RESET} {BOLD}Select option [0-8]:{RESET} ").strip()
        if ch in ("0", ""):
            break
        elif ch == "1":
            try:
                hh, mm = core.parse_hhmm(input("Daily reboot time HH:MM [04:00]: ").strip() or "04:00")
                with core.state_lock():
                    c = core.load_config()
                    c["auto_reboot"].update({"enabled": True, "mode": "daily", "hour": hh, "minute": mm})
                    core.write_autoreboot_cron(c)
                    core.save_json_atomic(core.CONFIG_FILE, c, mode=0o644)
                print(f"{GREEN}Scheduled daily at {hh:02d}:{mm:02d} ({tz}).{RESET}")
            except Exception as e:
                print(f"{RED}Error: {e}{RESET}")
            pause()
        elif ch == "2":
            try:
                ih = int(input(f"Every how many hours? {core.VALID_INTERVAL_HOURS}: ").strip())
                if ih not in core.VALID_INTERVAL_HOURS:
                    raise ValueError(f"Choose one of {core.VALID_INTERVAL_HOURS}.")
                with core.state_lock():
                    c = core.load_config()
                    c["auto_reboot"].update({"enabled": True, "mode": "interval", "interval_hours": ih})
                    core.write_autoreboot_cron(c)
                    core.save_json_atomic(core.CONFIG_FILE, c, mode=0o644)
                print(f"{GREEN}Scheduled every {ih} hour(s).{RESET}")
            except Exception as e:
                print(f"{RED}Error: {e}{RESET}")
            pause()
        elif ch == "3":
            try:
                wd = int(input("Day [0=Sun..6=Sat, default 0]: ").strip() or "0")
                if not (0 <= wd <= 6):
                    raise ValueError("Day must be 0-6.")
                hh, mm = core.parse_hhmm(input("Time HH:MM [04:00]: ").strip() or "04:00")
                with core.state_lock():
                    c = core.load_config()
                    c["auto_reboot"].update({"enabled": True, "mode": "weekly", "weekday": wd, "hour": hh, "minute": mm})
                    core.write_autoreboot_cron(c)
                    core.save_json_atomic(core.CONFIG_FILE, c, mode=0o644)
                print(f"{GREEN}Scheduled every {core.WEEKDAYS[wd]} at {hh:02d}:{mm:02d}.{RESET}")
            except Exception as e:
                print(f"{RED}Error: {e}{RESET}")
            pause()
        elif ch == "4":
            with core.state_lock():
                c = core.load_config()
                c["auto_reboot"]["soft_only"] = not bool(c["auto_reboot"].get("soft_only", False))
                if c["auto_reboot"].get("enabled"):
                    core.write_autoreboot_cron(c)
                core.save_json_atomic(core.CONFIG_FILE, c, mode=0o644)
            print(f"{GREEN}Auto-reboot type toggled.{RESET}")
            pause()
        elif ch == "5":
            with core.state_lock():
                c = core.load_config()
                c["auto_reboot"]["enabled"] = False
                core.write_autoreboot_cron(c)
                core.save_json_atomic(core.CONFIG_FILE, c, mode=0o644)
            print(f"{YELLOW}Auto-reboot disabled.{RESET}")
            pause()
        elif ch == "6":
            ntz = input(f"Timezone (Asia/Dhaka, Etc/UTC; current {tz}): ").strip()
            if ntz and shutil.which("timedatectl"):
                r = subprocess.run(["timedatectl", "set-timezone", ntz], capture_output=True, text=True)
                if r.returncode == 0:
                    subprocess.run([core.find_bin("systemctl"), "restart", "cron"], capture_output=True)
                    print(f"{GREEN}Timezone set to {ntz}.{RESET}")
                else:
                    print(f"{RED}{r.stderr.strip()}{RESET}")
            pause()
        elif ch == "7":
            print(open(core.AUTOREBOOT_LOG).read()[-2000:] if os.path.exists(core.AUTOREBOOT_LOG) else f"{YELLOW}No log entries yet.{RESET}")
            pause()
        elif ch == "8":
            if input(f"{RED}Flush stats and reboot VPS now? [y/N]: {RESET}").strip().lower() == "y":
                core.enforce_users(quiet=True)
                open(core.AUTOREBOOT_LOG, "a").write(f"{datetime.datetime.now().isoformat(timespec='seconds')} [manual-reboot]\n")
                subprocess.run([core.find_bin("reboot", ("/usr/sbin/reboot", "/sbin/reboot"))])
                sys.exit(0)
            pause()


def action_monitor_and_logs():
    while True:
        ui.print_server_info()
        print(box_top("LOGS & SYSTEM MONITOR", color=BLUE))
        print(box_row(f"  {badge(1, CYAN)} {WHITE}View Xray Recent Logs (last 40 lines){RESET}", color=BLUE))
        print(box_row(f"  {badge(2, CYAN)} {WHITE}View SlowDNS (dnstt) Recent Logs (last 40 lines){RESET}", color=BLUE))
        print(box_row(f"  {badge(3, GREEN)} {WHITE}View UFW Firewall Rules & Fail2Ban SSH Status{RESET}", color=BLUE))
        print(box_row(f"  {badge(4, YELLOW)} {WHITE}View System Resources (uptime, free, df){RESET}", color=BLUE))
        print(box_row(f"  {badge(0, RED)} {WHITE}Back to Main Menu{RESET}", color=BLUE))
        print(box_bottom(color=BLUE))
        ch = input(f"  {BLUE}▸{RESET} {BOLD}Select option [0-4]:{RESET} ").strip()
        if ch in ("0", ""):
            break
        elif ch == "1":
            subprocess.run(["journalctl", "-u", "xray", "-n", "40", "--no-pager"])
            pause()
        elif ch == "2":
            subprocess.run(["journalctl", "-u", "dnstt-server", "-n", "40", "--no-pager"])
            pause()
        elif ch == "3":
            if shutil.which("ufw"):
                subprocess.run(["ufw", "status", "numbered"])
            if shutil.which("fail2ban-client"):
                subprocess.run(["fail2ban-client", "status", "sshd"])
            pause()
        elif ch == "4":
            subprocess.run(["uptime"])
            subprocess.run(["free", "-h"])
            subprocess.run(["df", "-h", "/"])
            pause()


def action_backup_restore():
    while True:
        os.makedirs(core.BACKUP_DIR, exist_ok=True)
        archives = sorted([f for f in os.listdir(core.BACKUP_DIR) if f.endswith(".tar.gz")], reverse=True)
        print()
        print(box_top("BACKUP & RESTORE", color=GREEN))
        print(box_row(f"  {SLATE}Directory:{RESET} {WHITE}{core.BACKUP_DIR}{RESET}   {SLATE}│{RESET}   {SLATE}Saved:{RESET} {BOLD}{GREEN}{len(archives)}{RESET}", color=GREEN))
        print(box_sep(color=GREEN))
        print(box_row(f"  {badge(1, GREEN)} {WHITE}Create New Backup (.tar.gz, chmod 600){RESET}", color=GREEN))
        print(box_row(f"  {badge(2, YELLOW)} {WHITE}Restore From Existing Backup{RESET} {SLATE}({len(archives)} available){RESET}", color=GREEN))
        print(box_row(f"  {badge(3, CYAN)} {WHITE}List Backups{RESET}", color=GREEN))
        print(box_row(f"  {badge(0, RED)} {WHITE}Back to Main Menu{RESET}", color=GREEN))
        print(box_bottom(color=GREEN))
        ch = input(f"  {GREEN}▸{RESET} {BOLD}Select option [0-3]:{RESET} ").strip()
        if ch in ("0", ""):
            break
        elif ch == "1":
            try:
                p = core.create_backup()
                print(f"{GREEN}Backup created: {p} ({core.format_bytes(os.path.getsize(p))}){RESET}")
            except Exception as e:
                print(f"{RED}Backup failed: {e}{RESET}")
            pause()
        elif ch == "2":
            if not archives:
                print(f"{YELLOW}No backups found.{RESET}")
                pause()
                continue
            for i, name in enumerate(archives, 1):
                print(f"  {i}) {name}")
            sel = input("Select number or full path (blank to cancel): ").strip()
            if not sel:
                continue
            target = os.path.join(core.BACKUP_DIR, archives[int(sel) - 1]) if sel.isdigit() and 1 <= int(sel) <= len(archives) else sel
            if input(f"{YELLOW}Restore from '{target}'? [y/N]: {RESET}").strip().lower() == "y":
                try:
                    core.restore_backup(target)
                    print(f"{GREEN}Restored backup & restarted services.{RESET}")
                except Exception as e:
                    print(f"{RED}Restore failed: {e}{RESET}")
            pause()
        elif ch == "3":
            for name in archives:
                p = os.path.join(core.BACKUP_DIR, name)
                print(f"  - {p} ({core.format_bytes(os.path.getsize(p))})")
            if not archives:
                print(f"{YELLOW}No backups found.{RESET}")
            pause()


def action_restart_services():
    print(f"\n{YELLOW}Syncing config and restarting xray & dnstt-server...{RESET}")
    try:
        with core.state_lock():
            cfg, users = core.load_config(), core.load_users()
            core.sync_xray(cfg, users, restart=True)
            core.save_json_atomic(core.USERS_FILE, users)
            core.update_dnstt_service(cfg, restart=True)
        ui.print_ports_table(cfg)
    except Exception as e:
        print(f"{RED}Warning: {e}{RESET}")


def action_enforce_or_prune():
    print()
    print(box_top("QUOTA & EXPIRY ACTIONS", color=ORANGE))
    print(box_row(f"  {badge(1, GREEN)} {WHITE}Flush Stats & Enforce Expiry/Quotas Now{RESET}", color=ORANGE))
    print(box_row(f"  {badge(2, RED)} {WHITE}Permanently Delete All Expired Users Now{RESET}", color=ORANGE))
    print(box_row(f"  {badge(0, SLATE)} {WHITE}Back{RESET}", color=ORANGE))
    print(box_bottom(color=ORANGE))
    ch = input(f"  {ORANGE}▸{RESET} {BOLD}Select option [0-2]:{RESET} ").strip()
    if ch == "1":
        dis, dels = core.enforce_users(quiet=False)
        if dis:
            print(f"{YELLOW}Auto-disabled: {', '.join(dis)}{RESET}")
        if dels:
            print(f"{YELLOW}Auto-deleted: {', '.join(dels)}{RESET}")
        if not dis and not dels:
            print(f"{GREEN}All active users within limits. Stats flushed.{RESET}")
    elif ch == "2":
        removed = core.prune_expired()
        print(f"{GREEN}Removed: {', '.join(removed)}{RESET}" if removed else f"{GREEN}No expired users found.{RESET}")



def action_uninstall():
    print()
    print(box_top("UNINSTALL SLOWDNS + V2RAY (RESET VPS)", color=RED))
    print(box_row(f"  {RED}WARNING:{RESET} {WHITE}This permanently removes Xray, dnstt-server, all users,{RESET}", color=RED))
    print(box_row(f"  {WHITE}keys, cron jobs, sysctl tweaks, and the menu manager.{RESET}", color=RED))
    print(box_row(f"  {GREEN}SAFE:{RESET} {SLATE}Your SSH access and SSH firewall ports will NOT be touched.{RESET}", color=RED))
    print(box_bottom(color=RED))
    confirm = input(f"\n  {RED}▸{RESET} Type {BOLD}UNINSTALL{RESET} to confirm (anything else cancels): ").strip()
    if confirm != "UNINSTALL":
        print(f"{YELLOW}Uninstall cancelled.{RESET}")
        return
    purge_bk = input("  Also delete /root/backups? [y/N]: ").strip().lower() == "y"
    rm_swap = input("  Also remove 1GB /swapfile? [y/N]: ").strip().lower() == "y"
    dis_ufw = input("  Also disable UFW firewall completely? [y/N]: ").strip().lower() == "y"

    print(f"\n{YELLOW}Uninstalling everything...{RESET}")
    steps = core.uninstall_all(purge_backups=purge_bk, remove_swap=rm_swap, disable_ufw=dis_ufw)
    for st in steps:
        print(f"  {GREEN}✓{RESET} {st}")
    print(f"\n{BOLD}{GREEN}VPS reset complete! SlowDNS + V2Ray Pro Manager has been removed.{RESET}")
    sys.exit(0)



def action_update():
    print()
    print(box_top("UPDATE SLOWDNS + V2RAY MANAGER", color=CYAN))
    print(box_row(f"  {GREEN}SAFE:{RESET} {WHITE}Updates manager scripts and qxdnstt-server binary in-place.{RESET}", color=CYAN))
    print(box_row(f"  {SLATE}Keeps users.json, config.json, keys, device limits & Xray running.{RESET}", color=CYAN))
    print(box_bottom(color=CYAN))
    confirm = input(f"\n  {CYAN}▸{RESET} Run in-place update now? [Y/n]: ").strip().lower()
    if confirm in ("n", "no"):
        print(f"{YELLOW}Update cancelled.{RESET}")
        return
    if _run_inplace_update():
        print(f"\n{GREEN}Reloading updated menu...{RESET}")
        time.sleep(0.5)
        os.execv("/usr/local/bin/menu", ["/usr/local/bin/menu"])


def _run_inplace_update():
    import subprocess
    url = "https://raw.githubusercontent.com/aethxrix/slowdns-v2ray-manager/main/update-slowdns-v2ray.sh"
    print(f"\n{CYAN}[*]{RESET} Running updater from GitHub...")
    try:
        res = subprocess.run(
            ["bash", "-c", f"curl -fsSL --retry 3 --max-time 30 '{url}' | bash"],
            check=False,
        )
        if res.returncode != 0:
            print(f"{RED}Update failed (exit {res.returncode}).{RESET}")
            return False
        return True
    except Exception as e:
        print(f"{RED}Update failed: {e}{RESET}")
        return False


def _dispatch(choice):
    if choice == "1":
        action_create_user(); pause()
    elif choice == "2":
        ui.print_users_table(core.load_users()); pause()
    elif choice == "3":
        action_show_user(); pause()
    elif choice == "4":
        action_manage_user(); pause()
    elif choice == "5":
        action_delete_user(); pause()
    elif choice == "6":
        ui.print_live_traffic(); pause()
    elif choice == "7":
        action_port_manager()
    elif choice == "8":
        action_slowdns_settings()
    elif choice == "9":
        action_performance_boost()
    elif choice == "10":
        action_auto_reboot()
    elif choice == "11":
        action_monitor_and_logs()
    elif choice == "12":
        action_backup_restore()
    elif choice == "13":
        action_restart_services(); pause()
    elif choice == "14":
        action_enforce_or_prune(); pause()
    elif choice == "15":
        action_uninstall()
    elif choice == "16":
        action_update(); pause()
    elif choice == "0":
        print("Bye!")
        sys.exit(0)
    else:
        print(f"{RED}Invalid option.{RESET}")
        pause()


def main_menu():
    while True:
        clear_screen()
        ui.header()
        print(box_split_sep("USER MANAGEMENT", "SYSTEM & TUNING"))
        print(box_cols(f"  {badge(1, GREEN)} {WHITE}Create User (+ Quota){RESET}", f"  {badge(7, YELLOW)} {WHITE}Port Manager (Ports & NAT){RESET}"))
        print(box_cols(f"  {badge(2, CYAN)} {WHITE}List Users & Usage{RESET}", f"  {badge(8, CYAN)} {WHITE}SlowDNS & WS Settings{RESET}"))
        print(box_cols(f"  {badge(3, CYAN)} {WHITE}Show Config / Link / QR{RESET}", f"  {badge(9, MAGENTA)} {WHITE}Performance Boost (3 Modes){RESET}"))
        print(box_cols(f"  {badge(4, BLUE)} {WHITE}Manage User (Edit / Renew){RESET}", f"  {badge(10, ORANGE)} {WHITE}Auto Reboot System{RESET}"))
        print(box_cols(f"  {badge(5, RED)} {WHITE}Delete User{RESET}", f"  {badge(11, BLUE)} {WHITE}Server Info, Logs & Monitor{RESET}"))
        print(box_cols(f"  {badge(6, GREEN)} {WHITE}Live Traffic & Online{RESET}", f"  {badge(12, GREEN)} {WHITE}Backup & Restore (.tar.gz){RESET}"))
        print(box_sep(tee_top=True))
        print(box_row(f"  {badge(13, YELLOW)} {WHITE}Restart{RESET}  {SLATE}│{RESET}  {badge(14, ORANGE)} {WHITE}Enforce{RESET}  {SLATE}│{RESET}  {badge(15, RED)} {RED}Uninstall{RESET}  {SLATE}│{RESET}  {badge(16, CYAN)} {CYAN}Update{RESET}  {SLATE}│{RESET}  {badge(0, SLATE)} {WHITE}Exit{RESET}"))
        print(box_bottom())
        print(f"  {CYAN}◈{RESET} {BOLD}{WHITE}Script by Terousd{RESET}  {SLATE}│{RESET}  {BLUE}Telegram:{RESET} {CYAN}@QYRIX_Custom{RESET} {SLATE}(https://t.me/QYRIX_Custom){RESET}")
        try:
            choice = input(f"  {CYAN}▸{RESET} {BOLD}Select option [0-16]:{RESET} ").strip()
            _dispatch(choice)
        except (EOFError, KeyboardInterrupt):
            print(f"\n{YELLOW}Returned to main menu (press 0 to exit).{RESET}")
            time.sleep(0.4)


def cli():
    core.ensure_root()
    p = argparse.ArgumentParser(description="Slow DNS + V2Ray Manager v1.0.0 — Script by Terousd")
    p.add_argument("--sync", action="store_true")
    p.add_argument("--enforce", action="store_true")
    p.add_argument("--prune-expired", action="store_true")
    p.add_argument("--info", action="store_true")
    p.add_argument("--ports", action="store_true")
    p.add_argument("--traffic", action="store_true")
    p.add_argument("--set-port", metavar="TARGET=PORT", action="append")
    p.add_argument("--udp53-redirect", choices=["on", "off"])
    p.add_argument("--v2ray-bind", choices=["0.0.0.0", "127.0.0.1"])
    p.add_argument("--tweak", choices=["normal", "fast", "superfast"])
    p.add_argument("--keep-mtu", action="store_true")
    p.add_argument("--tweak-status", action="store_true")
    p.add_argument("--qx-info", action="store_true", help="Show QYRIX-Only QXA1 public key & lock key")
    p.add_argument("--rotate-qxkey", action="store_true", help="Rotate per-VPS QXA1 lock key")
    p.add_argument("--auto-reboot", metavar="SPEC")
    p.add_argument("--soft-reboot", action="store_true")
    p.add_argument("--backup", action="store_true")
    p.add_argument("--restore", metavar="ARCHIVE")
    p.add_argument("--create", metavar="USERNAME")
    p.add_argument("--uuid", metavar="UUID_OR_TEXT", default="")
    p.add_argument("--protocol", choices=["both", "vless", "vmess"], default="both")
    p.add_argument("--days", type=int, default=30)
    p.add_argument("--quota-gb", type=float, default=0)
    p.add_argument("--max-devices", type=int, default=0, help="Per-user device limit (0=unlimited, 1+=freeze on extra device)")
    p.add_argument("--delete", metavar="USERNAME")
    p.add_argument("--update", action="store_true", help="Update manager scripts and qxdnstt-server in-place (keeps users/config)")
    p.add_argument("--uninstall", action="store_true", help="Completely uninstall SlowDNS + V2Ray and reset VPS")
    p.add_argument("--yes", action="store_true", help="Skip interactive confirmation for --uninstall")
    p.add_argument("--purge-backups", action="store_true", help="Also delete /root/backups during --uninstall")
    p.add_argument("--remove-swap", action="store_true", help="Also remove /swapfile during --uninstall")
    p.add_argument("--disable-ufw", action="store_true", help="Also disable UFW firewall during --uninstall")
    args = p.parse_args()

    if args.sync:
        with core.state_lock():
            cfg, users = core.load_config(), core.load_users()
            core.sync_xray(cfg, users, restart=True)
            core.save_json_atomic(core.USERS_FILE, users)
        print("Xray synced and restarted.")
    elif args.enforce:
        core.enforce_users(quiet=True)
    elif args.prune_expired:
        core.prune_expired()
    elif args.info:
        ui.print_server_info()
    elif args.ports:
        ui.print_ports_table()
    elif args.traffic:
        ui.print_live_traffic()
    elif args.set_port or args.udp53_redirect or args.v2ray_bind:
        updates = {}
        for item in (args.set_port or []):
            if "=" not in item:
                print(f"Invalid format '{item}'. Use TARGET=PORT.", file=sys.stderr)
                sys.exit(1)
            rk, rv = item.split("=", 1)
            k = core.PORT_ALIASES.get(rk.strip().lower())
            if not k:
                print(f"Unknown port target '{rk}'.", file=sys.stderr)
                sys.exit(1)
            updates[k] = rv.strip()
        redir = None if args.udp53_redirect is None else (args.udp53_redirect == "on")
        try:
            _, nc, _ = core.apply_port_changes(updates, udp53_redirect=redir, v2ray_bind=args.v2ray_bind)
            ui.print_ports_table(nc)
        except Exception as e:
            print(f"{RED}Error: {e}{RESET}", file=sys.stderr)
            sys.exit(1)
    elif args.tweak:
        prof, cnt = core.apply_tweak_profile(args.tweak, keep_mtu=args.keep_mtu)
        print(f"{GREEN}Applied '{prof['label']}' ({cnt} params, MTU={core.load_config()['dns_mtu']}).{RESET}")
        ui.print_boost_status()
    elif args.tweak_status:
        ui.print_boost_status()
    elif args.qx_info:
        cfg = core.load_config()
        print(f"NS Domain:   {cfg.get('ns_domain', '')}")
        print(f"Public Key:  {core.get_pubkey()}")
        print(f"QX Lock Key: {core.get_qxkey()}")
    elif args.rotate_qxkey:
        with core.state_lock():
            new_k = core.rotate_qxkey()
            core.update_dnstt_service(core.load_config(), restart=True)
        print(f"New QX Lock Key: {new_k}")
    elif args.auto_reboot:
        spec = args.auto_reboot.strip().lower()
        with core.state_lock():
            cfg = core.load_config()
            ar = cfg["auto_reboot"]
            ar["soft_only"] = bool(args.soft_reboot)
            if spec == "off":
                ar["enabled"] = False
            elif spec.startswith("daily:"):
                hh, mm = core.parse_hhmm(spec.split(":", 1)[1])
                ar.update({"enabled": True, "mode": "daily", "hour": hh, "minute": mm})
            elif spec.startswith("every:"):
                ih = int(spec.split(":", 1)[1].rstrip("h"))
                if ih not in core.VALID_INTERVAL_HOURS:
                    print(f"Hours must be one of {core.VALID_INTERVAL_HOURS}.", file=sys.stderr)
                    sys.exit(1)
                ar.update({"enabled": True, "mode": "interval", "interval_hours": ih})
            elif spec.startswith("weekly:"):
                parts = spec.split(":", 2)
                hh, mm = core.parse_hhmm(parts[2])
                ar.update({"enabled": True, "mode": "weekly", "weekday": int(parts[1]), "hour": hh, "minute": mm})
            else:
                print("Use: off, daily:04:00, every:12h, weekly:0:04:00", file=sys.stderr)
                sys.exit(1)
            core.write_autoreboot_cron(cfg)
            core.save_json_atomic(core.CONFIG_FILE, cfg, mode=0o644)
        print(f"Auto Reboot: {ui.format_autoreboot_summary(cfg)}")
    elif args.backup:
        print(f"Backup saved: {core.create_backup()}")
    elif args.restore:
        try:
            core.restore_backup(args.restore)
            print(f"{GREEN}Restored from: {args.restore}{RESET}")
        except Exception as e:
            print(f"{RED}Restore failed: {e}{RESET}", file=sys.stderr)
            sys.exit(1)
    elif args.create:
        try:
            uname = core.validate_username(args.create.strip())
        except ValueError as e:
            print(str(e), file=sys.stderr)
            sys.exit(1)
        if args.days < 0 or args.quota_gb < 0 or args.max_devices < 0:
            print("--days, --quota-gb, and --max-devices must be >= 0.", file=sys.stderr)
            sys.exit(1)
        with core.state_lock():
            cfg, users = core.load_config(), core.load_users()
            if any(u["username"].lower() == uname.lower() for u in users):
                print(f"User '{uname}' already exists.", file=sys.stderr)
                sys.exit(1)
            today = datetime.date.today()
            exp = "unlimited" if args.days == 0 else (today + datetime.timedelta(days=args.days)).isoformat()
            resolved_uid, uid_note = core.resolve_custom_uuid(args.uuid)
            if uid_note:
                print(f"{YELLOW}{uid_note}{RESET}")
            user = core.normalize_user({
                "username": uname, "uuid": resolved_uid, "protocol": args.protocol,
                "created": today.isoformat(), "expires": exp, "enabled": True,
                "quota_gb": args.quota_gb, "used_bytes": 0, "disable_reason": "",
                "max_devices": args.max_devices, "qx_key": core.generate_user_qx_key(),
            })
            users.append(user)
            core.sync_xray(cfg, users, restart=True)
            core.save_json_atomic(core.USERS_FILE, users)
        ui.print_user_config(cfg, user)
    elif args.delete:
        with core.state_lock():
            cfg, users = core.load_config(), core.load_users()
            rem = [u for u in users if u["username"].lower() != args.delete.lower()]
            if len(rem) == len(users):
                print(f"User '{args.delete}' not found.", file=sys.stderr)
                sys.exit(1)
            core.sync_xray(cfg, rem, restart=True)
            core.save_json_atomic(core.USERS_FILE, rem)
        print(f"Deleted user '{args.delete}'.")
    elif args.update:
        if not _run_inplace_update():
            sys.exit(1)
    elif args.uninstall:
        if args.yes:
            steps = core.uninstall_all(
                purge_backups=args.purge_backups,
                remove_swap=args.remove_swap,
                disable_ufw=args.disable_ufw,
            )
            for st in steps:
                print(f"  [OK] {st}")
            print("Uninstall complete.")
        else:
            action_uninstall()
    else:
        main_menu()

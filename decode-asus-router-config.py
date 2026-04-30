#!/usr/bin/env python3
"""
Decode ASUS router backup configuration files (.CFG) for models like RT-AC86U, RT-AX86U, etc.
Based on: https://github.com/VladDBA/Asus-Router-Config-Decoder
"""

import argparse
import os
import re


# Key patterns grouped by migration priority
SUMMARY_GROUPS = [
    ("priority1", [
        r'^http_username=',
        r'^http_passwd=',
        r'^secret_code=',
        r'^wan0_proto=',
        r'^wan_proto=',
        r'^wan0_pppoe_username=',
        r'^wan0_pppoe_passwd=',
        r'^wan_pppoe_username=',
        r'^wan_pppoe_passwd=',
        r'^wan0_ipaddr=',
        r'^wan_ipaddr=',
        r'^wan0_gateway=',
        r'^wan_gateway=',
        r'^wan0_dns=',
        r'^wan_dns=',
        r'^wan0_dnsenable_x=',
        r'^wan_dnsenable_x=',
        r'^wan0_pppoe_mru=',
        r'^wan0_pppoe_mtu=',
        r'^wan0_pppoe_idletime=',
        r'^wan_pppoe_mru=',
        r'^wan_pppoe_mtu=',
        r'^wan_pppoe_idletime=',
        r'^wans_dualwan=',
        r'^wans_mode=',
        r'^wans_lb_ratio=',
        r'^wan1_proto=',
        r'^wan1_ipaddr=',
        r'^wan1_pppoe_username=',
        r'^wan1_pppoe_passwd=',
        r'^wl0_ssid=',
        r'^wl0_wpa_psk=',
        r'^wl0_auth_mode_x=',
        r'^wl0_crypto=',
        r'^wl0_akm=',
        r'^wl0_channel=',
        r'^wl0_bw=',
        r'^wl0_nband=',
        r'^wl0_nmode_x=',
        r'^wl0_txpower=',
        r'^wl0_closed=',
        r'^wl0_bss_enabled=',
        r'^wl0_wps_mode=',
        r'^wl1_ssid=',
        r'^wl1_wpa_psk=',
        r'^wl1_auth_mode_x=',
        r'^wl1_crypto=',
        r'^wl1_akm=',
        r'^wl1_channel=',
        r'^wl1_bw=',
        r'^wl1_bw_cap=',
        r'^wl1_nband=',
        r'^wl1_nmode_x=',
        r'^wl1_txpower=',
        r'^wl1_closed=',
        r'^wl1_bss_enabled=',
        r'^wl1_wps_mode=',
        r'^smart_connect_x=',
        r'^vts_enable_x=',
        r'^vts_rulelist=',
        r'^vts_ftpport=',
        r'^dhcp_staticlist=',
        r'^wollist=',
    ]),
    ("priority2", [
        r'^lan_ipaddr=',
        r'^lan_netmask=',
        r'^lan_proto=',
        r'^lan_stp=',
        r'^local_domain=',
        r'^dhcp_enable_x=',
        r'^dhcp_start=',
        r'^dhcp_end=',
        r'^dhcp_lease=',
        r'^wl0\.1_ssid=',
        r'^wl0\.1_wpa_psk=',
        r'^wl0\.1_bss_enabled=',
        r'^wl0\.1_auth_mode_x=',
        r'^wl0\.2_ssid=',
        r'^wl0\.2_wpa_psk=',
        r'^wl0\.2_bss_enabled=',
        r'^wl0\.3_ssid=',
        r'^wl0\.3_wpa_psk=',
        r'^wl0\.3_bss_enabled=',
        r'^wl0\.4_ssid=',
        r'^wl0\.4_wpa_psk=',
        r'^wl0\.4_bss_enabled=',
        r'^wl1\.1_ssid=',
        r'^wl1\.1_wpa_psk=',
        r'^wl1\.1_bss_enabled=',
        r'^wl1\.1_auth_mode_x=',
        r'^wl1\.2_ssid=',
        r'^wl1\.2_wpa_psk=',
        r'^wl1\.2_bss_enabled=',
        r'^wl1\.3_ssid=',
        r'^wl1\.3_wpa_psk=',
        r'^wl1\.3_bss_enabled=',
        r'^ddns_enable_x=',
        r'^ddns_server_x=',
        r'^ddns_hostname_x=',
        r'^ddns_username_x=',
        r'^vpn_server_unit=',
        r'^vpn_serverx_eas=',
        r'^vpn_server_proto=',
        r'^vpn_server_if=',
        r'^vpn_server_local=',
        r'^vpn_server_remote=',
        r'^vpn_server_nm=',
        r'^vpn_server_sn=',
        r'^vpn_server_r1=',
        r'^vpn_server_r2=',
        r'^vpn_server_cipher=',
        r'^vpn_server_digest=',
        r'^vpn_server_comp=',
        r'^vpn_server_dhcp=',
        r'^vpn_server_nat6=',
        r'^vpn_server_port=',
        r'^vpn_client_unit=',
        r'^vpn_client_proto=',
        r'^vpn_client_port=',
        r'^vpn_client_if=',
        r'^vpn_client_local=',
        r'^vpn_client_remote=',
        r'^vpn_client_nm=',
        r'^vpn_client_nat=',
        r'^vpn_client_bridge=',
        r'^vpn_client_cipher=',
        r'^vpn_client_digest=',
        r'^vpn_client_firewall=',
        r'^pptpd_enable=',
        r'^pptpd_clients=',
        r'^pptpd_mppe=',
        r'^pptpd_mtu=',
        r'^pptpd_mru=',
        r'^ipsec_server_enable=',
        r'^ipsec_client_enable=',
        r'^vpnc_proto=',
        r'^enable_samba=',
        r'^st_samba_mode=',
        r'^st_samba_workgroup=',
        r'^smbd_user=',
        r'^smbd_enable=',
        r'^enable_ftp=',
        r'^st_ftp_mode=',
        r'^ftp_ports=',
        r'^ftp_tls=',
        r'^enable_webdav=',
        r'^webdav_http_port=',
        r'^webdav_https_port=',
        r'^dms_enable=',
        r'^misc_http_x=',
        r'^misc_httpport_x=',
        r'^misc_httpsport_x=',
        r'^sshd_enable=',
        r'^sshd_pass=',
        r'^telnetd_enable=',
        r'^upnp_enable=',
        r'^upnp_ifname=',
        r'^upnp_mnp=',
        r'^upnp_secure=',
        r'^upnp_clean=',
        r'^upnp_clean_interval=',
    ]),
    ("priority3", [
        r'^qos_enable=',
        r'^qos_type=',
        r'^qos_default=',
        r'^qos_method=',
        r'^qos_orules=',
        r'^qos_ibw=',
        r'^qos_obw=',
        r'^qos_irates=',
        r'^dnsfilter_enable_x=',
        r'^dnsfilter_mode=',
        r'^dnsfilter_custom1=',
        r'^dnsfilter_custom2=',
        r'^dnsfilter_custom3=',
        r'^dnspriv_enable=',
        r'^ipv6_service=',
        r'^ipv6_dnsenable=',
        r'^ntp_server0=',
        r'^ntp_server1=',
        r'^time_zone=',
        r'^time_zone_dst=',
        r'^reboot_schedule=',
        r'^reboot_schedule_enable=',
        r'^dmz_ip=',
        r'^fw_enable_x=',
        r'^fw_dos_x=',
        r'^fw_lw_enable_x=',
        r'^fw_pt_h323=',
        r'^fw_pt_ipsec=',
        r'^fw_pt_l2tp=',
        r'^fw_pt_pptp=',
        r'^fw_pt_rtsp=',
        r'^fw_pt_sip=',
        r'^sw_mode=',
        r'^re_mode=',
        r'^amas_ethernet=',
        r'^amas_eth_bhmode=',
        r'^amas_wifi_bhmode=',
        r'^amas_costmode=',
    ]),
]


def decode_config(in_file, out_file=None, skip_header_check=False):
    with open(in_file, 'rb') as f:
        data = f.read()

    size = len(data)
    if size < 10:
        raise ValueError("File size is too small.")

    if not skip_header_check:
        if data[:4] != b'HDR2':
            raise ValueError("File header check failed. Expected HDR2.")

    # Bytes 4-6: data length as a 3-byte little-endian integer
    data_length = data[4] + (data[5] << 8) + (data[6] << 16)
    if data_length != size - 8:
        print("Warning: Data length check failed (expected %d, got %d)." % (data_length, size - 8))

    rand_val = data[7]
    decoded = bytearray()

    for i in range(8, size):
        current = data[i]
        if current > 252:
            if i > 8 and data[i - 1] != 0x00:
                decoded.append(0x00)
        else:
            b = 0xFF + rand_val - current
            if b > 255:
                b = 255
            decoded.append(b & 0xFF)

    # Replace null characters with newlines and convert to string
    text = ''.join('\n' if b == 0 else chr(b) for b in decoded)

    if out_file is None:
        base, _ = os.path.splitext(in_file)
        out_file = base + "_Decoded.txt"

    with open(out_file, 'w', encoding='ascii', newline='') as f:
        f.write(text)

    print("Decoded configuration file saved to: %s" % out_file)
    return out_file, text


def extract_credentials(decoded_file, lines=None):
    """Extract common credentials from decoded config."""
    if lines is None:
        with open(decoded_file, 'r', encoding='ascii', errors='ignore') as f:
            lines = f.readlines()

    patterns = [
        re.compile(r'^http_username=.+'),
        re.compile(r'^http_passwd=.+'),
        re.compile(r'^pppoe_username=.+'),
        re.compile(r'^pppoe_passwd=.+'),
        re.compile(r'^wl[^_]+_ssid=.+'),
        re.compile(r'^wl[^_]+_wpa_psk=.+'),
    ]

    matches = []
    for line in lines:
        line = line.strip()
        for pat in patterns:
            if pat.match(line):
                matches.append(line)
                break

    if matches:
        base, _ = os.path.splitext(decoded_file)
        base = base.replace("_Decoded", "")
        cred_file = base + "_Credentials.txt"
        with open(cred_file, 'w', encoding='ascii', newline='') as f:
            for m in matches:
                f.write(m + '\n')
        print("Credentials saved to: %s" % cred_file)
    else:
        print("No common credentials found.")


def write_summary(decoded_file, lines):
    base, _ = os.path.splitext(decoded_file)
    base = base.replace("_Decoded", "")
    summary_file = base + "_Summary.txt"

    # Build lookup: key -> line
    key_to_line = {}
    for line in lines:
        line = line.strip()
        if '=' in line:
            key = line.split('=', 1)[0]
            key_to_line[key] = line

    with open(summary_file, 'w', encoding='ascii', newline='') as f:
        for group_name, patterns in SUMMARY_GROUPS:
            written_any = False
            compiled = [re.compile(p) for p in patterns]
            for key, line in key_to_line.items():
                for pat in compiled:
                    if pat.match(key + '='):
                        f.write(line + '\n')
                        written_any = True
                        break
            # Optionally add a blank line between groups; user said no comments,
            # but a blank line helps readability. Skip if unwanted.
            # if written_any:
            #     f.write('\n')

    print("Migration summary saved to: %s" % summary_file)


def main():
    parser = argparse.ArgumentParser(
        description='Decode ASUS router backup configuration files (.CFG)'
    )
    parser.add_argument('input', help='Input .CFG file')
    parser.add_argument('output', nargs='?', default=None, help='Output decoded text file (optional)')
    parser.add_argument('--skip-header-check', action='store_true',
                        help='Skip HDR2 header validation')
    parser.add_argument('-s', '--summary', action='store_true',
                        help='Also generate a migration summary file grouped by priority')
    args = parser.parse_args()

    decoded_file, text = decode_config(args.input, args.output, args.skip_header_check)
    lines = text.splitlines(keepends=True)
    extract_credentials(decoded_file, lines)

    if args.summary:
        write_summary(decoded_file, lines)


if __name__ == '__main__':
    main()

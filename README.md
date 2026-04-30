# ASUS Router Config Decoder

Decode and extract migration-ready configs from ASUS router backup `.CFG` files.

Supports:
- **DSL-AC52U** style `romfile.cfg` (older format)
- **RT-AC86U / RT-AX86U** style `Settings_*.CFG` (HDR2 format)

## Files

| File | Purpose |
|------|---------|
| `decode-asus-router-config.py` | Decodes RT-AC86U/AX86U `.CFG` files. Supports `--summary` for migration-ready output. |
| `asus-romfile-tools.py` | Encrypts/decrypts older DSL-AC52U `romfile.cfg` files. |

## Requirements

- Python 3

## Usage

### RT-AC86U / RT-AX86U (HDR2 format)

Decode only:
```bash
python decode-asus-router-config.py Settings_RT-AC86U.CFG
```

Outputs:
- `Settings_RT-AC86U_Decoded.txt` — full decoded config
- `Settings_RT-AC86U_Credentials.txt` — extracted passwords/SSIDs

Decode + migration summary:
```bash
python decode-asus-router-config.py Settings_RT-AC86U.CFG --summary
```

Additional output:
- `Settings_RT-AC86U_Summary.txt` — key configs grouped by priority (WAN, WiFi, port forwards, static DHCP, WOL, VPN, etc.)

Skip HDR2 header check (for similar formats):
```bash
python decode-asus-router-config.py backup.cfg --skip-header-check --summary
```

### DSL-AC52U (romfile.cfg format)

Decrypt:
```bash
python asus-romfile-tools.py decrypt romfile.cfg decrypted.cfg
```

Encrypt:
```bash
python asus-romfile-tools.py encrypt decrypted.cfg romfile.cfg --model DSL-AC52U
```

## Summary Output Order

When using `--summary`, configs are ordered by migration priority:

1. **Priority 1** — Admin credentials, WAN/PPPoE, WiFi, port forwards, static DHCP, WOL
2. **Priority 2** — LAN settings, guest networks, DDNS, VPN, USB sharing, remote access, UPnP
3. **Priority 3** — QoS, DNS filter, IPv6, firewall, system mode, AiMesh

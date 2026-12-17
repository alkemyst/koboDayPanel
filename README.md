# Kobo daily panel

A customizable home panel configuration for KOReader on Kobo e-readers.

## Overview

This package contains configuration and resources for setting up a personalized main page experience in KOReader.

## Installation

1. Install KOReader

2. to gain the access, first start the ssh with no password, then log in with ssh -P2222 root@yourdevice
then copy the ssh private key
```bash
cd /mnt/onboard/.adds/koreader/settings/SSH/dropbear_ed25519_host_key
cat >> authorized_keys
```
then paste your public key.

3. Create the `setup.sh` script
```bash
cp setup_example.sh setup.sh
```

4. Edit the `setup.sh` script to match your system

5. install the correct version of `fbink`
```bash
install_fbink_system.sh
```

6. setup a cron job in your host system by calling `crontab -e` and adding a line similar to this
```crontab
* * * * * /yourInstallDirectory/minute_update.sh
```

7. setup python environment
```bash
sudo apt install python3.14-venv
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
```

## Usage

For the first use, or after a power-cycle, simply run
```bash
./koreader_kill.sh
./update_all.sh
```
To get the panel displayed on your kobo reader. Then you can rely on `minute_update.sh` called by the cron job to do the clock update every minute and full-panel update every hour.

## Requirements

- KOReader
- Kobo e-reader device


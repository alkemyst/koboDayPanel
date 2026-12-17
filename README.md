# Kobo daily panel

A customizable home panel configuration for KOReader on Kobo e-readers.

## Overview

This package contains configuration and resources for setting up a personalized main page experience in KOReader.

## Installation

1. Install KOReader

2. to gain the access, first start the ssh with no password, then log in with ssh -P2222 root@yourdevice
then copy the ssh public key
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

## Docker

As an alternative to steps 3, 4, 6 and 7, the panel can run in a container (no cron job needed).

1. Put your own settings (Kobo address, API key, coordinates, time zone, calendars) in `.env`:
```bash
cp .env.example .env
```

2. Choose the display options (header formats, language, calendar style) in `docker-compose.yaml`.

3. Create a dedicated key, then append `ssh/kobo_key.pub` to `authorized_keys` on the Kobo:
```bash
mkdir -p ssh
ssh-keygen -t ed25519 -N "" -f ssh/kobo_key
ssh-keyscan -p 2222 yourdevice > ssh/known_hosts
```

4. Start it:
```bash
docker compose up -d --build
```

After a power-cycle of the Kobo:
```bash
docker compose exec kobopanel ./koreader_kill.sh
docker compose exec kobopanel ./update_all.sh
```

## Header format

`PANEL_TOPLEFT_FORMAT` and `PANEL_TOPRIGHT_FORMAT` are `strftime` strings; both are refreshed every minute. `PANEL_LOCALE` sets the language of weekday and month names.

| Format | `it_IT` | `en_GB` |
|---|---|---|
| `%d.%m.%Y` | 07.01.2027 | 07.01.2027 |
| `%a %d %b` | gio 07 gen | Thu 07 Jan |
| `%^a %-d %^b` | GIO 7 GEN | THU 7 JAN |
| `%A` | giovedì | Thursday |

If the two texts do not fit side by side, the font is reduced.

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


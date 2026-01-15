# Kobo KOReader Main Page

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
3. Done!

I will need a bit of work to make it customizable to different addresses and directories.

## Usage

Simply run
```bash
./go.sh
```
To get the panel displayed on your kobo reader

## Requirements

- KOReader
- Kobo e-reader device


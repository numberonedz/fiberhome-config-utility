# Fiberhome Config Utility

A Python command-line utility for decrypting, encrypting, and processing (some) Fiberhome ONT configuration backups.

The utility supports configuration backup encryption/decryption and AES-based string encryption/decryption.

Tested with with Fiberhome HG6145F1 (firmware version RP4423) and SR1041F repeater available in Algeria. It may work for config files obtained from other models.

## Table of Contents

-   Installation
-   Usage
-   Configuration Encryption
-   Configuration Decryption
-   String Encryption and Decryption
-   License


## Installation

```
git clone https://github.com/numberonedz/fiberhome-config-utility.git
cd fiberhome-config-utility
pip install -r requirements.txt
python fh-config-utility.py
```

## Usage

General syntax:

```
python fh-config-utility.py [OPTION] [ARGUMENTS]
```

Available options:

`-d FILE`   Decrypt a configuration backup

`-e FILE [VOICE_FILE] [raw]`   Encrypt configuration files

`-ds STRING`   Decrypt an AES-encrypted string

`-es STRING`   Encrypt a string using AES

## Configuration Encryption

The encryption function accepts explicit file paths instead of a configuration directory.

### Supported input files

**Mandatory files:**
-   `usrconfig_conf` or `web_usrconfig_conf`

(NB: When using raw mode (no compression) you can supply any file name)

**Optional file:**

-   `voice_digitmap_conf`

### Encryption modes

The utility supports two encryption modes.

Default: TAR → GZIP → XOR

Raw: XOR only

### Important

When `voice_digitmap_conf` is supplied, TAR and GZIP compression are always enabled.

### Examples

**1. Encrypt configuration**

```
python fh-config-utility.py -e usrconfig_conf
```

Processing:

```
usrconfig_conf -> TAR Archive -> GZIP Compression -> XOR Transformation -> Encrypted Output
```



**2. Encrypt using raw mode**

```
python fh-config-utility.py -e usrconfig_conf raw
```

Processing:

```
usrconfig_conf -> XOR Transformation -> Encrypted Output
```


**4. Encrypt configuration with voice digit-map**

```
python fh-config-utility.py -e usrconfig_conf voice_digitmap_conf
```

TAR + GZIP + XOR are automatically enabled.

## Configuration Decryption

The utility supports two decryption modes and automatically detects the appropriate format.

### Supported formats

- XOR → GZIP decompression → TAR extraction

- XOR transformation only

### 1. Decrypt a configuration backup

```
python fh-config-utility.py -d usrconfig_conf
```

Example output (TAR + GZ + XOR):

```
[+] Decryption complete.
[+] Mode: TAR + GZ + XOR
[+] Extracted files to: usrconfig_conf_extracted
```

Example output 2 (XOR only):
```
[+] Decryption complete.
[+] Mode: XOR only
[+] Decrypted file: usrconfig_conf_decrypted
```

### Decryption workflow

```
Encrypted Configuration
          |
          v
    XOR Transformation
          |
          v
    Check GZIP Signature
          |
       /     \
      /       \
    Yes        No
     |          |
     v          v
 GZIP Data    Raw Data
     |          |
     v          v
 Decompress   Save File
     |
     v
  TAR Archive
     |
     v
 Extract Files
```


## String Encryption and Decryption

The utility also supports AES-ECB encryption/decryption.
(no IV and zero-byte padding)

### Encrypt a string

```
python fh-config-utility.py -es "example string"
```

### Decrypt a string

```
python fh-config-utility.py -ds "ENCRYPTED_STRING"
```

## License

This project is distributed under the MIT License.

See LICENSE for details.

----------

**Disclaimer:** 
This project is provided for educational and learning purposes only.

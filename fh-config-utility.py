#!/usr/bin/env python3

#Fiberhome configuration file tool
#
#Tested with HG6145F1 ONT Firmware RP4423 and SR1041F repeater
#By Adel/NumberOneDZ   |   
#
#Telegram/Github: @numberonedz
#
#Input file(s) are not checked if valid before encryption/decryption

import argparse
import os
import sys
import gzip
import tarfile
import io
import random
import binascii
from Crypto.Cipher import AES

key: int = 0x2537
aeskeys = [b'ABCDEFGHIJKLMNOP']

def xor_transform(data: bytes, key: int) -> bytes:
    size = len(data)
    out = bytearray(size)
    
    size_div_key = size // key
    
    for i, b in enumerate(data):
        transform_val = (size + key + i) - size_div_key
        out[i] = b ^ (transform_val & 0xFF)
        
    return bytes(out)


def is_tar(data: bytes) -> bool:
    return len(data) > 262 and data[257:262] == b"ustar"


def extract_tar(data: bytes, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:*") as tar:
        # Check if the 'filter' parameter is supported (Python 3.12+)
        if hasattr(tarfile, 'data_filter'):
            tar.extractall(out_dir, filter='data')
        else:
            # Fallback for Python < 3.12
            tar.extractall(out_dir)


def fh_config_decrypt(src_path: str, out_path: str):
    with open(src_path, "rb") as f:
        encrypted = f.read()

    # XOR decrypt
    data = xor_transform(encrypted, key)

    # Decompress (if present)
    if data.startswith(b"\x1F\x8B"):
        data=gzip.decompress(data)
        mode = "TAR + GZ + XOR"
    
        if is_tar(data):
            extract_dir = out_path + "_extracted"
            extract_tar(data, extract_dir)
            print(f"\n[+] Archive extracted to: {os.path.abspath(extract_dir)}")
            print(f"\n[+] Mode: TAR/GZ + XOR")
    else:
        out_path = out_path + "_decrypted"
        with open(out_path, "wb") as f:
            f.write(data)
        print(f"\n[+] Output written to: {os.path.abspath(out_path)}")
        print(f"\n[+] Mode: XOR only")
        

def fh_config_encrypt(
    mandatory_file_path: str,
    optional_file_path: str = None,
    compression: str = "default"
):
    # Validate mandatory file
    if not os.path.isfile(mandatory_file_path):
        print(f"[ERROR] Mandatory file not found: {mandatory_file_path}")
        sys.exit(1)

    mandatory_filename = os.path.basename(mandatory_file_path)

    # Validate optional file if provided
    if optional_file_path is not None:
        if not os.path.isfile(optional_file_path):
            print(f"[ERROR] Optional file not found: {optional_file_path}")
            sys.exit(1)

        if os.path.basename(optional_file_path) != "voice_digitmap_conf":
            print("[ERROR] Optional file must be voice_digitmap_conf")
            sys.exit(1)

    # Optional file always requires TAR + GZIP compression.
    # Otherwise, compression depends on the compression parameter.
    use_compression = (
        optional_file_path is not None or compression.lower() != "raw"
    )

    if use_compression:
        if mandatory_filename not in ("usrconfig_conf", "web_usrconfig_conf"):
            print("[ERROR] When using compression, mandatory file must be usrconfig_conf or web_usrconfig_conf")
            sys.exit(1)
			
        buffer = io.BytesIO()

        with tarfile.open(fileobj=buffer, mode="w") as tar:
            tar.add(
                mandatory_file_path,
                arcname=mandatory_filename
            )

            if optional_file_path is not None:
                tar.add(
                    optional_file_path,
                    arcname="voice_digitmap_conf"
                )

        data = gzip.compress(buffer.getvalue())

    else:
        with open(mandatory_file_path, "rb") as f:
            data = f.read()

    encrypted_data = xor_transform(data, key)
    random_id = random.randint(10000, 99999)
    filename = f"{mandatory_filename}-{random_id}"

    script_dir = os.path.dirname(os.path.abspath(__file__))
    out_path = os.path.join(script_dir, filename)

    with open(out_path, "wb") as f:
        f.write(encrypted_data)

    print("[+] Encryption complete.")
    print(f"[+] Mandatory file: {mandatory_filename}")
    print(f"[+] Optional file: {optional_file_path or 'None'}")
    print(f"[+] Mode: {'TAR + GZIP + XOR' if use_compression else 'XOR only'}")
    print(f"[+] Output: {out_path}")
        

def fh_encrypt_string(plaintext: str) -> list[tuple[str, bytes]]:
    block_size = AES.block_size
    data = plaintext.encode("utf-8")

    padding = block_size - (len(data) % block_size)
    if padding != block_size:
        data += b"\x00" * padding

    results = []

    for key in aeskeys:
        cipher = AES.new(key, AES.MODE_ECB)
        ciphertext = cipher.encrypt(data)

        encoded = binascii.hexlify(ciphertext).decode().upper()

        results.append((encoded, key))

    return results


def fh_decrypt_string(cipher_hex: str) -> tuple[str, str]:
    try:
        ciphertext = bytes.fromhex(cipher_hex)
    except ValueError as e:
        print(f"Invalid input: {e}")
        sys.exit(1)

    for key in aeskeys:
        cipher = AES.new(key, AES.MODE_ECB)

        try:
            plaintext = cipher.decrypt(ciphertext)
            decoded = plaintext.rstrip(b"\x00").decode("UTF-8")
            return decoded, key.decode("UTF-8")
            
        except (ValueError, UnicodeDecodeError):
            continue

    print("UTF-8 decode failed with all AES ECB keys.")
    sys.exit(1)
    
def handle_d(file_path):
    if not os.path.isfile(file_path):
        print(f"[ERROR] File not found: {file_path}")
        sys.exit(1)

    fh_config_decrypt(os.path.abspath(file_path), os.path.basename(file_path))


def handle_e(mandatory_file, optional_file=None, compression="default"):
    fh_config_encrypt(
        mandatory_file_path=mandatory_file,
        optional_file_path=optional_file,
        compression=compression
    )
        
    
def main():
    print("Fiberhome Config Utility by Adel/NumberOneDZ\n")
    
    parser = argparse.ArgumentParser()
    
    group = parser.add_mutually_exclusive_group()

    group.add_argument("-d", metavar="FILE", help="Config file to decrypt")
    group.add_argument("-e", nargs="+", metavar="FILE", help="Encrypt configuration: -e MANDATORY_FILE [VOICE_FILE] [raw]")
    group.add_argument("-ds", metavar="STRING", help="String decryption")
    group.add_argument("-es", metavar="STRING", help="String encryption")

    # print help if no arguments were passed
    if len(sys.argv) == 1:
        print("This tool allows you to decrypt and re-encrypt configuration files downloaded from the ONT's web interface.\n")
        parser.print_help(sys.stderr)
        sys.exit(1)

    args = parser.parse_args()

    if args.d:
        handle_d(args.d)
    elif args.e:
        mandatory_file = args.e[0]
        optional_file = None
        compression = "default"

        remaining_args = args.e[1:]

        for arg in remaining_args:
            if arg.lower() == "raw":
                compression = "raw"
            elif optional_file is None:
                optional_file = arg
            else:
                parser.error("Too many encryption arguments")

        handle_e(mandatory_file, optional_file, compression)
    elif args.ds:
        encrypted,used_key =fh_decrypt_string(args.ds)
        print(f"Decrypted value: {encrypted}")
        #print(f"Used key: {used_key}")
    elif args.es:
        encrypted = fh_encrypt_string(args.es)

        for encoded_string, used_key in encrypted:
           print("Encrypted:", encoded_string)
           #print("Used key:", used_key.decode('UTF-8'))
           print("-" * 20)

if __name__ == "__main__":
    main()

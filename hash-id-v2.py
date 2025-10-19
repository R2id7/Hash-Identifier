#!/usr/bin/env python3
# encoding: utf-8
#
# ########################################################################
# # Hash Identifier - Rewritten & Enhanced
# # This version was refactored, enhanced, and updated by R2id7 using Zion3R code


import re
import argparse
import sys
from textwrap import dedent


# Using a class to add some color to the terminal output for better readability
class Colors:
    """ANSI color codes for terminal output."""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


VERSION = 2.0

LOGO = f'''{Colors.OKGREEN}
    #########################################################################
    #      __  __                      __          ______   _____            #
    #     /\\ \\/\\ \\                    /\\ \\        /\\__  _\\ /\\  _ `\\          #
    #     \\ \\ \\_\\ \\     __      ____ \\ \\ \\___    \\/_/\\ \\/ \\ \\ \\/\\ \\         #
    #      \\ \\  _  \\  /'__`\\   / ,__\\ \\ \\  _ `\\      \\ \\ \\  \\ \\ \\ \\ \\        #
    #       \\ \\ \\ \\ \\/\\ \\_\\ \\_/\\__, `\\ \\ \\ \\ \\ \\      \\_\\ \\__ \\ \\ \\_\\ \\       #
    #        \\ \\_\\ \\_\\ \\___ \\_\\/\\____/  \\ \\_\\ \\_\\     /\\_____\\ \\ \\____/       #
    #         \\/_/\\/_/\\/__/\\/_/\\/___/    \\/_/\\/_/     \\/_____/  \\/___/ v{VERSION:.1f}  #
    #                                                             By @R2id7 #
    #                                                   #
    #########################################################################
{Colors.ENDC}'''


HASH_DEFINITIONS = [
    # --- Hashes by Length ---
    {'name': 'MD5', 'regex': r'^[a-f0-9]{32}$', 'notes': 'Also matches MD4, NTLM, etc.'},
    {'name': 'SHA-1', 'regex': r'^[a-f0-9]{40}$'},
    {'name': 'SHA-224', 'regex': r'^[a-f0-9]{56}$'},
    {'name': 'SHA-256 / BLAKE2s / SHA3-256', 'regex': r'^[a-f0-9]{64}$'},
    {'name': 'SHA-384 / SHA3-384', 'regex': r'^[a-f0-9]{96}$'},
    {'name': 'SHA-512 / Whirlpool / BLAKE2b / SHA3-512', 'regex': r'^[a-f0-9]{128}$'},

    # --- Modern Password Hashing Schemes (High Priority) ---
    {'name': 'bcrypt', 'regex': r'^\$2[aby]\$\d{2}\$[./A-Za-z0-9]{53}$'},
    {'name': 'Argon2', 'regex': r'^\$argon2(id?|d)\$v=\d+\$m=\d+,t=\d+,p=\d+\$[./A-Za-z0-9+/=]+\$[./A-Za-z0-9+/=]+$'},
    {'name': 'scrypt', 'regex': r'^scrypt:\d+:\d+:\d+:[A-Za-z0-9+/=]+:[A-Za-z0-9+/=]+$'},
    {'name': 'PBKDF2-HMAC-SHA256', 'regex': r'^pcks5:sha256:\d+:[A-Za-z0-9+/=]+:[A-Za-z0-9+/=]+$'},

    # --- Unix & Linux Formats ---
    {'name': 'MD5-Crypt (Unix)', 'regex': r'^\$1\$[a-zA-Z0-9./]{1,8}\$[a-zA-Z0-9./]{22}$'},
    {'name': 'SHA-256-Crypt (Unix)', 'regex': r'^\$5\$[a-zA-Z0-9./]{8,16}\$[a-zA-Z0-9./]{43}$'},
    {'name': 'SHA-512-Crypt (Unix)', 'regex': r'^\$6\$[a-zA-Z0-9./]{8,16}\$[a-zA-Z0-9./]{86}$'},
    {'name': 'DES(Unix)', 'regex': r'^[a-zA-Z0-9./]{13}$'},
    {'name': 'MD5(APR)', 'regex': r'^\$apr1\$[a-zA-Z0-9./]{8}\$[a-zA-Z0-9./]{22}$'},

    # --- Application Specific Formats ---
    {'name': 'MD5(phpBB3)', 'regex': r'^\$H\$9[a-zA-Z0-9./]{30}$'},
    {'name': 'MD5(Wordpress)', 'regex': r'^\$P\$B[a-zA-Z0-9./]{30}$'},
    {'name': 'SHA-1(Django)', 'regex': r'^sha1\$[a-zA-Z0-9]+\$[a-f0-9]{40}$'},
    {'name': 'SHA-256(Django)', 'regex': r'^sha256\$[a-zA-Z0-9]+\$[a-f0-9]{64}$'},
    {'name': 'MySQL (old)', 'regex': r'^[a-f0-9]{16}$'},
    {'name': 'MySQL5 / SHA-1(SHA-1(pass))', 'regex': r'^\*[a-f0-9]{40}$'},

    # --- Hashes with specific formats ---
    {'name': 'NTLM', 'regex': r'^[A-F0-9]{32}$', 'notes': 'Identical format to MD5, but often uppercase.'},
    {'name': 'LM:NTLM', 'regex': r'^[a-f0-9]{32}:[a-f0-9]{32}$', 'notes': 'Common in SAM files.'},
    {'name': 'MD5(Joomla)', 'regex': r'^[a-f0-9]{32}:[a-zA-Z0-9]+$'},

    # --- Checksums ---
    {'name': 'CRC32', 'regex': r'^[a-f0-9]{8}$'},
    {'name': 'Adler-32', 'regex': r'^[a-f0-9]{8}$'},
]


def identify_hash(hash_string: str) -> list:
    """
    Identifies possible hash algorithms for the given string.

    Args:
        hash_string: The hash string to analyze.

    Returns:
        A list of dictionaries, where each dictionary represents a potential match.
    """
    matches = []
    for definition in HASH_DEFINITIONS:

        if re.fullmatch(definition['regex'], hash_string, re.IGNORECASE):
            matches.append(definition)
    return matches


def main():
    """Main function to run the hash identifier."""
    print(LOGO)

    parser = argparse.ArgumentParser(
        description="A powerful hash identification tool.",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog=dedent(f"""
        Example usage:
          {sys.argv[0]} "5f4dcc3b5aa765d61d8327deb882cf99"
          {sys.argv[0]} '$2y$12$D4G5f18o7aTMfLh4S5SAdeAXs2zGndV7d22iY2FztDLp2eOa6tS.a'
        """)
    )
    parser.add_argument("hash", nargs='?', help="The hash string to identify.")
    args = parser.parse_args()

    if args.hash:
        run_identifier(args.hash)
    else:
        # Interactive mode if no hash is provided as an argument
        try:
            while True:
                print("-" * 73)
                try:
                    hash_input = input(f" {Colors.BOLD}Enter Hash (or Ctrl+C to exit):{Colors.ENDC} ").strip()
                    if hash_input:
                        run_identifier(hash_input)
                except (EOFError, KeyboardInterrupt):
                    print(f"\n\n{Colors.WARNING}Exiting gracefully. Goodbye!{Colors.ENDC}\n")
                    break
        except Exception as e:
            print(f"{Colors.FAIL}An unexpected error occurred: {e}{Colors.ENDC}")


def run_identifier(hash_string: str):
    """Takes a hash string, identifies it, and prints the results."""
    print(f"\n{Colors.OKCYAN}Analyzing hash:{Colors.ENDC} {hash_string}")

    results = identify_hash(hash_string)

    if not results:
        print(f"{Colors.FAIL}[-] No potential hash type found.{Colors.ENDC}")
        print(f"{Colors.WARNING}    Please check the hash for typos or unsupported formats.{Colors.ENDC}")
    else:
        print(f"{Colors.OKGREEN}[+] Found {len(results)} potential match(es):{Colors.ENDC}")
        for result in results:
            name = result.get('name', 'N/A')
            notes = result.get('notes')

            print(f"  - {Colors.BOLD}{name}{Colors.ENDC}")
            if notes:
                print(f"    {Colors.OKBLUE}Note:{Colors.ENDC} {notes}")
    print()


if __name__ == "__main__":
    main()
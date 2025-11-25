import os
import subprocess
from pathlib import Path

INPUT_DIR = "/home/pfs_cobranca_motor/get-bucket-s3/downloads"
OUTPUT_BASE = "/home/pfs_cobranca_motor/get-bucket-s3/decrypted"
PRIVATE_KEY_PATH = "/home/pfs_cobranca_motor/get-bucket-s3/.ssh/pgp-pfs_cobranca_motor.key"
PASSPHRASE = None

def decrypt_file(input_path, output_path):
    cmd = ["gpg", "--batch", "--yes", "--decrypt", "--output", str(output_path), str(input_path)]
    if PASSPHRASE:
        cmd.insert(1, "--passphrase")
        cmd.insert(2, PASSPHRASE)
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result

def import_private_key():
    if os.path.exists(PRIVATE_KEY_PATH):
        subprocess.run(["gpg", "--import", PRIVATE_KEY_PATH], check=True)
        print("Chave privada importada.")

def main():
    print("Importando chave privada...")
    import_private_key()

    print("Iniciando descriptografia...")
    for root, _, files in os.walk(INPUT_DIR):
        pgp_files = [f for f in files if f.endswith(".pgp") or f.endswith(".gpg")]
        if not pgp_files:
            continue

        relative_dir = Path(root).relative_to(INPUT_DIR)
        output_dir = Path(OUTPUT_BASE) / relative_dir
        output_dir.mkdir(parents=True, exist_ok=True)

        for file in pgp_files:
            input_path = Path(root) / file
            output_path = output_dir / file.replace(".pgp", "").replace(".gpg", "")
            print(f"Descriptografando {input_path}")
            result = decrypt_file(input_path, output_path)
            if result.returncode == 0:
                print(f"✓ {file} → {output_path}")
            else:
                print(f"✗ Erro em {file}: {result.stderr.strip()}")

if __name__ == "__main__":
    main()

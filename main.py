import os
import argparse
import paramiko

def transfer_files(env: str, direction: str):
    # Mapas de ambiente e diretório
    hosts = {
        "cqa": "sftp-us2.ficoccs-cqa.net",
        "prod": "sftp-br22.ficoccs-prod.net",
    }

    base_dirs = {
        "cqa": "/ficoccs-sftp-cqa-us-east-1/sftp",
        "prod": "/ficoccs-sftp-prod-sa-east-1/sftp",
    }

    sub_dirs = {
        "to": "mft/pefisaBRCOL/to_ficoccs",
        "from": "pefisa/pefisaBRCOL/from_ficoccs",
        "kill": "pefisa/pefisaBRCOL/kill_ficoccs",
    }

    sftp_host = hosts[env]
    sftp_port = 22
    sftp_username = "pefisa"
    private_key_path = "/home/pfs_cobranca_motor/.ssh/id_rsa"

    sftp_directory = f"{base_dirs[env]}/{sub_dirs[direction]}"
    local_directory = f"/home/pfs_cobranca_motor/get-bucket-s3/downloads/{env}_{direction}"

    print(f"Iniciando transferência do ambiente {env}, diretório {direction}")
    key = paramiko.RSAKey.from_private_key_file(private_key_path)
    transport = paramiko.Transport((sftp_host, sftp_port))

    try:
        transport.connect(username=sftp_username, pkey=key)
        sftp = paramiko.SFTPClient.from_transport(transport)
        print(f"Conectado a {sftp_host}")

        sftp.chdir(sftp_directory)
        files = sftp.listdir()

        os.makedirs(local_directory, exist_ok=True)

        for file in files:
            local_file_path = os.path.join(local_directory, file)
            sftp.get(file, local_file_path)
            print(f"Baixado {file} → {local_file_path}")

    except Exception as e:
        print(f"Erro ao transferir arquivos: {e}")

    finally:
        try:
            sftp.close()
        except:
            pass
        transport.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Transferência SFTP automatizada FICO.")
    parser.add_argument("--env", choices=["cqa", "prod"], required=True, help="Ambiente de destino (cqa ou prod)")
    parser.add_argument("--direction", choices=["to", "from", "kill"], required=True, help="Diretório de transferência")

    args = parser.parse_args()
    transfer_files(args.env, args.direction)

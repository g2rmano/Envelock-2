import clr
import re
clr.AddReference('System.Security')
from System.Security.Cryptography.X509Certificates import X509Store, X509Certificate2, StoreName, StoreLocation, OpenFlags, X509KeyStorageFlags

from api_connect import download_certificate, require_group
from auxiliary import base64_converter, cert_password



@require_group("comum_cs2")
def install_certificate(cert_id):
    try:
        cert_data_b64 = download_certificate(cert_id)
        cert_data = base64_converter(cert_data_b64, "out")
        password = cert_password(cert_data_b64)
        cert = X509Certificate2(cert_data, password, X509KeyStorageFlags.PersistKeySet | X509KeyStorageFlags.Exportable)

        # Extract CPF/CNPJ from certificate CN field
        subject = cert.Subject
        match = re.search(r'CN=.*?:(\d{11,14})', subject)
        if match:
            number = match.group(1)
            if len(number) == 11:
                print(f"📋 CPF: {number}")
            elif len(number) == 14:
                print(f"📋 CNPJ: {number}")

        store = X509Store(StoreName.My, StoreLocation.CurrentUser)
        store.Open(OpenFlags.ReadWrite)
        store.Add(cert)
        store.Close()

        print(f"✅ Certificado {cert_id} instalado com sucesso.")
    except Exception as e:
        print(f"⚠️ Erro ao instalar certificado {cert_id}: {e}")


if __name__ == "__main__":
    install_certificate("20")
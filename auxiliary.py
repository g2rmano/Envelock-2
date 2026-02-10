import base64
import json

def base64_converter(data,in_or_out):
    base64_data = json.loads(data)["pfx_base64"]
    if in_or_out == "in":
        return base64.b64encode(base64_data).decode('utf-8')
    elif in_or_out == "out":
        return base64.b64decode(base64_data)
    else:
        raise ValueError("Invalid option for in_or_out. Use 'in' or 'out'.")
    
def cert_password(data):
    return json.loads(data)["senha_pfx"]

def cert_name(data):
    return json.loads(data)["nome_certificado"]
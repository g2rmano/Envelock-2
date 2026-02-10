import requests
import urllib3
import os
from dotenv import load_dotenv
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


load_dotenv()
URL_API = os.getenv("URL_API")
user = os.getenv("USER_TEST")
password = os.getenv("USER_TEST_PASSWORD")
current_token = refresh_token = groups = None



def authenticate(username=None, pwd=None):
    global current_token, refresh_token, groups

    try:
        response = requests.post(
            f"{URL_API}/auth/login",
            data={"username": username, "password": pwd},
            verify=False,
            timeout=10,
        )
        response.raise_for_status()

        data = response.json()

        current_token = data["access_token"]
        refresh_token = data["refresh_token"]
        groups = data.get("groups", [])

    except requests.exceptions.HTTPError as e:
        print("⚠️ Falha na autenticação:", e, "| status:", getattr(e.response, "status_code", None))
        raise


def renew_token():
    """Renews the token using the refresh_token."""
    global current_token, refresh_token, groups
    
    try:
        response = requests.post(
            f"{URL_API}/auth/refresh",
            json={"refresh_token": refresh_token},
            verify=False
        )
        data = response.json()
        
        current_token = data["access_token"]
        refresh_token = data["refresh_token"]
        groups = data.get("groups", [])
        
        print("🔄 Token renewed")
    except:
        print("⚠️ Failed to renew, logging in again...")
        authenticate(user, password)


def require_authentication(func):
    def wrapper(*args, **kwargs):
        global current_token
        if current_token is None:
            authenticate(user, password)
        try:
            result = func(*args, **kwargs)
            return result
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 401 or e.response.status_code == 403:
                renew_token()
                result = func(*args, **kwargs)
                return result
            else:
                raise
        except Exception:
            raise
    return wrapper


def require_group(group_name):
    def decorator(func):
        def wrapper(*args, **kwargs):
            global current_token, groups
            if current_token is None:
                authenticate(user, password)
            if group_name not in groups:
                raise PermissionError(f"❌ Access denied. Required group: '{group_name}'")
            try:
                return func(*args, **kwargs)
            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 401 or e.response.status_code == 403:
                    renew_token()
                    if group_name not in groups:
                        raise PermissionError(f"❌ Access denied. Required group: '{group_name}'")
                    return func(*args, **kwargs)
                else:
                    raise
        return wrapper
    return decorator


@require_authentication
def list_certificates():
    global current_token
    try:
        response = requests.get(
            f"{URL_API}/certificados",
            headers={"Authorization": f"Bearer {current_token}"},
            #params={"limit": 10},
            verify=False
        )
    except requests.exceptions.HTTPError as e:
        print("⚠️ Error listing certificates:", e)
        raise
    print("✅ Certificates listed successfully")
    return response.json()


@require_authentication
def download_certificate(cert_id):
    global current_token
    try:
        response = requests.get(
            f"{URL_API}/certificados/{cert_id}/pfx",
            headers={"Authorization": f"Bearer {current_token}"},
            verify=False
        )
    except requests.exceptions.HTTPError as e:
        print("⚠️ Error downloading certificate:", e)
        raise

    return response.content








import time
import requests
from requests.exceptions import RequestException


class TokenManager:
    AUTH_SERVICE_URL = "http://apitoken:5000/token"
    TOKEN = None
    TOKEN_EXPIRATION = 0

    @staticmethod
    def get_token():
        """Retorna o token atual ou renova-o se necessário."""
        current_time = time.time()

        if current_time < TokenManager.TOKEN_EXPIRATION:
            return TokenManager.TOKEN

        try:
            response = requests.get(TokenManager.AUTH_SERVICE_URL)
            response.raise_for_status()
            data = response.json()

            TokenManager.TOKEN = list(data.keys())[0]
            TokenManager.TOKEN_EXPIRATION = time.mktime(
                time.strptime(data[TokenManager.TOKEN], "%a, %d %b %Y %H:%M:%S %Z")
            )
            return TokenManager.TOKEN
        except RequestException as e:
            raise Exception(f"Failed to fetch token: {e}")


class HttpClient:
    def _get_headers(self):
        """Gera cabeçalhos com o token."""
        token = TokenManager.get_token()
        return {"X-MS-CODE": token}

    def get(self, url, params=None):
        """Faz uma requisição GET com o token."""
        headers = self._get_headers()
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        return response.json()

    def post(self, endpoint, data=None, json=None):
        """Faz uma requisição POST com o token."""
        url = f"{self.base_url}{endpoint}"
        headers = self._get_headers()
        response = requests.post(url, headers=headers, data=data, json=json)
        response.raise_for_status()
        return response.json()

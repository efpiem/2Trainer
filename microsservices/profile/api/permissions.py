from rest_framework.permissions import BasePermission
from rest_framework.exceptions import AuthenticationFailed
import requests


class IsFromMicrosservice(BasePermission):
    """
    Permissão personalizada para verificar se a requisição é de um microsserviço confiável.
    """

    AUTH_SERVICE_URL = "http://apitoken:5000/token/"

    def validate_token(self, token):
        """
        Envia o token para o serviço de validação e verifica sua validade.
        """
        # Faz a requisição para validar o token
        response = requests.post(f"{self.AUTH_SERVICE_URL}{token}")
        if response.status_code == 200:
            return True

        return False

    def has_permission(self, request, view):
        """
        Valida a permissão baseada no cabeçalho Authorization.
        """
        # Obtém o cabeçalho Authorization
        auth_header = request.headers.get("X-MS-CODE")

        if not auth_header:
            return False

        # Valida o token
        return self.validate_token(auth_header)


class AnyPermission(BasePermission):
    """
    Permissão que aceita múltiplas permissões e retorna True se qualquer uma delas for válida.
    """

    def __init__(self, *perms):
        self.perms = perms

    def has_permission(self, request, view):
        return any(perm().has_permission(request, view) for perm in self.perms)

    def has_object_permission(self, request, view, obj):
        return any(
            perm().has_object_permission(request, view, obj) for perm in self.perms
        )

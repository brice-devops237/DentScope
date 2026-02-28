"""
Rate limiting : limitation des requêtes par IP pour les endpoints sensibles.

Utilisé par les routes auth (login, bootstrap) pour limiter le brute-force et les abus.
Stockage en mémoire (single-instance). Pour plusieurs workers, utiliser Redis (ex. slowapi avec backend Redis).
"""

from slowapi import Limiter
from slowapi.util import get_remote_address

# Clé = IP du client (X-Forwarded-For pris en compte si derrière un reverse proxy).
# Les limites réelles sont appliquées sur les routes via @limiter.limit("5/minute").
limiter = Limiter(key_func=get_remote_address)

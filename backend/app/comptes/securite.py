"""Mots de passe (Argon2) et jetons de connexion (JWT signé HS256)."""
import time
from functools import cache

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from contracts.plateforme import JetonClaims, UtilisateurCourant

from app.config import settings
from app.errors import ErreurMetier

LONGUEUR_MIN_SECRET = 32

# Paramètres par défaut d'argon2-cffi. Les tests les remplacent par des valeurs légères.
_hasher = PasswordHasher()


def hacher(mot_de_passe: str) -> str:
    return _hasher.hash(mot_de_passe)


def verifier(mot_de_passe: str, hachage: str) -> bool:
    try:
        return _hasher.verify(hachage, mot_de_passe)
    except (VerificationError, InvalidHashError):
        return False


@cache
def _faux_hachage() -> str:
    return _hasher.hash("mot-de-passe-factice")


def verifier_factice(mot_de_passe: str) -> None:
    """Dépense le même temps de calcul qu'une vraie vérification (adresse e-mail inconnue), pour que
    la durée de la réponse ne révèle pas si un compte existe."""
    verifier(mot_de_passe, _faux_hachage())


def _secret() -> str:
    """Contrôlé à l'usage et non au démarrage : les routes de santé n'en ont pas besoin."""
    secret = settings.jwt_secret
    if len(secret) < LONGUEUR_MIN_SECRET:
        raise RuntimeError(
            f"JWT_SECRET absent ou trop court ({LONGUEUR_MIN_SECRET} caractères minimum) : "
            "voir .env.example"
        )
    return secret


def creer_jeton(utilisateur: UtilisateurCourant) -> tuple[str, int]:
    """Renvoie le jeton et sa durée de validité en secondes."""
    duree = settings.jwt_duree_heures * 3600
    maintenant = int(time.time())
    claims = JetonClaims(
        sub=utilisateur.id, role=utilisateur.role, specialite=utilisateur.specialite,
        iat=maintenant, exp=maintenant + duree,
    )
    donnees = claims.model_dump(mode="json", exclude_none=True)
    return jwt.encode(donnees, _secret(), algorithm="HS256"), duree


def lire_jeton(jeton: str) -> JetonClaims:
    try:
        donnees = jwt.decode(
            jeton, _secret(), algorithms=["HS256"], options={"require": ["exp", "iat", "sub"]}
        )
    except jwt.ExpiredSignatureError:
        raise ErreurMetier(401, "jeton_expire", "Votre session a expiré : reconnectez-vous.") from None
    except jwt.InvalidTokenError:
        raise ErreurMetier(401, "jeton_invalide", "Jeton de connexion invalide.") from None
    try:
        return JetonClaims(**donnees)
    except ValueError:
        raise ErreurMetier(401, "jeton_invalide", "Jeton de connexion invalide.") from None
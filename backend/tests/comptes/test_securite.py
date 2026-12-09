"""Mots de passe et jetons : aucune base nécessaire."""
import time

import jwt
import pytest
from contracts.plateforme import Role, Specialite
from contracts.stubs import utilisateur_factice

from app.comptes import securite
from app.config import settings
from app.errors import ErreurMetier


def _jeton_brut(secret=None, **claims):
    maintenant = int(time.time())
    donnees = {"sub": "U1", "role": "collaborateur", "iat": maintenant, "exp": maintenant + 600}
    donnees.update(claims)
    donnees = {cle: valeur for cle, valeur in donnees.items() if valeur is not None}
    return jwt.encode(donnees, secret or settings.jwt_secret, algorithm="HS256")


def test_hachage_argon2_et_verification():
    hachage = securite.hacher("mot de passe correct")
    assert hachage.startswith("$argon2id$")
    assert "mot de passe correct" not in hachage
    assert securite.verifier("mot de passe correct", hachage)
    assert not securite.verifier("autre mot de passe", hachage)


def test_deux_hachages_du_meme_mot_de_passe_different():
    assert securite.hacher("meme mot de passe") != securite.hacher("meme mot de passe")


def test_hachage_illisible_est_refuse_sans_erreur():
    assert securite.verifier("peu importe", "ceci-n-est-pas-un-hachage") is False


def test_jeton_aller_retour_conforme_au_contrat():
    utilisateur = utilisateur_factice(Role.EXPERT, Specialite.FISCALE)
    jeton, duree = securite.creer_jeton(utilisateur)
    claims = securite.lire_jeton(jeton)
    assert claims.sub == utilisateur.id
    assert claims.role is Role.EXPERT
    assert claims.specialite is Specialite.FISCALE
    assert claims.exp - claims.iat == duree == 8 * 3600


def test_jeton_sans_specialite_pour_un_employe():
    jeton, _ = securite.creer_jeton(utilisateur_factice(Role.COLLABORATEUR))
    assert "specialite" not in jwt.decode(jeton, options={"verify_signature": False})


def test_jeton_expire():
    maintenant = int(time.time())
    jeton = _jeton_brut(iat=maintenant - 7200, exp=maintenant - 3600)
    with pytest.raises(ErreurMetier) as erreur:
        securite.lire_jeton(jeton)
    assert erreur.value.code == "jeton_expire"


def test_jeton_signe_avec_un_autre_secret_est_refuse():
    with pytest.raises(ErreurMetier) as erreur:
        securite.lire_jeton(_jeton_brut(secret="un-autre-secret-0123456789-0123456789"))
    assert erreur.value.code == "jeton_invalide"


def test_jeton_sans_signature_est_refuse():
    maintenant = int(time.time())
    sans_signature = jwt.encode(
        {"sub": "U1", "role": "comite_risques", "iat": maintenant, "exp": maintenant + 600},
        None, algorithm="none",
    )
    with pytest.raises(ErreurMetier) as erreur:
        securite.lire_jeton(sans_signature)
    assert erreur.value.code == "jeton_invalide"


def test_jeton_sans_expiration_est_refuse():
    with pytest.raises(ErreurMetier) as erreur:
        securite.lire_jeton(_jeton_brut(exp=None))
    assert erreur.value.code == "jeton_invalide"


def test_jeton_avec_role_inconnu_est_refuse():
    with pytest.raises(ErreurMetier) as erreur:
        securite.lire_jeton(_jeton_brut(role="administrateur"))
    assert erreur.value.code == "jeton_invalide"


def test_texte_quelconque_n_est_pas_un_jeton():
    with pytest.raises(ErreurMetier) as erreur:
        securite.lire_jeton("pas.un.jeton")
    assert erreur.value.code == "jeton_invalide"


@pytest.mark.parametrize("secret", ["", "trop-court"])
def test_secret_absent_ou_trop_court(monkeypatch, secret):
    monkeypatch.setattr(settings, "jwt_secret", secret)
    with pytest.raises(RuntimeError, match="JWT_SECRET"):
        securite.creer_jeton(utilisateur_factice())
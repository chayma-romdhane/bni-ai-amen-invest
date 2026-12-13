"""Passerelle LLM : routage, coût, cache et audit, sans appel réseau (réponses simulées)."""
import pytest

from contracts.plateforme import Role, Specialite, UtilisateurCourant
from contracts.stubs import AuditEnMemoire
from plateforme.llm import PasserelleLLM, charger_config

MESSAGES = [{"role": "user", "content": "Cette question est-elle juridique ou fiscale ?"}]


class CacheDict:
    def __init__(self) -> None:
        self.donnees: dict[str, str] = {}

    def lire(self, cle: str) -> str | None:
        return self.donnees.get(cle)

    def ecrire(self, cle: str, valeur: str) -> None:
        self.donnees[cle] = valeur


@pytest.fixture
def audit() -> AuditEnMemoire:
    return AuditEnMemoire()


@pytest.fixture
def passerelle(audit) -> PasserelleLLM:
    return PasserelleLLM(audit, cache=CacheDict(), offre="gratuite", tentatives=0)


def test_chaque_tache_est_routee_vers_le_bon_modele(passerelle):
    for tache, alias in passerelle.taches.items():
        r = passerelle.generer(tache, MESSAGES + [{"role": "user", "content": tache}],
                               mock_response="ok")
        assert r.alias == alias
        assert r.modele.endswith(passerelle.modeles[alias].split("/")[-1])


def test_tache_inconnue_refusee(passerelle):
    with pytest.raises(ValueError, match="tâche inconnue"):
        passerelle.generer("calcul_impot", MESSAGES, mock_response="ok")


def test_reponse_avec_jetons_et_cout(passerelle):
    r = passerelle.generer("classification", MESSAGES, mock_response="juridique")
    assert r.texte == "juridique"
    assert r.jetons_entree > 0 and r.jetons_sortie > 0
    assert r.cout_usd > 0
    assert r.depuis_cache is False


def test_deuxieme_appel_identique_vient_du_cache_et_ne_coute_rien(passerelle):
    premier = passerelle.generer("classification", MESSAGES, mock_response="fiscal")
    second = passerelle.generer("classification", MESSAGES, mock_response="autre chose")
    assert second.depuis_cache is True
    assert second.texte == premier.texte == "fiscal"
    assert second.cout_usd == 0.0


def test_chaque_appel_est_trace_dans_l_audit(passerelle, audit):
    expert = UtilisateurCourant(
        id="E1", email="e@x.tn", prenom="A", nom="B",
        role=Role.EXPERT, specialite=Specialite.FISCALE,
    )
    passerelle.generer("synthese", MESSAGES, utilisateur=expert, mock_response="texte")
    (entree,) = audit.lister(action="llm.appel")
    assert entree.acteur_id == "E1" and entree.acteur_role is Role.EXPERT
    assert entree.objet_id == "synthese"
    d = entree.details
    assert {"modele", "jetons_entree", "jetons_sortie", "cout_usd", "duree_ms"} <= d.keys()
    assert d["cout_theorique"] is True
    assert d["depuis_cache"] is False


def test_repli_sur_le_modele_rapide_si_l_avance_echoue(passerelle):
    # Simule un échec du modèle avancé (ex. quota gratuit dépassé, erreur 429).
    r = passerelle.generer("synthese", MESSAGES, mock_response="repli",
                           mock_testing_fallbacks=True)
    assert r.texte == "repli"
    assert r.modele.endswith(passerelle.modeles["rapide"].split("/")[-1])


def test_config_yaml_valide_et_surcharge_par_variable(monkeypatch):
    monkeypatch.setenv("LLM_MODELE_AVANCE", "mistral/mistral-large-latest")
    config = charger_config()
    assert config["modeles"]["avance"]["model"] == "mistral/mistral-large-latest"
    assert set(config["taches"].values()) <= set(config["modeles"])


def test_changer_de_modele_ne_demande_que_la_config(audit):
    config = {
        "modeles": {"rapide": {"model": "ollama/llama3.1:8b"},
                    "avance": {"model": "groq/llama-3.3-70b-versatile"}},
        "replis": {},
        "taches": {"classification": "rapide", "synthese": "avance"},
    }
    p = PasserelleLLM(audit, config=config, cache=CacheDict(), tentatives=0)
    r = p.generer("synthese", MESSAGES, mock_response="ok")
    assert r.modele.endswith("llama-3.3-70b-versatile")
    assert r.cout_usd >= 0   # modèle local ou absent de la table des prix : coût 0, sans erreur
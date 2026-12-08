"""Valeurs autorisées du contrat d'API (alignées sur l'inventaire nettoyé)."""
from enum import Enum


class TypeDocument(str, Enum):
    DECRET = "décret"
    LOI = "loi"
    LOI_DE_FINANCES = "loi de finances"
    PROJET_LOI_DE_FINANCES = "projet de loi de finances"
    ARRETE = "arrêté"
    CODE = "code"
    DOCUMENT_BUDGETAIRE = "document budgétaire"
    DECISION_GENERALE_CMF = "décision générale CMF"
    REGLEMENT_CMF = "règlement CMF"
    REGLEMENT_BVMT = "règlement BVMT"
    DECISION_CTAF = "décision CTAF"
    CIRCULAIRE_BCT = "circulaire BCT"
    REGLE_FONCTIONNEMENT_TCL = "règle de fonctionnement TCL"
    DOCUMENT_APPLICATION = "document d'application"


class Autorite(str, Enum):
    PARLEMENT = "Parlement"
    GOUVERNEMENT = "Gouvernement"
    PRESIDENT = "Président de la République"
    MINISTERE_FINANCES = "Ministère des Finances"
    CMF = "CMF"
    BVMT = "BVMT"
    CTAF = "CTAF"
    BCT = "BCT"
    TUNISIE_CLEARING = "Tunisie Clearing"
    INCONNU = "inconnu"


class Domaine(str, Enum):
    MARCHE_FINANCIER = "marché financier"
    FISCAL = "fiscal"
    INVESTISSEMENT = "investissement"
    POST_MARCHE = "post-marché / dépositaire"
    LAB_FT = "LAB-FT"
    ASSURANCE = "assurance"


class Langue(str, Enum):
    FR = "fr"
    AR = "ar"
    FR_AR = "fr/ar"


class Nature(str, Enum):
    NORMATIF = "normatif"
    NON_NORMATIF = "non normatif"


class StatutJuridique(str, Enum):
    EN_VIGUEUR = "en_vigueur"
    MODIFIE = "modifie"
    ABROGE = "abroge"
    INCONNU = "inconnu"


class StatutPublication(str, Enum):
    EN_ATTENTE = "en_attente"
    PUBLIE = "publie"
    REFUSE = "refuse"  # refusé par le comité des risques (migration 009)


class TypeRelation(str, Enum):
    MODIFIE = "modifie"
    ABROGE = "abroge"
    REMPLACE = "remplace"
    APPLIQUE = "applique"
    RENVOIE_A = "renvoie_a"
    EXCEPTION_DE = "exception_de"
    CITE = "cite"
    CONCERNE = "concerne"
    TRADUCTION_DE = "traduction_de"


class EtatJob(str, Enum):
    EN_ATTENTE = "en_attente"
    EN_COURS = "en_cours"
    TERMINE = "termine"
    ECHEC = "echec"


class ModeRecherche(str, Enum):
    LEXICAL = "lexical"
    VECTORIEL = "vectoriel"
    HYBRIDE = "hybride"



class TypeCorpus(str, Enum):
    JURIDIQUE = "juridique"
    FISCAL = "fiscal"
    MIXTE = "fiscal et juridique"
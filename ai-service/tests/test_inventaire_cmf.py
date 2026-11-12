"""Tests du parseur d'inventaire CMF."""

from ingestion.inventaire_cmf import parse_inventaire

F = "https://www.cmf.tn/sites/default/files/pdfs/reglementation/textes-reference/"
D = "https://www.cmf.tn/sites/default/files/pdfs/reglementation/decisions/"

HTML = f"""
<html><body>
<ul><li><a href="/?q=carriere">Carrière</a></li></ul>
<h1>Textes de référence</h1>

<h3><strong>Le marché financier</strong></h3>
<ul>
<li><a href="{F}loi_94117_141194_fr.pdf"><strong>Loi n° 94 - 117 du 14 novembre 1994</strong></a>
 (<a href="{F}loi_94117_141194_ar.pdf"><em>version arab</em>e</a>) portant réorganisation du marché financier.</li>
<li><a href="{F}loi_89_9_fr.pdf"><strong>Loi n° 89 - 9 du 1er février 1989</strong></a> relative aux participations, entreprises et établissements publics.</li>
</ul>

<h3>Les organismes de placement collectif</h3>
<ul><li><a href="{F}code_opc_fr_v2020.pdf"><strong>Code des Organismes de Placement Collectif</strong></a>.
 (<a href="{F}code_opc_ar.pdf">version arabe</a>)</li></ul>

<h3>Le capital investissement</h3>
<ul><li><a href="{F}code_opc_fr_v2020.pdf"><strong>Code des Organismes de Placement Collectif</strong></a>.
 (<a href="{F}code_opc_ar.pdf">version arabe</a>)</li></ul>

<h3>Les redevances et commissions</h3>
<ul><li><a href="{F}Arr_270396_fr_v2016.pdf"><strong>Arrêté du Ministre des Finances du 27 mars 1996</strong></a><a href="{F}Arr_270396_fr.pdf">/sites/default/files/pdfs/reglementation/textes-reference/Arr_270396_fr.pdf</a>(<a href="{F}Arr_270396_ar_v2016.pdf">version arabe</a>) fixant les taux et les modalités de perception des redevances.</li></ul>

<h3>Les intermédiaires en Bourse</h3>
<ul>
<li><a href="{F}decision4_cmf.pdf"><strong>Décision Générale du CMF n° 04 du 24 avril 2000</strong></a> (<a href="{D}decision4_cmf_ar.pdf">version arabe</a>) relative à la liste des activités soumises à carte professionnelle.</li>
<li><a href="{F}decision15_cmf_fr.pdf"><strong>Décision générale du CMF n° 15 du 25 Novembre 2011</strong></a> (<a href="{D}decision15_cmf_ar.pdf">version arabe</a>) portant dispositions exceptionnelles d'application de la décision n°04.</li>
</ul>

<h3>La lutte contre le blanchiment</h3>
<ul>
<li><a href="{F}reg_blanchiment_fr.pdf"><strong>Règlement du Conseil du Marché Financier relatif aux mesures pratiques</strong></a> (<a href="{F}reg_blanchiment_ar.pdf">version arabe</a>) (<strong>nouveau</strong>) .</li>
<li><a href="{F}ancien_reg_blanchiment_fr.pdf"><strong>Règlement du Conseil du Marché Financier relatif aux mesures pratiques</strong></a> (<a href="{F}ancien_reg_blanchiment_ar.pdf">version arabe</a>) (<strong>ancien</strong>) .</li>
<li><a href="{F}dec2019_54_130622_fr.pdf"><strong>Décret gouvernemental n°2019-54 du 21 Janvier 2019</strong></a> (<a href="{F}dec2019_54_21012019_ar.pdf">version arabe</a>).</li>
</ul>

<h3>La dématérialisation des titres</h3>
<ul>
<li><a href="{F}reg_CMF_acvm_fr.pdf"><strong>Règlement du conseil du marché financier relatif à la tenue des comptes</strong></a> (<a href="{F}reg_CMF_acvm_ar.pdf">version arabe</a>)
  <ul>
  <li><a href="{F}annexe1_reg_CMF_acvm_fr.pdf"><strong>Cahier des charges relatif à l'administration des comptes</strong></a></li>
  <li><a href="{F}annexe2_reg_CMF_acvm_fr.pdf"><strong>Cahier des charges relatif à la Tenue - Conservation des comptes en valeurs</strong></a><br>
      <a href="{F}annexe2_reg_CMF_acvm_fr.pdf">mobilières applicable aux sociétés faisant Appel Public à l'Epargne</a></li>
  </ul>
</li>
</ul>

<h3>Les autres textes</h3>
<ul>
<li><a href="{F}loi_200463_270704_fr.pdf"><strong>Loi n° 2004 - 63 du 27 juillet 2004</strong></a> portant sur la protection des données à caractère personnel.</li>
</ul>
<p><a href="https://www.un.org/securitycouncil/fr/content/un-sc-consolidated-list">Liste récapitulative de l'ONU</a></p>

<h2>Statistiques</h2>
<a href="https://www.cmf.tn/sites/default/files/pdfs/cmf/acteurs/Liste%20APE.pdf">Liste APE</a>
<a href="{F}ne_doit_pas_apparaitre_fr.pdf">hors zone</a>
</body></html>
"""

LIGNES, IGNORES = parse_inventaire(HTML)
PAR_ID = {l["id"]: l for l in LIGNES}


def ligne(fragment_url):
    return next(l for l in LIGNES if fragment_url in l["url_fr"])


def test_menu_et_zone_apres_h2_ne_sont_pas_inclus():
    urls = " ".join(l["url_fr"] for l in LIGNES)
    assert "carriere" not in urls
    assert "ne_doit_pas_apparaitre" not in urls
    assert "Liste%20APE" not in urls


def test_paire_fr_ar_et_intitule_complet():
    l = ligne("loi_94117_141194_fr.pdf")
    assert l["url_ar"].endswith("loi_94117_141194_ar.pdf")
    assert l["intitule"] == "Loi n° 94 - 117 du 14 novembre 1994 portant réorganisation du marché financier"
    assert l["type_document"] == "loi"
    assert l["rubrique"] == "Le marché financier"


def test_texte_sans_version_arabe():
    l = ligne("loi_89_9_fr.pdf")
    assert l["url_ar"] == ""


def test_doublon_marque_sur_la_seconde_occurrence():
    codes = [l for l in LIGNES if "code_opc_fr_v2020" in l["url_fr"]]
    assert len(codes) == 2
    assert codes[0]["doublon_de"] == ""
    assert codes[1]["doublon_de"] == codes[0]["id"]
    assert codes[0]["type_document"] == "code"


def test_url_arabe_lue_dans_le_lien_et_non_deduite():
    l = ligne("decision4_cmf.pdf")
    assert "/decisions/decision4_cmf_ar.pdf" in l["url_ar"]


def test_lien_dont_le_texte_est_un_chemin():
    l = ligne("Arr_270396_fr_v2016.pdf")
    assert "autre URL affichée en clair" in l["remarque"]
    assert "/sites/default" not in l["intitule"]
    assert l["intitule"].startswith("Arrêté du Ministre des Finances du 27 mars 1996 fixant")
    assert l["url_ar"].endswith("Arr_270396_ar_v2016.pdf")
    assert l["type_document"] == "arrete"


def test_mentions_nouveau_et_ancien():
    assert "nouveau" in ligne("/reg_blanchiment_fr.pdf")["remarque"]
    assert "ancien" in ligne("ancien_reg_blanchiment_fr.pdf")["remarque"]


def test_intitule_court_signale():
    assert "intitulé court" in ligne("dec2019_54_130622_fr.pdf")["remarque"]


def test_bloc_imbrique_chaque_annexe_a_sa_ligne():
    reg = ligne("reg_CMF_acvm_fr.pdf")
    assert reg["url_ar"].endswith("reg_CMF_acvm_ar.pdf")
    annexe1 = ligne("annexe1_reg_CMF_acvm_fr.pdf")
    assert annexe1["type_document"] == "annexe"
    assert annexe1["url_ar"] == ""


def test_intitule_coupe_en_deux_liens_meme_url_donne_une_seule_ligne():
    annexes2 = [l for l in LIGNES if "annexe2_reg_CMF_acvm_fr.pdf" in l["url_fr"]]
    assert len(annexes2) == 1
    assert "mobilières applicable" in annexes2[0]["intitule"]


def test_liens_hors_pdf_cible_sont_signales_comme_ignores():
    assert any("un.org" in i["url"] for i in IGNORES)


def test_ids_uniques_et_sequentiels():
    ids = [l["id"] for l in LIGNES]
    assert ids == [f"T{n:03d}" for n in range(1, len(LIGNES) + 1)]
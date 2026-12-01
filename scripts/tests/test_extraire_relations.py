"""Tests de extraire_relations.py : python scripts/tests/test_extraire_relations.py
Chaque cas est une phrase de loi ou de décret (celles de vos vrais PDF y sont) avec la relation attendue."""
import sys, textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import extraire_relations as er

ECHECS = []


def lire(texte, ar=False, propre=None, ocr_ar=False):
    t = er.normaliser(texte)
    res = []
    for d, f, fam, cle, brut in er.citations(t, ar):
        if propre and (fam, cle) == propre:
            continue                                   # le texte se cite lui-même : écarté comme dans le programme
        r = er.interpreter(t, d, f, ar, propre)
        if r:
            res.append((r["type"], fam, cle, r["articles"], r["confiance"], r["portee"], r["sens"]))
    return res


def test(nom, texte, attendu, ar=False, propre=None, remplissage=False):
    """remplissage : place le texte loin du début du document (hors de la zone « titre »)."""
    if remplissage:
        texte = ("Texte sans importance. " * 60) + "\n" + texte
    res = lire(texte, ar, propre)
    ok = res == attendu
    print(("OK    " if ok else "ÉCHEC "), nom, "" if ok else f"\n        obtenu  {res}\n        attendu {attendu}")
    if not ok:
        ECHECS.append(nom)


S = "sortante"
# ------------------------------------------------------------------ modifie / abroge / remplace
T99 = ("Article premier. - Sont abrogées les dispositions des articles 2, 5 et 7 de la loi n° 94-117 "
       "du 14 novembre 1994 portant réorganisation du marché financier et remplacées par les dispositions suivantes :")
cas = [
    ("articles abrogés puis remplacés = modification", T99, [("modifie", "loi", "1994-117", "2, 5 et 7", "haute", "", S)]),
    ("abrogation totale", "Article 119. - Sont abrogées toutes les dispositions antérieures contraires à la présente loi organique "
     "et notamment la loi n° 2003-75 du 10 décembre 2003 portant soutien des efforts internationaux.",
     [("abroge", "loi", "2003-75", "", "haute", "totale", S)]),
    ("abrogation partielle (articles)", "Sont abrogés les articles 10 et 11 de la loi n° 2003-75 du 10 décembre 2003.",
     [("abroge", "loi", "2003-75", "10 et 11", "haute", "partielle", S)]),
    ("« abroge et remplace » un texte entier = remplace", "Le présent décret abroge et remplace le décret n° 99-2478 du 1er novembre 1999.",
     [("remplace", "décret", "1999-2478", "", "haute", "", S)]),
    ("« abroge et remplace le titre II » = modification d'une partie", "– Le code abroge et remplace le titre II de la loi n°88-92 du 2 août 1988, relative aux sociétés.",
     [("modifie", "loi", "1988-92", "titre II", "haute", "", S)]),
    ("« remplace le décret » sans abrogation explicite", "Le présent décret remplace le décret n° 2001-44 du 3 janvier 2001.",
     [("remplace", "décret", "2001-44", "", "moyenne", "", S)]),
    ("remplacement partiel d'un article = modifie", "L'expression « la contribution » prévue par le deuxième tiret de l'article 47 de la loi n° 96-113 du 30 décembre 1996 est remplacée par l'expression « la contribution des adhérents ».",
     [("modifie", "loi", "1996-113", "47", "moyenne", "", S)]),
    ("complète = modifie", "Sont complétées les dispositions de l'article 3 de la décision générale du CMF n° 04 du 24 avril 2000.",
     [("modifie", "dg", "4", "3", "haute", "", S)]),
    ("verbe après la citation", "La loi n° 94-117 du 14 novembre 1994 est modifiée comme suit :", [("modifie", "loi", "1994-117", "", "moyenne", "", S)]),
    ("numéro avec espaces", "Est abrogé le décret n° 2006 - 795 du 23 mars 2006.", [("abroge", "décret", "2006-795", "", "haute", "totale", S)]),
    # ---- types ajoutés
    ("applique", "Le présent décret fixe, en application des dispositions de l'article 6 de la loi n° 94-117 du 14 novembre 1994, les conditions d'exercice.",
     [("applique", "loi", "1994-117", "6", "moyenne", "", S)]),
    ("exception_de (par dérogation)", "Par dérogation aux dispositions de la loi n° 94-117 du 14 novembre 1994, les intermédiaires peuvent déposer un dossier simplifié.",
     [("exception_de", "loi", "1994-117", "", "haute", "", S)]),
    ("exception_de (à l'exception)", "Les sociétés sont soumises au régime, à l'exception des dispositions de la loi n° 2003-75 du 10 décembre 2003.",
     [("exception_de", "loi", "2003-75", "", "haute", "", S)]),
    ("renvoie_a (conformément à)", "Conformément à la loi n° 94-117 du 14 novembre 1994, les intermédiaires doivent déposer un dossier.",
     [("renvoie_a", "loi", "1994-117", "", "moyenne", "", S)]),
    ("renvoie_a (au sens de)", "Sont considérées comme telles au sens de la loi n° 2005-96 du 18 octobre 2005 les sociétés cotées.",
     [("renvoie_a", "loi", "2005-96", "", "moyenne", "", S)]),
    ("cite (visa)", "Vu la loi n° 94-117 du 14 novembre 1994 portant réorganisation du marché financier ;", [("cite", "loi", "1994-117", "", "haute", "", S)]),
    ("cite (mention libre, loin du titre)", "Les intermédiaires se réfèrent aussi aux travaux de la loi n° 94-117 du 14 novembre 1994 sur ce point.",
     [("cite", "loi", "1994-117", "", "haute", "", S)]),
    ("concerne (objet annoncé dans le titre)", "Note commune relative à la loi n° 2019-47 du 29 mai 2019, relative à l'amélioration du climat de l'investissement.",
     [("concerne", "loi", "2019-47", "", "moyenne", "", S)]),
    ("applique (titre « portant application de la loi »)", "Décret n° 2008-1 du 3 janvier 2008, portant application de la loi n° 94-117 du 14 novembre 1994.",
     [("applique", "loi", "1994-117", "", "moyenne", "", S)]),
    # ---- cas relevés sur les vrais PDF
    ("annotation (Abrogé par…) : abroge, portée partielle", "Article 258 (Paragraphe 2 abrogé par l'art 2 de la loi n° 2005-96 du 18 octobre 2005)",
     [("abroge", "loi", "2005-96", "", "haute", "partielle", "entrante")]),
    ("annotation (Inséré par…)", "CHAPITRE II bis Les fonds communs (Inséré par la loi n° 2005-105 du 19 décembre 2005)",
     [("modifie", "loi", "2005-105", "", "haute", "", "entrante")]),
    ("annotation (Ajouté par décret-loi)", "Article 23 ter (Ajouté par décret-loi n° 2011-99 du 21octobre 2011, article 2) Le conseil du marché financier est investi.",
     [("modifie", "décret", "2011-99", "", "haute", "", "entrante")]),
    ("« tel que modifié par » : la 2e loi est seulement citée",
     "Article 28\nEst ajouté avant le dernier tiret de l'article 17 de la loi n°99-101 du 31 décembre 1999 relative à la loi de finances pour l'année 2000 tel que modifié par l'article 12 de la loi n°2002-101 du 17 décembre 2002, ce qui suit.",
     [("modifie", "loi", "1999-101", "17", "haute", "", S), ("cite", "loi", "2002-101", "", "moyenne", "", S)]),
    ("« ratifié par » : la 2e loi est seulement citée", "Est ajouté à l'article 2 du décret-loi n° 73-11 du 17 octobre 1973, ratifié par la loi n° 73-66 du 19 novembre 1973, relatif à la taxe, ce qui suit.",
     [("modifie", "décret", "1973-11", "2", "haute", "", S), ("cite", "loi", "1973-66", "", "moyenne", "", S)]),
    ("liste à puces après « Sont abrogés … : »", "Article 12. Sont abrogés les décrets suivants : - le décret n° 93-1049 du 3 mai 1993, portant encouragement ; - le décret n° 98-973 du 27 avril 1998, étendant la couverture.",
     [("abroge", "décret", "1993-1049", "", "moyenne", "totale", S), ("abroge", "décret", "1998-973", "", "moyenne", "totale", S)]),
    ("« 21) Est abrogé le paragraphe 2 de l'article 5 »", "20) Est ajouté quelque chose. 21) Est abrogé le paragraphe 2 de l'article 5 de la loi n° 2001-94 du 7 août 2001, relative aux établissements.",
     [("abroge", "loi", "2001-94", "5", "haute", "partielle", S)]),
    ("chapitre III d'une loi", "Sont abrogées toutes les dispositions antérieures contraires et notamment le chapitre III relatif à la défense de la loi n° 94-41 du 7 mars 1994 relative au commerce.",
     [("abroge", "loi", "1994-41", "chapitre III relatif à la défense", "haute", "partielle", S)]),
]
for nom, texte, att in cas:
    loin = not nom.startswith(("concerne", "applique (titre"))
    test(nom, texte, att, remplissage=loin and "annotation" not in nom)
    test(nom + " [lignes coupées]", textwrap.fill(texte, 55), att, remplissage=loin and "annotation" not in nom)

# en-tête de version consolidée : les lois « telle que modifiée par » sont des relations ENTRANTES
test("en-tête consolidé « Telle que modifiée par »",
     "Loi n° 94-117 du 14 novembre 1994 portant réorganisation du marché financier\nTelle que modifiée par la loi n°99-92 du 17 août 1999 relative à la relance du marché financier, "
     "la loi n°2005-96 du 18 octobre 2005, relative au renforcement de la sécurité, la loi n° 2009-64 du 12 août 2009.\nArticle premier. Le marché financier est organisé.",
     [("modifie", "loi", "1999-92", "", "moyenne", "", "entrante"), ("modifie", "loi", "2005-96", "", "moyenne", "", "entrante"),
      ("modifie", "loi", "2009-64", "", "moyenne", "", "entrante")], propre=("loi", "1994-117"))
test("titre d'un AUTRE texte collé dans le PDF : ignoré",
     "Le Président de la République Loi n° 2012-25 du 24 décembre 2012, modifiant et complétant certaines dispositions de la loi n° 2012-1 du 16 mai 2012, portant loi de finances.",
     [], propre=("loi", "2012-24"))
test("… même titre, mais c'est bien le texte lu",
     "Le Président de la République Loi n° 2012-25 du 24 décembre 2012, modifiant et complétant certaines dispositions de la loi n° 2012-1 du 16 mai 2012, portant loi de finances.",
     [("modifie", "loi", "2012-1", "", "haute", "", S)], propre=("loi", "2012-25"))

# ------------------------------------------------------------------ arabe
AR = [
    ("AR abrogation", "يلغى القانون عدد 75 لسنة 2003 المؤرخ في 10 ديسمبر 2003 المتعلق بدعم المجهود الدولي لمكافحة الإرهاب.",
     [("abroge", "loi", "2003-75", "", "faible", "totale", S)]),
    ("AR visa = cite", "وبعد الاطلاع على القانون عدد 117 لسنة 1994 المؤرخ في 14 نوفمبر 1994 المتعلق بإعادة تنظيم السوق المالية؛",
     [("cite", "loi", "1994-117", "", "moyenne", "", S)]),
    ("AR modification d'articles", "تنقح الفصول 2 و5 و7 من القانون عدد 117 لسنة 1994 المؤرخ في 14 نوفمبر 1994.",
     [("modifie", "loi", "1994-117", "2 و5 و7", "faible", "", S)]),
    ("AR chiffres arabes-indiens", "يلغى القانون عدد ٧٥ لسنة ٢٠٠٣.", [("abroge", "loi", "2003-75", "", "faible", "totale", S)]),
    ("AR abroge et remplace", "يلغى ويعوض القانون عدد 75 لسنة 2003 المؤرخ في 10 ديسمبر 2003.",
     [("remplace", "loi", "2003-75", "", "faible", "", S)]),
    ("AR exception", "باستثناء أحكام القانون عدد 117 لسنة 1994 المؤرخ في 14 نوفمبر 1994، تخضع الشركات لهذا النظام.",
     [("exception_de", "loi", "1994-117", "", "faible", "", S)]),
]
for nom, texte, att in AR:
    test(nom, ("نص بدون أهمية " * 80) + "\n" + texte, att, ar=True)

# ------------------------------------------------------------------ arabe à l'envers (ordre visuel de certains PDF)
mot = "يلغى القانون عدد 75 لسنة 2003 المؤرخ في 10 ديسمبر 2003 الفصل الجمهورية التونسية"
envers = er._inverser_ligne(mot)
ok = er.redresser_ar(envers) == mot and er.redresser_ar(mot) == mot
print(("OK    " if ok else "ÉCHEC "), "arabe stocké à l'envers : redressé ; arabe correct : laissé tel quel")
if not ok:
    ECHECS.append("redressement arabe")

print(f"\n{'Tous les tests passent.' if not ECHECS else str(len(ECHECS)) + ' échec(s) : ' + ', '.join(ECHECS)}")
sys.exit(1 if ECHECS else 0)

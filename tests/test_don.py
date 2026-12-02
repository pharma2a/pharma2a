"""Le don (brouillon, docs/donation/) : les trois messages valident leurs exemples, refusent
l'inconnu, la valeur au coût de revient ne voyage que si le pharmacien l'a décidé, et le
dictionnaire version 1 n'en est pas changé."""
import copy
import json
import pathlib
from jsonschema import Draft202012Validator, FormatChecker
from pharma2a.dictionnaire import NOMS as NOMS_V1

RACINE = pathlib.Path(__file__).resolve().parent.parent / "docs" / "donation"
NOMS = ["offre_de_don", "reponse_don", "recu_de_don"]


def charger(nom):
    schema = json.loads((RACINE / f"{nom}.json").read_text(encoding="utf-8"))
    exemple = json.loads((RACINE / "exemples" / f"{nom}.json").read_text(encoding="utf-8"))
    return Draft202012Validator(schema, format_checker=FormatChecker()), schema, exemple


def erreurs(v, doc):
    return [e.message for e in v.iter_errors(doc)]


def test_schemas_et_exemples():
    for nom in NOMS:
        v, schema, ex = charger(nom)
        Draft202012Validator.check_schema(schema)
        assert erreurs(v, ex) == [], nom


def test_le_dictionnaire_version_1_ne_change_pas():
    assert set(NOMS).isdisjoint(NOMS_V1)
    assert len(NOMS_V1) == 5


def test_un_champ_inconnu_est_refuse():
    for nom in NOMS:
        v, _, ex = charger(nom)
        d = copy.deepcopy(ex)
        d["champ_inconnu"] = 1
        assert erreurs(v, d), nom


def test_la_valeur_ne_voyage_qu_avec_l_accord_du_pharmacien():
    v, _, ex = charger("offre_de_don")
    d = copy.deepcopy(ex)
    d["valeurs_jointes"] = False
    assert erreurs(v, d), "une valeur sans accord doit être refusée"
    for ligne in d["lignes"]:
        ligne["valeur_achat_ht_unitaire"] = None
    assert erreurs(v, d) == []


def test_pas_d_offre_sans_confirmation_de_l_etat():
    v, _, ex = charger("offre_de_don")
    d = copy.deepcopy(ex)
    d["etat_confirme"]["neufs_non_ouverts"] = False
    assert erreurs(v, d)
    d = copy.deepcopy(ex)
    del d["etat_confirme"]
    assert erreurs(v, d)


# Seule la valeur au coût de revient voyage. Jamais un prix de vente, une marge, une vente
# ou une remise de l'officine.
def test_aucun_prix_de_vente_ni_marge_dans_l_offre():
    v, _, ex = charger("offre_de_don")
    for champ, valeur in (("prix_vente_ttc", 19.9), ("marge", 0.4), ("ventes_3_mois", 2), ("remise", 10)):
        d = copy.deepcopy(ex)
        d["lignes"][0][champ] = valeur
        assert erreurs(v, d), champ


def test_les_conditions_viennent_du_partenaire():
    v, _, ex = charger("offre_de_don")
    d = copy.deepcopy(ex)
    d["conditions"] = {"frais_ht": 10}
    assert erreurs(v, d), "l'officine n'écrit pas de conditions"


def test_la_ligne_se_reconnait_a_son_ean13():
    v, _, ex = charger("offre_de_don")
    d = copy.deepcopy(ex)
    d["lignes"][0]["ean13"] = "123"
    assert erreurs(v, d)
    d = copy.deepcopy(ex)
    del d["lignes"][0]["ean13"]
    assert erreurs(v, d)


def test_le_fichier_du_pharmacien():
    lignes = (RACINE / "exemples" / "don.csv").read_text(encoding="utf-8-sig").splitlines()
    assert lignes[0] == "ean;produit;quantite;prix_ht;total_ht;peremption"
    for ligne in lignes[1:]:
        ean, produit, quantite, prix, total, _peremption = ligne.split(";")
        assert len(ean) == 13 and ean.isdigit() and produit
        nombre = lambda s: float(s.replace(",", "."))  # noqa: E731
        assert abs(int(quantite) * nombre(prix) - nombre(total)) < 0.005
    assert not any(ligne.lower().startswith(("total", ";")) for ligne in lignes[1:]), "pas de ligne de total"


def test_les_deux_pages_restent_jumelles():
    import re
    docs = RACINE.parent
    en = (docs / "donation.md").read_text(encoding="utf-8")
    fr = (docs / "donation-fr.md").read_text(encoding="utf-8")
    for niveau in (2, 3):
        motif = rf"^{'#' * niveau} (?!#)"
        assert len(re.findall(motif, en, re.M)) == len(re.findall(motif, fr, re.M)), f"titres de niveau {niveau}"
    # les mêmes paragraphes numérotés, les mêmes noms entre accents graves, les mêmes lignes de tableau
    numeros = r"^(\d\.\d)\. "
    assert re.findall(numeros, en, re.M) == re.findall(numeros, fr, re.M)
    assert sorted(set(re.findall(r"`([^`]+)`", en))) == sorted(set(re.findall(r"`([^`]+)`", fr)))
    assert en.count("\n|") == fr.count("\n|")

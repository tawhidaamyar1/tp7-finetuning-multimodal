"""Génère de nouvelles factures fictives, absentes du dataset, pour tester la généralisation.

- factures A : même mise en page que le dataset, mais sociétés et articles jamais vus ;
- factures B : mise en page, couleurs et libellés différents, avec un léger effet « scan ».

Usage : python generer_nouvelles_factures.py
"""
import json
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SORTIE = Path("nouvelles_factures")
LARGEUR, HAUTEUR = 1200, 1697
POLICES = [  # (normal, gras) : la première paire trouvée est utilisée
    ("LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf"),
    ("arial.ttf", "arialbd.ttf"),
    ("Arial.ttf", "Arial Bold.ttf"),
    ("DejaVuSans.ttf", "DejaVuSans-Bold.ttf"),
]

FACTURES = [
    ("A", "FAC-2026-00901", "2026-09-14", "2026-10-14", "Virement",
     ("Atlasia Énergie SARL", "24, rue des Forgerons", "Settat"),
     ("Bricomar Pro SARL", "310, avenue de la Gare", "El Jadida"),
     [("Panneau solaire 450 W", 4, 1385.50), ("Onduleur hybride 5 kW", 1, 8940.00)]),
    ("A", "FAC-2026-00902", "2026-10-02", "2026-11-01", "Chèque",
     ("Imprimerie Nadorine SARL", "7, place du Marché", "Nador"),
     ("Café L’Étoile du Port", "88, quai des Pêcheurs", "Larache"),
     [("Carte de visite x500", 3, 189.90), ("Affiche A2 couleur", 12, 24.75),
      ("Dépliant 3 volets x1000", 2, 940.00)]),
    ("A", "FAC-2026-00903", "2026-11-20", "2026-12-20", "Espèces",
     ("Médilab Équipements SARL", "145, boulevard de l’Hôpital", "Béni Mellal"),
     ("Clinique Vétérinaire Oliveraie", "12, rue du Verger", "Khouribga"),
     [("Balance de précision", 1, 2310.40), ("Gants nitrile (boîte de 100)", 15, 62.30),
      ("Réfrigérateur 120 L", 1, 4875.00), ("Thermomètre sans contact", 6, 214.95)]),
    ("B", "INV/26/7741", "2026-08-05", "2026-09-04", "Virement",
     ("Transports Rif Express SARL", "62, route de Tétouan", "Tanger"),
     ("Coopérative Argane Souss", "5, rue des Artisans", "Taroudant"),
     [("Livraison palette Tanger-Agadir", 3, 1450.00), ("Assurance marchandise", 1, 320.00)]),
    ("B", "INV/26/7802", "2026-10-28", "2026-11-27", "Chèque",
     ("Studio Pixelia SARL", "19, rue Al Kindi", "Rabat"),
     ("Hôtel Dar Zitoune", "3, derb El Ferrane", "Meknès"),
     [("Séance photo (demi-journée)", 2, 1800.00), ("Retouche d’image", 40, 35.50),
      ("Hébergement web annuel", 1, 1199.00)]),
    ("B", "INV/26/7855", "2026-12-01", "2026-12-31", "Virement",
     ("Agrimaille SARL", "Lot 41, zone industrielle", "Berrechid"),
     ("Pépinière Les Amandiers", "km 8, route de Sefrou", "Fès"),
     [("Filet d’ombrage 50 m", 6, 415.25), ("Goutteur réglable x100", 9, 78.60),
      ("Pompe immergée 1,5 CV", 2, 2690.00), ("Programmateur d’arrosage", 3, 549.99)]),
]


def police(taille, gras=False):
    for paire in POLICES:
        try:
            return ImageFont.truetype(paire[int(gras)], taille)
        except OSError:
            continue
    raise SystemExit("Aucune police trouvée : ajoutez la vôtre dans POLICES.")


def nombre(x):
    return f"{x:,.2f}".replace(",", " ").replace(".", ",")


def date_fr(iso):
    a, m, j = iso.split("-")
    return f"{j}/{m}/{a}"


def etiquette(f):
    _, numero, date, echeance, mode, fournisseur, client, articles = f
    lignes = [dict(designation=d, quantite=q, prix_unitaire_ht=p, montant_ht=round(q * p, 2))
              for d, q, p in articles]
    ht = round(sum(l["montant_ht"] for l in lignes), 2)
    tva = round(ht * 0.20, 2)
    societe = lambda s: dict(zip(("nom", "adresse", "ville"), s))
    return dict(numero=numero, date=date, date_echeance=echeance, mode_paiement=mode, devise="MAD",
                fournisseur=societe(fournisseur), client=societe(client), lignes=lignes,
                total_ht=ht, taux_tva=20, montant_tva=tva, total_ttc=round(ht + tva, 2))


def dessiner_a(e):
    vert, noir = "#006B60", "#1B2733"
    im = Image.new("RGB", (LARGEUR, HAUTEUR), "white")
    d = ImageDraw.Draw(im)
    t = lambda x, y, s, n=26, g=False, c=noir, a="la": d.text((x, y), s, font=police(n, g), fill=c, anchor=a)
    d.rectangle((0, 0, LARGEUR, 14), fill=vert)
    t(80, 72, "FACTURE", 62, True, vert)
    t(1120, 90, e["numero"], 38, True, vert, "ra")
    d.rectangle((80, 239, 1120, 355), fill="#E6F3F0")
    for x, titre, v in ((104, "DATE DE FACTURE", date_fr(e["date"])), (456, "ÉCHÉANCE", date_fr(e["date_echeance"])),
                        (817, "RÈGLEMENT", e["mode_paiement"])):
        t(x, 263, titre, 20, True, vert)
        t(x, 297, v, 28, True)
    for x, titre, s in ((80, "FOURNISSEUR", e["fournisseur"]), (630, "CLIENT", e["client"])):
        t(x, 414, titre, 20, True, vert)
        t(x, 456, s["nom"], 31, True)
        t(x, 507, s["adresse"])
        t(x, 547, s["ville"])
    d.rectangle((80, 654, 1120, 724), fill=vert)
    for x, s, a in ((102, "Désignation", "la"), (649, "Qté", "ra"), (870, "Prix unitaire HT", "ra"), (1098, "Montant HT", "ra")):
        t(x, 673, s, 23, True, "white", a)
    y = 725
    for i, l in enumerate(e["lignes"]):
        if i % 2:
            d.rectangle((80, y, 1120, y + 74), fill="#F4F6F8")
        t(102, y + 20, l["designation"])
        t(649, y + 20, str(l["quantite"]), a="ra")
        t(870, y + 20, nombre(l["prix_unitaire_ht"]), a="ra")
        t(1098, y + 20, nombre(l["montant_ht"]), a="ra")
        y += 75
    d.line((80, y, 1120, y), fill=vert, width=3)
    t(80, y + 56, f"Devise : {e['devise']}", 24, True, vert)
    t(606, y + 64, "Total HT"); t(1098, y + 64, nombre(e["total_ht"]), a="ra")
    t(606, y + 136, "TVA (20 %)"); t(1098, y + 136, nombre(e["montant_tva"]), a="ra")
    d.rectangle((585, y + 190, 1120, y + 266), fill=vert)
    t(606, y + 206, "Total TTC", 31, True, "white"); t(1098, y + 206, nombre(e["total_ttc"]), 31, True, "white", "ra")
    t(80, 1604, "DOCUMENT FICTIF   /   SANS VALEUR COMMERCIALE", 18, True, vert)
    return im


def dessiner_b(e, graine):
    bleu, noir = "#1F3A8A", "#222222"
    im = Image.new("RGB", (LARGEUR, HAUTEUR), "#FCFBF7")
    d = ImageDraw.Draw(im)
    t = lambda x, y, s, n=25, g=False, c=noir, a="la": d.text((x, y), s, font=police(n, g), fill=c, anchor=a)
    t(100, 100, e["fournisseur"]["nom"], 36, True, bleu)
    t(100, 152, e["fournisseur"]["adresse"])
    t(100, 188, e["fournisseur"]["ville"])
    t(1100, 100, f"Facture n° {e['numero']}", 30, True, a="ra")
    t(1100, 150, f"Émise le {date_fr(e['date'])}", a="ra")
    t(1100, 186, f"À payer avant le {date_fr(e['date_echeance'])}", a="ra")
    d.rectangle((600, 290, 1100, 450), outline=bleu, width=2)
    t(620, 304, "Facturé à", 20, False, bleu)
    t(620, 334, e["client"]["nom"], 28, True)
    t(620, 374, e["client"]["adresse"])
    t(620, 408, e["client"]["ville"])
    y = 540
    d.line((100, y, 1100, y), fill=bleu, width=2)
    for x, s, a in ((100, "Qté", "la"), (190, "Description", "la"), (870, "P.U. HT", "ra"), (1100, "Montant", "ra")):
        t(x, y + 14, s, 22, True, bleu, a)
    y += 56
    d.line((100, y, 1100, y), fill=bleu, width=2)
    for l in e["lignes"]:
        t(100, y + 18, str(l["quantite"]))
        t(190, y + 18, l["designation"])
        t(870, y + 18, nombre(l["prix_unitaire_ht"]), a="ra")
        t(1100, y + 18, nombre(l["montant_ht"]), a="ra")
        y += 62
        d.line((100, y, 1100, y), fill="#CCCCCC", width=1)
    for i, (s, v) in enumerate((("Total HT", e["total_ht"]), ("TVA 20 %", e["montant_tva"]),
                                ("Net à payer TTC (MAD)", e["total_ttc"]))):
        t(870, y + 40 + 50 * i, s, 25, i == 2, a="ra")
        t(1100, y + 40 + 50 * i, nombre(v), 25, i == 2, a="ra")
    t(100, y + 230, f"Mode de règlement : {e['mode_paiement']}")
    t(100, 1580, "Document fictif, sans valeur commerciale", 18)
    # Effet « scan » : légère rotation, flou et bruit
    rng = random.Random(graine)
    im = im.rotate(rng.uniform(-1.2, 1.2), resample=Image.BICUBIC, fillcolor="#FCFBF7")
    im = im.filter(ImageFilter.GaussianBlur(0.7))
    bruit = Image.effect_noise((LARGEUR, HAUTEUR), 14).convert("RGB")
    return Image.blend(im, bruit, 0.06)


def main():
    SORTIE.mkdir(exist_ok=True)
    with (SORTIE / "nouvelles.jsonl").open("w", encoding="utf-8") as sortie:
        for i, f in enumerate(FACTURES, 1):
            e = etiquette(f)
            im = dessiner_a(e) if f[0] == "A" else dessiner_b(e, i)
            nom = f"nouvelle_{i:02d}_style{f[0]}.jpg"
            im.save(SORTIE / nom, quality=90)
            sortie.write(json.dumps(dict(image=nom, style=f[0], label=e), ensure_ascii=False) + "\n")
            print(nom, e["numero"], e["total_ttc"])


if __name__ == "__main__":
    main()

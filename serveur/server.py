"""
server.py - Côté serveur (cloud distant)

Responsabilités :
  - Charger le contexte HE et la clé PUBLIQUE uniquement
  - Charger les données chiffrées envoyées par le client
  - Calculer la SOMME de façon homomorphe (sans jamais déchiffrer)
  - Sauvegarder le résultat chiffré pour que le client le déchiffre

IMPORTANT : Ce module n'a JAMAIS accès à la clé secrète.
            Il ne peut donc pas déchiffrer les données patients.

Note sur la moyenne :
  BFV est un schéma sur les entiers (arithmétique modulaire dans Z_t).
  La division n'est pas une opération homomorphe native en BFV.
  Stratégie retenue : le serveur calcule et envoie la SOMME chiffrée,
  et transmet n en clair (méta-donnée non sensible). Le client calcule
  mean = decrypt(sum) // n après déchiffrement local.
"""

import os
import json
from Pyfhel import Pyfhel, PyCtxt

# ── Chemins ──────────────────────────────────────────────────────────────────
KEYS_DIR = os.path.join(os.path.dirname(__file__), "..", "keys")
DATA_DIR  = os.path.join(os.path.dirname(__file__), "..", "data")


def load_public_context() -> Pyfhel:
    """
    Charge uniquement le contexte HE et la clé publique.
    Le serveur ne charge PAS la clé secrète -> impossible de déchiffrer.
    """
    HE = Pyfhel()
    HE.load_context(os.path.join(KEYS_DIR, "context"))
    HE.load_public_key(os.path.join(KEYS_DIR, "pub.key"))
    HE.load_relin_key(os.path.join(KEYS_DIR, "relin.key"))
    print("[Serveur] Contexte et clé publique chargés (clé secrète : NON chargée)")
    return HE


def load_encrypted_data(HE: Pyfhel) -> list:
    """Charge tous les chiffrés patients depuis data/."""
    with open(os.path.join(DATA_DIR, "meta.json")) as f:
        meta = json.load(f)
    n = meta["n_patients"]

    ciphertexts = []
    for i in range(1, n + 1):
        path = os.path.join(DATA_DIR, f"patient_{i:02d}.ctxt")
        ctxt = PyCtxt(pyfhel=HE, fileName=path)
        ciphertexts.append(ctxt)

    print(f"[Serveur] {len(ciphertexts)} chiffrés chargés")
    print(f"[Serveur]   (Le serveur voit uniquement des polynômes chiffrés)")
    return ciphertexts


def compute_homomorphic_stats(HE: Pyfhel, ciphertexts: list) -> None:
    """
    Calcule la somme de façon homomorphe.
    Propriété clé : Enc(a) + Enc(b) = Enc(a + b)

    La moyenne est déléguée au client (division entière après déchiffrement),
    car BFV ne supporte pas la division homomorphe native.
    """
    n = len(ciphertexts)

    # ── Somme homomorphe ─────────────────────────────────────────────────────
    print(f"\n[Serveur] Calcul de la somme homomorphe sur {n} chiffrés...")
    ctxt_sum = ciphertexts[0]
    for ctxt in ciphertexts[1:]:
        ctxt_sum = ctxt_sum + ctxt     # addition sur polynômes chiffrés

    print("[Serveur] Somme calculée (résultat toujours chiffré)")

    # ── Note sur la moyenne ──────────────────────────────────────────────────
    print(f"\n[Serveur] Note : BFV = arithmétique entière modulaire (Z_t)")
    print(f"          Division homomorphe non supportée nativement.")
    print(f"          -> Le serveur transmet la somme chiffrée + n en clair.")
    print(f"          -> Le client calcule mean = sum // {n} après déchiffrement.")

    # On sauvegarde ctxt_sum sous deux noms (sum + mean, même chiffré)
    # Le client divisera par n après déchiffrement pour obtenir la moyenne
    ctxt_sum.save(os.path.join(DATA_DIR, "result_sum.ctxt"))
    ctxt_sum.save(os.path.join(DATA_DIR, "result_mean.ctxt"))

    # Méta-donnée pour la division côté client
    with open(os.path.join(DATA_DIR, "meta.json"), "r") as f:
        meta = json.load(f)
    meta["n_patients_for_mean"] = n
    with open(os.path.join(DATA_DIR, "meta.json"), "w") as f:
        json.dump(meta, f)

    print("\n[Serveur] Résultats chiffrés sauvegardés -> prêts pour le client")
    print("[Serveur]   Le serveur n'a à aucun moment déchiffré les données.")

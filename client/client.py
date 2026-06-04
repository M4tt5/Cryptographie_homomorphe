"""
client.py - Côté client (hôpital local)

Responsabilités :
  - Générer les clés publique/privée (schéma BFV)
  - Chiffrer les données médicales (glycémie des patients)
  - Sauvegarder les données chiffrées pour le serveur
  - Déchiffrer et afficher les résultats reçus du serveur
"""

import os
import json
import numpy as np
from Pyfhel import Pyfhel, PyCtxt

# ── Chemins ──────────────────────────────────────────────────────────────────
KEYS_DIR = os.path.join(os.path.dirname(__file__), "..", "keys")
DATA_DIR  = os.path.join(os.path.dirname(__file__), "..", "data")


# ── Données simulées ──────────────────────────────────────────────────────────
# Glycémie (mg/dL) de 8 patients fictifs
# Valeur normale : 70–100 mg/dL à jeun
PATIENTS = {
    "patient_01": 95,
    "patient_02": 87,
    "patient_03": 110,
    "patient_04": 78,
    "patient_05": 102,
    "patient_06": 91,
    "patient_07": 85,
    "patient_08": 99,
}


def init_context() -> Pyfhel:
    """Initialise Pyfhel avec le schéma BFV et génère les clés."""
    HE = Pyfhel()
    HE.contextGen(
        scheme="bfv",
        n=2**14,      # Taille du polynôme (puissance de 2, sécurité + avec n +)
        t_bits=20,    # Bits du modulus texte clair
        sec=128       # Niveau de sécurité (128 bits)
    )
    HE.keyGen()          # Génère clé publique + clé secrète
    HE.relinKeyGen()     # Clé de relinarisation (nécessaire pour multiplication)
    return HE


def save_keys(HE: Pyfhel) -> None:
    """Sauvegarde les clés sur disque."""
    os.makedirs(KEYS_DIR, exist_ok=True)
    HE.save_context(os.path.join(KEYS_DIR, "context"))
    HE.save_public_key(os.path.join(KEYS_DIR, "pub.key"))
    HE.save_secret_key(os.path.join(KEYS_DIR, "sec.key"))
    HE.save_relin_key(os.path.join(KEYS_DIR, "relin.key"))
    print("[Client] Clés générées et sauvegardées dans keys/")


def encrypt_data(HE: Pyfhel) -> None:
    """Chiffre chaque valeur de glycémie et sauvegarde les chiffrés."""
    os.makedirs(DATA_DIR, exist_ok=True)

    for patient_id, value in PATIENTS.items():
        ctxt = HE.encryptInt(np.array([value]))
        path = os.path.join(DATA_DIR, f"{patient_id}.ctxt")
        ctxt.save(path)

    # Méta-donnée non sensible : nombre de patients
    meta = {"n_patients": len(PATIENTS)}
    with open(os.path.join(DATA_DIR, "meta.json"), "w") as f:
        json.dump(meta, f)

    print(f"[Client]  {len(PATIENTS)} valeurs chiffrées et sauvegardées dans data/")
    print(f"[Client]   (Les valeurs réelles ne quittent jamais ce processus)")


def decrypt_results(HE: Pyfhel) -> None:
    """Charge et déchiffre les résultats calculés par le serveur."""
    sum_path = os.path.join(DATA_DIR, "result_sum.ctxt")

    if not os.path.exists(sum_path):
        print("[Client] Résultats introuvables. Le serveur a-t-il bien été exécuté ?")
        return

    # Charge le chiffré résultat
    ctxt_sum = PyCtxt(pyfhel=HE, fileName=sum_path)

    # Déchiffrement local (seul le client possède la clé secrète)
    result_sum = int(HE.decryptInt(ctxt_sum)[0])

    # Récupère n depuis les méta-données (envoyées en clair par le serveur)
    with open(os.path.join(DATA_DIR, "meta.json")) as f:
        meta = json.load(f)
    n = meta.get("n_patients_for_mean", len(PATIENTS))

    # Division entière côté client (BFV ne supporte pas la division homomorphe)
    result_mean = result_sum // n

    # ── Vérification en clair ────────────────────────────────────────────────
    expected_sum  = sum(PATIENTS.values())
    expected_mean = expected_sum // len(PATIENTS)

    print("\n[Client] ── Résultats déchiffrés ──────────────────────────────")
    print(f"  Somme   des glycémies : {result_sum:>6}  (attendu : {expected_sum})")
    print(f"  Moyenne des glycémies : {result_mean:>6}  (attendu : {expected_mean})")
    print()

    ok_sum  = result_sum  == expected_sum
    ok_mean = result_mean == expected_mean

    if ok_sum and ok_mean:
        print("[Client] Les calculs homomorphes sont CORRECTS !")
    else:
        if not ok_sum:
            print(f"[Client] Somme incorrecte (écart : {result_sum - expected_sum})")
        if not ok_mean:
            print(f"[Client] Moyenne incorrecte (écart : {result_mean - expected_mean})")

    print("[Client] ──────────────────────────────────────────────────────")

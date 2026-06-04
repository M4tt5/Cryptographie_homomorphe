"""
main.py - Orchestration de la simulation client/serveur

Simule le flux complet :
  1. Le client initialise le contexte HE et génère ses clés
  2. Le client chiffre les données médicales
  3. Le serveur charge le contexte + clé publique et effectue les calculs HE
  4. Le client déchiffre les résultats et vérifie leur exactitude

Dans un vrai système, les étapes 2->3 et 3->4 se feraient via réseau (HTTP/gRPC).
Ici, l'échange est simulé par des fichiers dans data/.
"""

import time
from client.client import init_context, save_keys, encrypt_data, decrypt_results
from serveur.server import load_public_context, load_encrypted_data, compute_homomorphic_stats


def separator(title: str) -> None:
    width = 60
    print("\n" + "═" * width)
    print(f"  {title}")
    print("═" * width)


def main():
    print("\n╔══════════════════════════════════════════════════════════╗")
    print("║   Démonstration - Chiffrement Homomorphe (BFV/Pyfhel)    ║")
    print("║   Scénario : calculs statistiques sur données médicales  ║")
    print("╚══════════════════════════════════════════════════════════╝")

    # ── PHASE 1 : Initialisation côté client ─────────────────────────────────
    separator("PHASE 1 - Client : génération des clés")
    t0 = time.time()
    HE_client = init_context()
    save_keys(HE_client)
    print(f"  Temps : {time.time() - t0:.2f}s")

    # ── PHASE 2 : Chiffrement des données ────────────────────────────────────
    separator("PHASE 2 - Client : chiffrement des données patients")
    t0 = time.time()
    encrypt_data(HE_client)
    print(f"  Temps : {time.time() - t0:.2f}s")

    # ── PHASE 3 : Calculs homomorphes côté serveur ───────────────────────────
    separator("PHASE 3 - Serveur : calculs sur données chiffrées")
    t0 = time.time()
    HE_server = load_public_context()          # Pas de clé secrète !
    ciphertexts = load_encrypted_data(HE_server)
    compute_homomorphic_stats(HE_server, ciphertexts)
    print(f"  Temps : {time.time() - t0:.2f}s")

    # ── PHASE 4 : Déchiffrement côté client ──────────────────────────────────
    separator("PHASE 4 - Client : déchiffrement et vérification")
    t0 = time.time()
    decrypt_results(HE_client)
    print(f"  Temps : {time.time() - t0:.2f}s")

    print("\n Simulation terminée.\n")


if __name__ == "__main__":
    main()

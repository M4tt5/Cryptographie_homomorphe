# Chiffrement Homomorphe – Preuve de concept médicale
**8INF874 – Cryptographie | Équipe 11**  
DAVIAUD Matthis | MARTINOLI Joshua | RISSEL Léa

---

## Scénario

Un **client** (hôpital local) chiffre des données médicales de patients (ex. glycémie)
et les envoie à un **serveur** (cloud distant). Le serveur calcule la somme et la moyenne
**directement sur les données chiffrées**, sans jamais voir les valeurs réelles.
Le client récupère les résultats chiffrés et les déchiffre localement.

```
[Client]                        [Serveur]
  │                                 │
  ├─ Génère clés (pub/priv)         │
  ├─ Chiffre les données ──────────►│
  │                                 ├─ Calcule somme/moyenne (HE)
  │◄──────── Résultats chiffrés ────┤
  ├─ Déchiffre les résultats        │
  └─ Vérifie la précision           │
```

---

## Structure du projet

```
crypto_homomorphe/
│
├── client/
│   └── client.py        # Chiffrement, envoi, déchiffrement
│
├── server/
│   └── server.py        # Opérations homomorphes sur données chiffrées
│
├── main.py              # Point d'entrée – orchestre la simulation
├── requirements.txt     # Dépendances Python
├── .gitignore
└── README.md
```

> `keys/` et `data/` sont générés automatiquement au lancement et ignorés par Git.

---

## Installation

### Prérequis
- Python 3.10 ou supérieur
- Un compilateur C++ (déjà présent sur Linux/macOS ; sur Windows : [Visual Studio Build Tools](https://visualstudio.microsoft.com/fr/visual-cpp-build-tools/))

### Mise en place

```bash
# 1. Cloner le dépôt
git clone <url-du-repo>
cd crypto_homomorphe

# 2. Créer et activer un environnement virtuel
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate

# 3. Installer les dépendances
pip install Pyfhel
```

> L'installation de Pyfhel compile du C++ — compter 1 à 2 minutes.

---

## Utilisation

```bash
python main.py
```

Résultat attendu :
```
[Client] ✔ Les calculs homomorphes sont CORRECTS !
  Somme   des glycémies :    747  (attendu : 747)
  Moyenne des glycémies :     93  (attendu : 93)
```

---

## Schéma de chiffrement utilisé

**BFV (Brakerski/Fan-Vercauteren)** – adapté aux entiers, idéal pour des calculs
statistiques discrets (somme, comptage). Les paramètres clés :

| Paramètre | Valeur | Rôle                                      |
|-----------|--------|-------------------------------------------|
| `n`       | 2¹⁴   | Taille du polynôme (sécurité / capacité)  |
| `t_bits`  | 20     | Bits du modulus texte clair               |
| `sec`     | 128    | Niveau de sécurité en bits                |

---

## Références

- [Pyfhel GitHub](https://github.com/ibarrond/Pyfhel)
- [Microsoft SEAL](https://github.com/microsoft/SEAL)
- [TenSEAL](https://github.com/OpenMined/TenSEAL)

#!/usr/bin/env python3
"""
Script pour créer les colonnes de suivi des indices dans Monday.com
Pour le projet "Liste d'étude"
"""

import os
import sys
import json
import requests
from dotenv import load_dotenv
from typing import List, Dict

# Charger les variables d'environnement
load_dotenv()

MONDAY_API_TOKEN = os.getenv('MONDAY_API_TOKEN')
MONDAY_BOARD_ID = os.getenv('MONDAY_BOARD_ID')
MONDAY_API_URL = "https://api.monday.com/v2"


def check_credentials():
    """Vérifie que les credentials sont configurés"""
    if not MONDAY_API_TOKEN:
        print("❌ Erreur: MONDAY_API_TOKEN n'est pas défini dans le fichier .env")
        print("Veuillez copier .env.example vers .env et remplir vos credentials.")
        sys.exit(1)

    if not MONDAY_BOARD_ID:
        print("❌ Erreur: MONDAY_BOARD_ID n'est pas défini dans le fichier .env")
        print("Veuillez copier .env.example vers .env et remplir vos credentials.")
        sys.exit(1)


def generate_column_definitions() -> List[Dict[str, str]]:
    """
    Génère les définitions de colonnes pour ind0, indA, indB, ..., indZ

    Returns:
        Liste de dictionnaires contenant les définitions de colonnes
    """
    # Template des colonnes pour chaque indice
    column_templates = [
        "Date diffusion ind{index}",
        "Révision ind{index}",
        "Auteur ind{index}",
        "Vérificateur ind{index}",
        "Vérif CA ind{index}",
        "Visa BC ind{index}",
        "Visa Archi ind{index}",
        "Visa MOE ind{index}",
        "Visa MOA ind{index}",
        "Commentaires ind{index}"
    ]

    # Générer la liste des indices: 0, A, B, C, ..., Z
    indices = ['0'] + [chr(i) for i in range(ord('A'), ord('Z') + 1)]

    columns = []
    for index in indices:
        for template in column_templates:
            column_title = template.format(index=index)
            # Générer un ID de colonne basé sur le titre (sans espaces, en minuscules)
            column_id = column_title.lower().replace(' ', '_').replace('é', 'e').replace('è', 'e')

            columns.append({
                'title': column_title,
                'id': column_id,
                'type': 'text'
            })

    return columns


def create_column(board_id: str, column_title: str, column_type: str = 'text') -> bool:
    """
    Crée une colonne dans Monday.com

    Args:
        board_id: ID du board Monday.com
        column_title: Titre de la colonne
        column_type: Type de colonne (par défaut: 'text')

    Returns:
        True si la création a réussi, False sinon
    """
    headers = {
        "Authorization": MONDAY_API_TOKEN,
        "Content-Type": "application/json"
    }

    # Mutation GraphQL pour créer une colonne
    query = """
    mutation ($boardId: ID!, $title: String!, $columnType: ColumnType!) {
        create_column (
            board_id: $boardId,
            title: $title,
            column_type: $columnType
        ) {
            id
            title
            type
        }
    }
    """

    variables = {
        "boardId": board_id,
        "title": column_title,
        "columnType": column_type
    }

    data = {
        "query": query,
        "variables": variables
    }

    try:
        response = requests.post(
            MONDAY_API_URL,
            headers=headers,
            json=data,
            timeout=30
        )
        response.raise_for_status()

        result = response.json()

        # Vérifier s'il y a des erreurs dans la réponse
        if 'errors' in result:
            print(f"  ❌ Erreur: {result['errors']}")
            return False

        if 'data' in result and result['data'].get('create_column'):
            return True
        else:
            print(f"  ❌ Réponse inattendue: {result}")
            return False

    except requests.exceptions.RequestException as e:
        print(f"  ❌ Erreur de connexion: {e}")
        return False


def main():
    """Fonction principale"""
    print("=" * 70)
    print("Création des colonnes pour le projet Liste d'étude - Monday.com")
    print("=" * 70)
    print()

    # Vérifier les credentials
    check_credentials()

    # Générer les définitions de colonnes
    print("📋 Génération des définitions de colonnes...")
    columns = generate_column_definitions()
    print(f"✓ {len(columns)} colonnes à créer (ind0 + indA à indZ)")
    print()

    # Demander confirmation
    print(f"⚠️  Vous allez créer {len(columns)} colonnes dans le board {MONDAY_BOARD_ID}")
    print("   Colonnes par indice: 10")
    print("   Indices: 0, A, B, C, D, E, F, G, H, I, J, K, L, M, N, O, P, Q, R, S, T, U, V, W, X, Y, Z")
    print()
    response = input("Voulez-vous continuer ? (oui/non): ")

    if response.lower() not in ['oui', 'o', 'yes', 'y']:
        print("❌ Opération annulée.")
        sys.exit(0)

    print()
    print("🚀 Création des colonnes en cours...")
    print()

    # Créer chaque colonne
    success_count = 0
    failed_count = 0

    for i, column in enumerate(columns, 1):
        print(f"[{i}/{len(columns)}] Création de '{column['title']}'...", end=' ')

        if create_column(MONDAY_BOARD_ID, column['title'], column['type']):
            print("✓")
            success_count += 1
        else:
            print("✗")
            failed_count += 1

    # Résumé
    print()
    print("=" * 70)
    print("Résumé de l'opération")
    print("=" * 70)
    print(f"✓ Colonnes créées avec succès: {success_count}")
    if failed_count > 0:
        print(f"✗ Colonnes en échec: {failed_count}")
    print()

    if failed_count == 0:
        print("🎉 Toutes les colonnes ont été créées avec succès!")
    else:
        print("⚠️  Certaines colonnes n'ont pas pu être créées.")
        print("   Vérifiez les messages d'erreur ci-dessus.")


if __name__ == "__main__":
    main()

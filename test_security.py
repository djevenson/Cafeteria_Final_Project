import time

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    verify_access_token,
)


def main():

    print("=" * 50)
    print("TEST DE SECURITE - CAFETERIA")
    print("=" * 50)

    password = "Cafe12345!"

    # ======================================
    # TEST 1 : Hachage du mot de passe
    # ======================================

    print("\n1. Test du hachage bcrypt")

    start = time.perf_counter()

    hashed = hash_password(password)

    duration = time.perf_counter() - start

    print(
        "Hash bcrypt valide :",
        hashed.startswith(("$2a$", "$2b$", "$2y$"))
    )

    print(
        "Durée du hachage :",
        round(duration, 2),
        "secondes"
    )

    # ======================================
    # TEST 2 : Bon mot de passe
    # ======================================

    print("\n2. Vérification du bon mot de passe")

    start = time.perf_counter()

    result = verify_password(
        password,
        hashed
    )

    duration = time.perf_counter() - start

    print("Résultat :", result)

    print(
        "Durée :",
        round(duration, 2),
        "secondes"
    )

    # ======================================
    # TEST 3 : Mauvais mot de passe
    # ======================================

    print("\n3. Vérification du mauvais mot de passe")

    start = time.perf_counter()

    result = verify_password(
        "wrong_password",
        hashed
    )

    duration = time.perf_counter() - start

    print("Résultat :", result)

    print(
        "Durée :",
        round(duration, 2),
        "secondes"
    )

    # ======================================
    # TEST 4 : Création du JWT
    # ======================================

    print("\n4. Création du token JWT")

    token = create_access_token(
        user_id=15
    )

    print("Token créé :", bool(token))

    # ======================================
    # TEST 5 : Vérification du JWT
    # ======================================

    print("\n5. Vérification du token JWT")

    user_id = verify_access_token(token)

    print("Utilisateur identifié :", user_id)

    # ======================================
    # TEST 6 : Token invalide
    # ======================================

    print("\n6. Vérification d'un token invalide")

    invalid = verify_access_token(
        "invalid_token"
    )

    print("Résultat :", invalid)

    # ======================================
    # RÉSUMÉ
    # ======================================

    print("\n" + "=" * 50)
    print("FIN DES TESTS")
    print("=" * 50)


if __name__ == "__main__":
    main()
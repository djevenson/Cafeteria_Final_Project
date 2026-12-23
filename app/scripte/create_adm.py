from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.config import settings
from app.core.security import hash_password

from database.connection import SessionLocal

from app.models.user import User


def create_admin():

    db = SessionLocal()

    try:

        # Vérifier si le compte existe déjà
        statement = select(User).where(
            User.username == settings.ADMIN_USERNAME
        )

        existing_user = db.scalar(statement)

        if existing_user:

            print(
                "Un utilisateur avec ce nom existe déjà."
            )

            return

        # Récupérer le mot de passe depuis Settings
        admin_password = (
            settings.ADMIN_PASSWORD.get_secret_value()
        )

        # Hacher le mot de passe
        hashed_password = hash_password(
            admin_password
        )

        # Créer le compte administrateur
        admin = User(
            first_name=settings.ADMIN_FIRST_NAME,
            last_name=settings.ADMIN_LAST_NAME,
            username=settings.ADMIN_USERNAME,
            password_hash=hashed_password,
            balance=0,
            account_type="ADMIN",
            is_active=True,
        )

        db.add(admin)

        db.commit()

        db.refresh(admin)

        print("Administrateur créé avec succès !")
        print("ID :", admin.user_id)
        print("Username :", admin.username)

    except IntegrityError:

        db.rollback()

        print(
            "Erreur : impossible de créer l'administrateur."
        )

    finally:

        db.close()


if __name__ == "__main__":
    create_admin()
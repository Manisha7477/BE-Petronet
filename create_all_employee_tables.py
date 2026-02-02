import os
import importlib
from app.database import Base, engine

# FIX: Import User model FIRST so SQLAlchemy knows the 'users' table
from app.models.UserModel import User


# Folder containing all employee models
MODELS_FOLDER = "app/models/employees_info"


def auto_import_models():
    """
    Dynamically import all Python modules in employees_info folder.
    Ensures that SQLAlchemy discovers every model before table creation.
    """
    print("🔍 Auto-importing employee models...")

    folder_path = MODELS_FOLDER.replace("/", ".")  # convert path → dotted import

    for file in os.listdir(MODELS_FOLDER):
        if file.endswith(".py") and file not in ["__init__.py"]:
            module_name = file[:-3]  # remove .py
            import_path = f"{folder_path}.{module_name}"

            print(f"   ➤ Importing: {import_path}")
            importlib.import_module(import_path)

    print("✅ All models imported.\n")


def create_employee_tables():
    print("\n🚀 Creating all employee-related tables in PostgreSQL...\n")

    # Auto import all models (AFTER user is imported)
    auto_import_models()

    # Create tables safely
    Base.metadata.create_all(bind=engine)

    print("\n🎉 SUCCESS — All employee tables created!")
    print("👉 You can verify them in pgAdmin.\n")


if __name__ == "__main__":
    create_employee_tables()

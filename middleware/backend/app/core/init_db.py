from .database import engine, Base
from .models import Role, User, Permission
from sqlalchemy.orm import Session
from .database import SessionLocal

def init_db():
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    # 1. Create Permissions
    permissions_data = [
        ("view_dashboard", "Accès à la vue d'ensemble"),
        ("manage_users", "Gérer les comptes utilisateurs"),
        ("manage_roles", "Gérer les rôles et permissions"),
        ("create_lot", "Créer un lot de fraises"),
        ("add_harvest", "Ajouter des données de récolte"),
        ("validate_quality", "Valider la qualité des lots"),
        ("group_lots", "Regrouper plusieurs lots"),
        ("create_shipment", "Créer une expédition internationale"),
        ("add_customs_docs", "Ajouter des documents douaniers"),
        ("sign_proof", "Signer une preuve cryptographique"),
        ("scan_qr", "Scanner et voir l'historique")
    ]
    
    all_perms = {}
    for p_name, p_desc in permissions_data:
        perm = db.query(Permission).filter(Permission.name == p_name).first()
        if not perm:
            perm = Permission(name=p_name, description=p_desc)
            db.add(perm)
            db.commit()
            db.refresh(perm)
        all_perms[p_name] = perm

    # 2. Create Roles and Assign Permissions
    roles_data = [
        ("Admin", "Administrateur du système", ["view_dashboard", "manage_users", "manage_roles"]),
        ("Producteur", "Agriculteur / Producteur de fraises", ["view_dashboard", "create_lot", "add_harvest"]),
        ("Cooperative", "Coopérative de collecte et traitement", ["view_dashboard", "validate_quality", "group_lots"]),
        ("Exportateur", "Gestion de l'expédition internationale", ["view_dashboard", "create_shipment", "add_customs_docs"]),
        ("Inspecteur", "Certificateur et contrôle qualité", ["view_dashboard", "sign_proof"]),
        ("Consommateur", "Utilisateur final / Scan QR", ["scan_qr"])
    ]
    
    for r_name, r_desc, r_perms in roles_data:
        role = db.query(Role).filter(Role.name == r_name).first()
        if not role:
            role = Role(name=r_name, description=r_desc)
            db.add(role)
            db.commit()
            db.refresh(role)
        
        # Sync permissions
        role_perms = [all_perms[pn] for pn in r_perms if pn in all_perms]
        role.permissions = role_perms
        db.commit()

    # 3. Seed Admin User
    from .auth import get_password_hash
    admin_email = "admin@trace.com"
    admin_user = db.query(User).filter(User.email == admin_email).first()
    if not admin_user:
        admin_role = db.query(Role).filter(Role.name == "Admin").first()
        new_admin = User(
            email=admin_email,
            hashed_password=get_password_hash("admin123"),
            full_name="System Administrator",
            is_active=True
        )
        if admin_role:
            new_admin.roles.append(admin_role)
        db.add(new_admin)
        db.commit()
        print(f"Admin user created: {admin_email} / admin123")
    else:
        admin_user.hashed_password = get_password_hash("admin123")
        db.commit()
        print(f"Admin user password updated: {admin_email} / admin123")
    
    db.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully with Roles and Permissions!")

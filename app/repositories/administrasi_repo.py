from app.extensions import db
from app.models.administrasi_model import AdministrasiModel


class AdministrasiRepository:

    def get_all(self):
        return AdministrasiModel.query.all()

    def get_by_id(self, admin_id):
        return AdministrasiModel.query.get(admin_id)

    def create(self, data):
        admin = AdministrasiModel(
            nama_pengelola=data["nama_pengelola"],
            kontak=data["kontak"]
        )
        db.session.add(admin)
        db.session.commit()
        return admin

    def update(self, admin, data):
        for key, value in data.items():
            setattr(admin, key, value)

        db.session.commit()
        return admin

    def delete(self, admin):
        db.session.delete(admin)
        db.session.commit()
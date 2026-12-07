
from app.extensions import db
from app.models.analisisdata_model import TanamanModel


class TanamanRepository:

    # READ (membaca) semua data
    def get_all(self):
        return TanamanModel.query.all()

    # READ berdasarkan ID
    def get_by_id(self, tanaman_id):
        return TanamanModel.query.get(tanaman_id)

    # CREATE
    def create(self, data):
        tanaman = TanamanModel(
            lahan_id=data["lahan_id"],
            nama_tanaman=data["nama_tanaman"],
            status_pertumbuhan=data["status_pertumbuhan"]
        )

        db.session.add(tanaman)
        db.session.commit()
        return tanaman

    # UPDATE
    def update(self, tanaman, data):
        for key, value in data.items():
            setattr(tanaman, key, value)

        db.session.commit()
        return tanaman

    # DELETE
    def delete(self, tanaman):
        db.session.delete(tanaman)
        db.session.commit()

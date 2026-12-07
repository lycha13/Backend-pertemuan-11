class TanamanService:
    def __init__(self, repo):
        self.repo = repo

    # READ semua data
    def fetch_all(self):
        tanamans = self.repo.get_all()
        return [t.to_dict() for t in tanamans], 200

    # READ berdasarkan ID
    def get_tanaman_by_id(self, tanaman_id):
        tanaman = self.repo.get_by_id(tanaman_id)

        if not tanaman:
            return {"message": "Data tanaman tidak ditemukan"}, 404

        return tanaman.to_dict(), 200

    # CREATE
    def add_tanaman(self, data):
        errors = {}

        if not data.get("lahan_id"):
            errors["lahan_id"] = "Field lahan_id wajib diisi"

        if not data.get("nama_tanaman"):
            errors["nama_tanaman"] = "Field nama_tanaman wajib diisi"

        if errors:
            return errors, 400

        created = self.repo.create(data)
        return created.to_dict(), 201

    # UPDATE
    def update_tanaman(self, tanaman_id, data):
        tanaman = self.repo.get_by_id(tanaman_id)

        if not tanaman:
            return {"message": "Data tanaman tidak ditemukan"}, 404

        if "nama_tanaman" in data and not data["nama_tanaman"]:
            return {"nama_tanaman": "Nama tanaman tidak boleh kosong"}, 400

        updated = self.repo.update(tanaman, data)
        return updated.to_dict(), 200

    # DELETE
    def delete_tanaman(self, tanaman_id):
        tanaman = self.repo.get_by_id(tanaman_id)

        if not tanaman:
            return {"message": "Data tanaman tidak ditemukan"}, 404

        self.repo.delete(tanaman)
        return {"message": "Data tanaman berhasil dihapus"}, 200
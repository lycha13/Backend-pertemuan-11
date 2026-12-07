class AdministrasiService:
    def __init__(self, repo):
        self.repo = repo

    # READ semua data
    def fetch_all(self):
        admins = self.repo.get_all()
        return [a.to_dict() for a in admins], 200

    # READ berdasarkan ID
    def get_admin_by_id(self, admin_id):
        admin = self.repo.get_by_id(admin_id)

        if not admin:
            return {"message": "Data administrasi tidak ditemukan"}, 404

        return admin.to_dict(), 200

    # CREATE
    def add_admin(self, data):
        if not data.get("nama_pengelola"):
            return {"nama_pengelola": "Field nama_pengelola wajib diisi"}, 400

        created = self.repo.create(data)
        return created.to_dict(), 201

    # UPDATE
    def update_admin(self, admin_id, data):
        admin = self.repo.get_by_id(admin_id)

        if not admin:
            return {"message": "Data administrasi tidak ditemukan"}, 404

        if "nama_pengelola" in data and not data["nama_pengelola"]:
            return {"nama_pengelola": "Nama pengelola tidak boleh kosong"}, 400

        updated = self.repo.update(admin, data)
        return updated.to_dict(), 200

    # DELETE
    def delete_admin(self, admin_id):
        admin = self.repo.get_by_id(admin_id)

        if not admin:
            return {"message": "Data administrasi tidak ditemukan"}, 404

        self.repo.delete(admin)
        return {"message": "Data administrasi berhasil dihapus"}, 200
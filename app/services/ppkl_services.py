class LahanService:
    def __init__(self, repo):
        self.repo = repo

    # READ semua data
    def fetch_all(self):
        lahans = self.repo.get_all()
        return [l.to_dict() for l in lahans], 200

    # READ berdasarkan ID
    def get_lahan_by_id(self, lahan_id):
        lahan = self.repo.get_by_id(lahan_id)

        if not lahan:
            return {"message": "Data lahan tidak ditemukan"}, 404

        return lahan.to_dict(), 200

    # CREATE
    def add_lahan(self, data):
        if not data:
            return {"body": "Payload kosong"}, 400

        name = data.get("name") or data.get("nama_lahan")
        location = data.get("location") or data.get("lokasi")
        desc = data.get("desc") or data.get("keterangan") or data.get("luas_lahan")

        errors = {}
        if not name:
            errors["name"] = "Field name / nama_lahan wajib diisi"
        if not location:
            errors["location"] = "Field location / lokasi wajib diisi"

        if errors:
            return errors, 400

        payload = {
            "name": name,
            "location": location,
            "desc": str(desc) if desc is not None and desc != "" else None,
        }

        created = self.repo.create(payload)
        return created.to_dict(), 201

    # UPDATE
    def update_lahan(self, lahan_id, data):
        lahan = self.repo.get_by_id(lahan_id)

        if not lahan:
            return {"message": "Data lahan tidak ditemukan"}, 404

        if not data:
            return {"body": "Payload kosong"}, 400

        update_data = {}
        if "name" in data or "nama_lahan" in data:
            name_val = data.get("name") if "name" in data else data.get("nama_lahan")
            if not name_val:
                return {"name": "Nama lahan tidak boleh kosong"}, 400
            update_data["name"] = name_val

        if "location" in data or "lokasi" in data:
            loc_val = data.get("location") if "location" in data else data.get("lokasi")
            if not loc_val:
                return {"location": "Lokasi lahan tidak boleh kosong"}, 400
            update_data["location"] = loc_val

        if "desc" in data or "keterangan" in data or "luas_lahan" in data:
            desc_val = (
                data.get("desc")
                if "desc" in data
                else (data.get("keterangan") if "keterangan" in data else data.get("luas_lahan"))
            )
            update_data["desc"] = str(desc_val) if desc_val is not None and desc_val != "" else None

        updated = self.repo.update(lahan, update_data)
        return updated.to_dict(), 200

    # DELETE
    def delete_lahan(self, lahan_id):
        lahan = self.repo.get_by_id(lahan_id)

        if not lahan:
            return {"message": "Data lahan tidak ditemukan"}, 404

        self.repo.delete(lahan)
        return {"message": "Data lahan berhasil dihapus"}, 200
from marshmallow import EXCLUDE, Schema, ValidationError, fields, validate, validates


class LahanSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    name = fields.Str(
        required=True,
        validate=validate.Length(
            min=3,
            max=100,
            error="Nama lahan harus antara 3 hingga 100 karakter."
        ),
        error_messages={"required": "Field name wajib diisi."}
    )
    location = fields.Str(
        required=True,
        validate=validate.Length(
            min=3,
            max=150,
            error="Lokasi harus antara 3 hingga 150 karakter."
        ),
        error_messages={"required": "Field location wajib diisi."}
    )
    desc = fields.Str(required=False, allow_none=True, load_default=None)

    @validates("name")
    def validate_lahan_name(self, value, **kwargs):
        if value.strip().lower() in {"test", "testing", "lahan"}:
            raise ValidationError(f"Nama lahan '{value}' terlalu umum, gunakan nama spesifik.")


class TanamanSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    lahan_id = fields.Int(
        required=True,
        validate=validate.Range(min=1, error="lahan_id harus berupa bilangan bulat positif."),
        error_messages={
            "required": "Field lahan_id wajib diisi.",
            "invalid": "lahan_id harus berupa angka."
        }
    )
    nama_tanaman = fields.Str(
        required=True,
        validate=validate.Length(
            min=2,
            max=100,
            error="Nama tanaman harus antara 2 hingga 100 karakter."
        ),
        error_messages={"required": "Field nama_tanaman wajib diisi."}
    )
    status_pertumbuhan = fields.Str(
        load_default="Sehat",
        validate=validate.OneOf(
            ["Sehat", "Perlu Perawatan", "Siap Panen", "Layu", "Panen"],
            error="Status pertumbuhan tidak valid."
        )
    )


class AdministrasiSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    nama_pengelola = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=100, error="Nama pengelola minimal 3 karakter."),
        error_messages={"required": "Field nama_pengelola wajib diisi."}
    )
    kontak = fields.Str(
        required=True,
        validate=validate.Regexp(
            r'^[0-9+\-\s]{8,20}$',
            error="Kontak harus berupa nomor telepon valid (8–20 digit/karakter)."
        ),
        error_messages={"required": "Field kontak wajib diisi."}
    )


class MongoLogSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    user_id = fields.Str(
        required=True,
        validate=validate.Length(
            min=2,
            max=50,
            error="Field user_id harus antara 2 hingga 50 karakter."
        ),
        error_messages={"required": "Field user_id wajib diisi."}
    )
    action = fields.Str(
        required=True,
        validate=[
            validate.Length(
                min=3,
                max=60,
                error="Field action harus antara 3 hingga 60 karakter."
            ),
            validate.Regexp(
                r'^[A-Z0-9_]+$',
                error="Field action hanya boleh berisi huruf kapital, angka, dan underscore."
            )
        ],
        error_messages={"required": "Field action wajib diisi."}
    )

    @validates("action")
    def validate_forbidden_action(self, value, **kwargs):
        if value.upper() in {"DROP_DB", "DROP_COLLECTION", "DELETE_ALL"}:
            raise ValidationError(f"Action '{value}' tidak diizinkan dicatat sebagai log aktivitas.")
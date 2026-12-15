from marshmallow import Schema, fields, validate


class UserSchema(Schema):
    id = fields.Int(dump_only=True)
    username = fields.Str(required=True, validate=validate.Length(min=1))


class TransactionSchema(Schema):
    id = fields.Int(dump_only=True)
    amount = fields.Float(
        required=True,
        validate=validate.Range(min=0, min_inclusive=False),
    )
    category = fields.Str(required=True, validate=validate.Length(min=1))
    description = fields.Str(allow_none=True)
    transaction_type = fields.Str(
        load_default="expense",
        validate=validate.OneOf(["income", "expense"]),
    )
    transaction_date = fields.Date()
    user_id = fields.Int(dump_only=True)


user_schema = UserSchema()
transaction_schema = TransactionSchema()
transactions_schema = TransactionSchema(many=True)
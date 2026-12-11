from datetime import date
import json


def encode_settings(settings):
    return {key: value.isoformat() if isinstance(value, date) else value for key, value in settings.items()}


def decode_settings(settings):
    return {
        key: date.fromisoformat(value) if key in {"start_date", "end_date"} else value
        for key, value in settings.items()
    }


def write_statement(owner, name, settings, revision):
    payload = json.dumps(encode_settings(settings), allow_nan=False)
    if revision is None:
        return (
            "INSERT INTO public.backtest_presets (owner_id, name, settings) VALUES (%s, %s, %s::jsonb) "
            "ON CONFLICT (owner_id, name) DO NOTHING RETURNING revision",
            (owner, name, payload),
        )
    return (
        "UPDATE public.backtest_presets SET settings = %s::jsonb, revision = nextval('public.backtest_preset_revision') "
        "WHERE owner_id = %s AND name = %s AND revision = %s RETURNING revision",
        (payload, owner, name, revision),
    )


class PresetStore:
    def __init__(self, dsn, owner):
        self.dsn = dsn
        self.owner = owner

    def _execute(self, sql, values, read=False):
        import psycopg

        with psycopg.connect(self.dsn, connect_timeout=5, options="-c statement_timeout=5000") as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT set_config('backtest.owner_id', %s, true)", (self.owner,))
                cursor.execute(sql, values)
                return cursor.fetchall() if read else cursor.rowcount == 1

    def list(self):
        rows = self._execute(
            "SELECT name, settings, revision FROM public.backtest_presets WHERE owner_id = %s ORDER BY name",
            (self.owner,),
            read=True,
        )
        return {name: (decode_settings(settings), revision) for name, settings, revision in rows}

    def save(self, name, settings, revision=None):
        rows = self._execute(*write_statement(self.owner, name, settings, revision), read=True)
        return rows[0][0] if rows else None

    def delete(self, name, revision):
        return self._execute(
            "DELETE FROM public.backtest_presets WHERE owner_id = %s AND name = %s AND revision = %s",
            (self.owner, name, revision),
        )

import logging
import os
import pathlib
import sqlite3

from db_datasets.column_descriptions import load_column_descriptions

logger = logging.getLogger(__name__)


def open_read_only_connection(db_path: str) -> sqlite3.Connection:
    """
    Open an existing SQLite file read-only.

    The path becomes a proper file URI, so characters such as '#', '?' or '%'
    in a folder name cannot point SQLite at another file. A missing file raises
    FileNotFoundError, because SQLite would otherwise create an empty database
    and every later query would fail without a clear cause.
    """
    if not os.path.isfile(db_path):
        raise FileNotFoundError(f"Database file not found: {db_path}")
    wal_path = db_path + "-wal"
    if os.path.isfile(wal_path) and os.path.getsize(wal_path) > 0:
        logger.warning("%s has a non-empty write-ahead log (%s), whose rows a read-only connection does not "
                       "see. Run PRAGMA wal_checkpoint(TRUNCATE) on the database first.", db_path, wal_path)
    # immutable=1 avoids locking issues on network filesystems, and it ignores the write-ahead log
    uri = pathlib.Path(db_path).resolve().as_uri() + "?mode=ro&immutable=1"
    return sqlite3.connect(uri, uri=True)


def quote_identifier(name: str) -> str:
    """Quote an SQLite identifier, doubling any double quote inside it."""
    return '"' + name.replace('"', '""') + '"'


def database_tables(conn: sqlite3.Connection) -> list[str]:
    """The names of the database's tables, in the order of sqlite_master, without SQLite's own sqlite_sequence."""
    return [row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
            if row[0] != "sqlite_sequence"]


# From: https://github.com/AlibabaResearch/DAMO-ConvAI/blob/main/bird/llm/src/gpt_request.py#L44
def nice_look_table(column_names: list, values: list):
    rows = []
    # Determine the maximum width of each column
    widths = [max(len(str(value[i])) for value in values + [column_names]) for i in range(len(column_names))]

    # The header: the column names, each right-aligned to its column's width
    header = ''.join(f'{column.rjust(width)} ' for column, width in zip(column_names, widths))
    # One line per row, each value right-aligned to its column's width
    for value in values:
        row = ''.join(f'{str(v).rjust(width)} ' for v, width in zip(value, widths))
        rows.append(row)
    rows = "\n".join(rows)
    final_output = header + '\n' + rows
    return final_output

def _description_block(cursor: sqlite3.Cursor, table: str, descriptions: dict[str, dict[str, str]]) -> str:
    """The table's column descriptions as an SQL comment, in the table's column order, or '' when it has none."""
    texts = descriptions.get(table.lower(), {})
    if not texts:
        return ""
    columns = [row[1] for row in cursor.execute(f"PRAGMA table_info({quote_identifier(table)})").fetchall()]
    lines = [f"{column}: {texts[column.lower()]}" for column in columns if column.lower() in texts]
    if not lines:
        return ""
    return " \n /* \n Column descriptions: \n " + " \n ".join(lines) + " \n */"


# From: https://github.com/AlibabaResearch/DAMO-ConvAI/blob/main/bird/llm/src/gpt_request.py#L60
def generate_schema_prompt(db_path, num_rows=None):
    """Every table's CREATE TABLE statement, its column descriptions and its first num_rows rows.

    The column descriptions come from the database's database_description/ folder in BIRD's
    format (db_datasets/column_descriptions.py). They form one SQL comment per
    table, between the CREATE TABLE statement and the example rows. A database without the
    folder, such as Spider's, gets the schema prompt of the BIRD baseline unchanged.
    """
    descriptions = load_column_descriptions(os.path.dirname(os.path.abspath(db_path)))
    full_schema_prompt_list = []
    conn = open_read_only_connection(db_path)
    try:
        # Create a cursor object
        cursor = conn.cursor()

        schemas = {}
        for table in database_tables(conn):
            cursor.execute(
                "SELECT sql FROM sqlite_master WHERE type='table' AND name=?",
                (table,)
            )
            create_prompt = cursor.fetchone()[0] + _description_block(cursor, table, descriptions)
            schemas[table] = create_prompt
            if num_rows:
                cur_table = table
                # Always quote table names to handle reserved words and special characters
                quoted_table = quote_identifier(cur_table)

                cursor.execute(f"SELECT * FROM {quoted_table} LIMIT ?", (num_rows,))
                column_names = [description[0] for description in cursor.description]
                values = cursor.fetchall()
                rows_prompt = nice_look_table(column_names=column_names, values=values)
                verbose_prompt = "/* \n {} example rows: \n SELECT * FROM {} LIMIT {}; \n {} \n */".format(num_rows, quoted_table, num_rows, rows_prompt)
                schemas[table] = "{} \n {}".format(create_prompt, verbose_prompt)

        for k, v in schemas.items():
            full_schema_prompt_list.append(v)

        schema_prompt = "\n\n".join(full_schema_prompt_list)
        return schema_prompt
    finally:
        conn.close()

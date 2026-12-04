import os
import re
from datetime import datetime

import pyodbc
from flask import current_app


def _database_settings():
	database_config = current_app.config["database"]
	connection_string_env = database_config["connection_string_env"]
	connection_string = os.environ.get(connection_string_env) or database_config.get("connection_string")
	if not connection_string:
		raise RuntimeError(f"Configure a SQL Server connection string or set {connection_string_env}.")

	tables = {
		"melding": database_config["table"],
		"categorie": database_config["category_table"],
		"status": database_config["status_table"],
	}
	for table in tables.values():
		if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)?", table):
			raise ValueError("A configured database table name is invalid.")
	return connection_string, tables


def _lookup_values(cursor, table, values):
	cursor.execute(f"UPDATE {table} SET actief = 0")
	for value in dict.fromkeys(item.strip() for item in values if isinstance(item, str) and item.strip()):
		cursor.execute(f"SELECT id FROM {table} WHERE naam = ?", value)
		row = cursor.fetchone()
		if row:
			cursor.execute(f"UPDATE {table} SET actief = 1 WHERE id = ?", row[0])
		else:
			cursor.execute(f"INSERT INTO {table} (naam, actief) VALUES (?, 1)", value)


def initialize_database():
	connection_string, tables = _database_settings()
	connection = pyodbc.connect(connection_string)
	try:
		cursor = connection.cursor()
		category_table = tables["categorie"]
		status_table = tables["status"]
		melding_table = tables["melding"]
		cursor.execute(f"""
			IF OBJECT_ID(N'{category_table}', N'U') IS NULL
			CREATE TABLE {category_table} (
				id INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
				naam NVARCHAR(100) NOT NULL UNIQUE,
				actief BIT NOT NULL DEFAULT 1
			)
		""")
		cursor.execute(f"""
			IF OBJECT_ID(N'{status_table}', N'U') IS NULL
			CREATE TABLE {status_table} (
				id INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
				naam NVARCHAR(50) NOT NULL UNIQUE,
				actief BIT NOT NULL DEFAULT 1
			)
		""")
		cursor.execute(f"""
			IF OBJECT_ID(N'{melding_table}', N'U') IS NULL
			CREATE TABLE {melding_table} (
				id INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
				probleem NVARCHAR(255) NOT NULL,
				beschrijving NVARCHAR(MAX) NOT NULL,
				categorie_id INT NOT NULL,
				status_id INT NOT NULL,
				prioriteit NVARCHAR(50) NOT NULL,
				oplossing NVARCHAR(MAX) NOT NULL,
				datum DATETIME2 NOT NULL,
				CONSTRAINT FK_melding_categorie FOREIGN KEY (categorie_id) REFERENCES {category_table}(id),
				CONSTRAINT FK_melding_status FOREIGN KEY (status_id) REFERENCES {status_table}(id)
			)
		""")
		choices = current_app.config.get("choices", {})
		_lookup_values(cursor, category_table, choices.get("categories", []))
		_lookup_values(cursor, status_table, choices.get("statuses", []))
		connection.commit()
	except Exception:
		connection.rollback()
		raise
	finally:
		connection.close()


def get_options():
	connection_string, tables = _database_settings()
	connection = pyodbc.connect(connection_string)
	try:
		cursor = connection.cursor()
		options = {}
		for key, table in (("categories", tables["categorie"]), ("statuses", tables["status"])):
			cursor.execute(f"SELECT id, naam FROM {table} WHERE actief = 1 ORDER BY id")
			options[key] = [{"id": row[0], "naam": row[1]} for row in cursor.fetchall()]
		return options
	finally:
		connection.close()


def save_melding(probleem, beschrijving, categorie_id, status_id, prioriteit, oplossing, datum):
	connection_string, tables = _database_settings()
	connection = pyodbc.connect(connection_string)
	try:
		cursor = connection.cursor()
		cursor.execute(
			f"""
			INSERT INTO {tables['melding']} (probleem, beschrijving, categorie_id, status_id, prioriteit, oplossing, datum)
			VALUES (?, ?, ?, ?, ?, ?, ?)
			""",
			probleem, beschrijving, categorie_id, status_id, prioriteit, oplossing, datum
		)
		connection.commit()
	except Exception:
		connection.rollback()
		raise
	finally:
		connection.close()


def _melding_query():
	_, tables = _database_settings()
	return f"""
		SELECT m.id, m.probleem, m.beschrijving, m.categorie_id, c.naam AS categorie,
			m.status_id, s.naam AS status, m.prioriteit, m.oplossing, m.datum
		FROM {tables['melding']} AS m
		JOIN {tables['categorie']} AS c ON c.id = m.categorie_id
		JOIN {tables['status']} AS s ON s.id = m.status_id
	"""


def get_melding(melding_id):
	connection_string, _ = _database_settings()
	connection = pyodbc.connect(connection_string)
	try:
		cursor = connection.cursor()
		cursor.execute(_melding_query() + " WHERE m.id = ?", melding_id)
		row = cursor.fetchone()
		if row is None: 
			return None
		columns = [column[0] for column in cursor.description]
		melding = dict(zip(columns, row))
		if isinstance(melding["datum"], str):
			melding["datum"] = datetime.fromisoformat(melding["datum"])
		return melding
	finally:
		connection.close()


def update_melding(melding_id, probleem, beschrijving, categorie_id, status_id, prioriteit, oplossing):
	connection_string, tables = _database_settings()
	connection = pyodbc.connect(connection_string)
	try:
		cursor = connection.cursor()
		cursor.execute(
			f"""
			UPDATE {tables['melding']}
			SET probleem = ?, beschrijving = ?, categorie_id = ?, status_id = ?, prioriteit = ?, oplossing = ?
			WHERE id = ?
			""",
			probleem, beschrijving, categorie_id, status_id, prioriteit, oplossing, melding_id
		)
		connection.commit()
	except Exception:
		connection.rollback()
		raise
	finally:
		connection.close()


def delete_melding(melding_id):
	connection_string, tables = _database_settings()
	connection = pyodbc.connect(connection_string)
	try:
		cursor = connection.cursor()
		cursor.execute(f"DELETE FROM {tables['melding']} WHERE id = ?", melding_id)
		connection.commit()
	except Exception:
		connection.rollback()
		raise
	finally:
		connection.close()


def get_meldingen(categorie="", status="", prioriteit="", search=""):
	connection_string, _ = _database_settings()
	connection = pyodbc.connect(connection_string)
	try:
		cursor = connection.cursor()
		conditions = []
		parameters = []
		for column, value in (("m.categorie_id", categorie), ("m.status_id", status), ("m.prioriteit", prioriteit)):
			if value:
				conditions.append(f"{column} = ?")
				parameters.append(value)
		if search:
			conditions.append("(m.probleem LIKE ? OR m.beschrijving LIKE ? OR m.oplossing LIKE ?)")
			search_pattern = f"%{search}%"
			parameters.extend((search_pattern, search_pattern, search_pattern))

		query = _melding_query()
		if conditions:
			query += " WHERE " + " AND ".join(conditions)
		query += " ORDER BY m.datum DESC, m.id DESC"
		cursor.execute(query, *parameters)
		columns = [column[0] for column in cursor.description]
		meldingen = [dict(zip(columns, row)) for row in cursor.fetchall()]
		for melding in meldingen:
			if isinstance(melding["datum"], str):
				melding["datum"] = datetime.fromisoformat(melding["datum"])
		return meldingen
	finally:
		connection.close()
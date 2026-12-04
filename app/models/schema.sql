IF OBJECT_ID(N'dbo.categorie', N'U') IS NULL
BEGIN
	CREATE TABLE dbo.categorie (
		id INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
		naam NVARCHAR(100) NOT NULL UNIQUE,
		actief BIT NOT NULL DEFAULT 1
	);
END;

IF OBJECT_ID(N'dbo.status', N'U') IS NULL
BEGIN
	CREATE TABLE dbo.status (
		id INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
		naam NVARCHAR(50) NOT NULL UNIQUE,
		actief BIT NOT NULL DEFAULT 1
	);
END;

IF OBJECT_ID(N'dbo.melding', N'U') IS NULL
BEGIN
	CREATE TABLE dbo.melding (
		id INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
		probleem NVARCHAR(255) NOT NULL,
		beschrijving NVARCHAR(MAX) NOT NULL,
		categorie_id INT NOT NULL,
		status_id INT NOT NULL,
		prioriteit NVARCHAR(50) NOT NULL,
		oplossing NVARCHAR(MAX) NOT NULL,
		datum DATETIME2 NOT NULL,
		CONSTRAINT FK_melding_categorie FOREIGN KEY (categorie_id) REFERENCES dbo.categorie(id),
		CONSTRAINT FK_melding_status FOREIGN KEY (status_id) REFERENCES dbo.status(id)
	);
END;

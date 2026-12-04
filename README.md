# Meldingen-en-Kennisplatform
Web applicatie voor het bewaren van eerder voorkomen problemen en oplossingen.

## Portable Windows versie

Een Windows-build die Python en de Python-pakketten meelevert, wordt als
ZIP-artifact gemaakt. Start op GitHub de workflow **Build portable Windows app**
via **Actions**, wacht tot deze klaar is en download het artifact
**Meldingen-en-Kennisplatform-portable**. Pak het ZIP-bestand uit en start
`Meldingen-en-Kennisplatform.exe`; de applicatie opent vervolgens in de browser.

Op de andere pc hoeft Python niet geïnstalleerd te zijn. De applicatie gebruikt
wel SQL Server: de pc moet toegang hebben tot de geconfigureerde database en
een compatibele Microsoft SQL Server ODBC-driver geïnstalleerd hebben. Sluit
het terminalvenster om de applicatie te stoppen.

Om lokaal een ZIP te bouwen, installeer eerst `requirements.txt` en PyInstaller
in een Python-omgeving en voer `.\build_portable.ps1` uit in PowerShell. Het
resultaat staat in `dist\Meldingen-en-Kennisplatform-portable.zip`.

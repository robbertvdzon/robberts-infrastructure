# Databaseonderzoek door Robberts assistent

De backend krijgt een eigen PostgreSQL-account `ra_inspector`, geen beheeraccount of
gedeelde gebruikerslogin. Alleen de expliciet ingerichte productiedatabases staan in
`RA_INSPECTION_DATABASES_JSON`. Het gearchiveerde `pf_legacy_prod` en platformdatabase
`postgres` zijn niet opgenomen. TLS `verify-full` controleert zowel CA als servicenaam.

De eerste inrichting bevat uitsluitend twee metadataweergaven per database:

- `assistant_read.tables`: schemanamen, tabelnamen, geschatte rijen/dode rijen en analysetijden.
- `assistant_read.columns`: kolomnamen, types en nullability; geen defaults of celinhoud.

Hiermee kan ChatGPT de databaseopbouw en statistieken bekijken. **Zakelijke tabelrijen zijn
nog niet vrijgegeven.** Functies zoals bankzoeken, facturen en HKH-aanvragen gebruiken hun
getypeerde app-API. Voor aanvullend databaseonderzoek voegen we een concrete, beoordeelde
weergave toe met de benodigde kolommen. Geen blanket SELECT op alle huidige/toekomstige
tabellen, geen SQL- of shelltool voor het model, geen toegang tot tokens/sessies/credentials.

Het account is NOSUPERUSER/NOCREATEDB/NOCREATEROLE/NOINHERIT/NOREPLICATION, maximaal vier
verbindingen, default read-only, statement timeout vijf seconden en lock timeout één seconde.
De backend opent bovendien expliciet read-only transacties en rolt ze altijd terug, met
vaste gequote identifiers, een tabelallowlist, parameterbinding en uitvoerlimieten. De HBA-regel
vereist SSL plus SCRAM. De PostgreSQL-server wordt voor deze wijziging niet herstart; alleen
zijn HBA-configuratie wordt herladen. PUBLIC-rechten op systeemmetadata blijven PostgreSQL-
standaardgedrag; deze API biedt geen willekeurige SQL-uitvoering aan.

`tools/provision-assistant-readonly.py` toont standaard uitsluitend het plan. `--apply` is een
beheerdersactie: controleert exact cluster, bestaande rol en schemas, maakt nieuwe credentials
in geheugen, slaat uitsluitend een Sealed Secret op en maakt de twee views plus minimale grants.
Het wijzigt geen appgegevens of bestaande gebruikers. Herhaald uitvoeren weigert bestaande rol
of schema: credentialrotatie gebeurt nooit stilzwijgend. De server krijgt een SCRAM-verifier;
plaintext wachtwoord gaat alleen versleuteld naar de assistentbackend. Geen credentials in Git,
terminaluitvoer of Runtime-jobs.

Dit is een eenmalige, versievaste provisioningstap, geen automatische startupmigratie in een app.
Bij gedeeltelijke fout de rol/views onderzoeken voordat opnieuw wordt ingericht. Intrekken:
backendsecret verwijderen, HBA-regel intrekken/herladen en login op de eigen rol uitschakelen;
verwijder alleen de eigen `assistant_read`-schemas na controle. Appschemas blijven ongemoeid.

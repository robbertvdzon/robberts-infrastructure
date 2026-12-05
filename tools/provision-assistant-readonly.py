#!/usr/bin/env python3
"""Eenmalig beperkt metadata-leesaccount; geen appdata, bestaande gebruikers of wachtwoorden wijzigen."""
import argparse
import base64
import hashlib
import hmac
import json
from pathlib import Path
import secrets
import subprocess

DATABASES = ['ar_prod','fact_prod','hkh_autopilot_prod','hkh_prod','mch_prod','pf_prod','pvdd_prod','sf_prod']
ROLE = 'ra_inspector'
CLUSTER = 'https://api.sno.lab.vdzon.com:6443'
VIEWS = '''CREATE SCHEMA assistant_read;
REVOKE ALL ON SCHEMA assistant_read FROM PUBLIC;
CREATE VIEW assistant_read.tables WITH (security_barrier=true) AS
SELECT schemaname::text AS schema_name, relname::text AS table_name,
n_live_tup AS estimated_rows, n_dead_tup AS estimated_dead_rows,
last_analyze, last_autoanalyze
FROM pg_stat_user_tables WHERE schemaname NOT IN ('assistant_read','pg_catalog','information_schema');
CREATE VIEW assistant_read.columns WITH (security_barrier=true) AS
SELECT n.nspname::text AS schema_name, c.relname::text AS table_name, a.attname::text AS column_name,
pg_catalog.format_type(a.atttypid,a.atttypmod) AS data_type, a.attnotnull AS not_null
FROM pg_attribute a JOIN pg_class c ON c.oid=a.attrelid JOIN pg_namespace n ON n.oid=c.relnamespace
WHERE a.attnum>0 AND NOT a.attisdropped AND c.relkind IN ('r','p','v','m')
AND n.nspname NOT LIKE 'pg_%' AND n.nspname NOT IN ('information_schema','assistant_read');
GRANT USAGE ON SCHEMA assistant_read TO ra_inspector;
GRANT SELECT ON assistant_read.tables,assistant_read.columns TO ra_inspector;
'''


def run(args, data=None):
    p = subprocess.run(args, input=data, capture_output=True)
    if p.returncode: raise SystemExit('Beheerstap mislukt; geen SQL/credentials gelogd. Controleer account en metadata-schema vóór opnieuw uitvoeren.')
    return p.stdout


def psql(database, sql):
    return run(['oc','exec','-i','-n','postgres-production','postgres-0','-c','postgres','--',
        'psql','-X','-q','-U','postgres','-d',database,'-v','ON_ERROR_STOP=1','-At'], sql.encode()).decode().strip()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--apply',action='store_true');parser.add_argument('--sealed-output',type=Path)
    args=parser.parse_args()
    print(json.dumps({'cluster':CLUSTER,'role':ROLE,'databases':DATABASES,'views':['assistant_read.tables','assistant_read.columns'],
        'appData':False,'futureTableDataGrants':False}))
    if not args.apply:return
    if not args.sealed_output or args.sealed_output.exists():raise SystemExit('Geef een nieuwe --sealed-output op; bestaande credentials worden niet vervangen')
    if run(['oc','whoami','--show-server']).decode().strip()!=CLUSTER:raise SystemExit('Verkeerd cluster')
    existing=psql('postgres',"BEGIN READ ONLY;SELECT count(*) FROM pg_roles WHERE rolname='ra_inspector';COMMIT;")
    if existing!='0':raise SystemExit('Account bestaat al; geen impliciete credentialrotatie')
    for db in DATABASES:
        if psql(db,"BEGIN READ ONLY;SELECT count(*) FROM pg_namespace WHERE nspname='assistant_read';COMMIT;")!='0':raise SystemExit('Metadata-schema bestaat al; eerst onderzoeken')
    password=secrets.token_urlsafe(40);salt=secrets.token_bytes(16);iterations=4096
    salted=hashlib.pbkdf2_hmac('sha256',password.encode(),salt,iterations)
    stored=hashlib.sha256(hmac.new(salted,b'Client Key','sha256').digest()).digest()
    server=hmac.new(salted,b'Server Key','sha256').digest();b64=lambda b:base64.b64encode(b).decode()
    verifier='SCRAM-SHA-256$'+str(iterations)+':'+b64(salt)+'$'+b64(stored)+':'+b64(server)
    config=[{'name':db,'url':'jdbc:postgresql://postgres.postgres-production.svc:5432/'+db+'?sslmode=verify-full&sslrootcert=/etc/internal-api-ca/postgres-ca.pem&connectTimeout=5&socketTimeout=10',
        'user':ROLE,'password':password,'tables':['assistant_read.tables','assistant_read.columns']} for db in DATABASES]
    secret={'apiVersion':'v1','kind':'Secret','metadata':{'name':'robberts-assistent-inspection','namespace':'robberts-assistent'},'type':'Opaque',
        'stringData':{'RA_INSPECTION_DATABASES_JSON':json.dumps(config,separators=(',',':'))}}
    sealed=run(['kubeseal','--controller-namespace','kube-system','--controller-name','sealed-secrets-controller','--format','yaml'],json.dumps(secret).encode())
    args.sealed_output.write_bytes(sealed)
    psql('postgres',"BEGIN;CREATE ROLE ra_inspector LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION CONNECTION LIMIT 4 PASSWORD '"+verifier+"';ALTER ROLE ra_inspector SET default_transaction_read_only=on;ALTER ROLE ra_inspector SET statement_timeout='5s';ALTER ROLE ra_inspector SET lock_timeout='1s';ALTER ROLE ra_inspector SET idle_in_transaction_session_timeout='10s';COMMIT;")
    for db in DATABASES:
        psql(db,'BEGIN;SET LOCAL default_transaction_read_only=off;'+VIEWS+'GRANT CONNECT ON DATABASE '+db+' TO ra_inspector;COMMIT;')
        print(db+': metadataweergaven ingericht')
    print('Alleen versleutelde backendconfig opgeslagen; pas de expliciete pg_hba-regel via GitOps toe en herlaad de configuratie.')


if __name__=='__main__':main()

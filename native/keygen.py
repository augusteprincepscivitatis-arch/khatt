# Builds the APK signing keystore deterministically from the secret KHATT_SEED.
# Same seed -> byte-identical certificate on every CI run, so each new APK installs
# as an update. The seed lives only in the repository's Actions secrets.
import hashlib, os, sys, datetime
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.serialization import pkcs12
from cryptography.hazmat.primitives.asymmetric.rsa import (RSAPrivateNumbers, RSAPublicNumbers,
    rsa_crt_iqmp, rsa_crt_dmp1, rsa_crt_dmq1)
seed=os.environ['KHATT_SEED'].strip().encode()
if len(seed)<16: sys.exit('KHATT_SEED is too short (min. 16 characters)')
ctr=0
def rnd(n):
    global ctr; out=b''
    while len(out)<n:
        out+=hashlib.sha512(b'khatt-apk-key|'+seed+b'|'+str(ctr).encode()).digest(); ctr+=1
    return out[:n]
SMALL=[p for p in range(3,2000) if all(p%d for d in range(2,int(p**.5)+1))]
def is_prime(n):
    if any(n%p==0 for p in SMALL): return n in SMALL
    d,s=n-1,0
    while d%2==0: d//=2; s+=1
    for _ in range(48):
        a=2+int.from_bytes(rnd(128),'big')%(n-3); x=pow(a,d,n)
        if x in (1,n-1): continue
        for _ in range(s-1):
            x=pow(x,2,n)
            if x==n-1: break
        else: return False
    return True
def prime(bits):
    while True:
        c=int.from_bytes(rnd(bits//8),'big')|(3<<(bits-2))|1
        if (c-1)%65537 and is_prime(c): return c
p=prime(1536); q=prime(1536)
if p<q: p,q=q,p
e=65537; d=pow(e,-1,(p-1)*(q-1)); n=p*q
key=RSAPrivateNumbers(p,q,d,rsa_crt_dmp1(d,p),rsa_crt_dmq1(d,q),rsa_crt_iqmp(p,q),RSAPublicNumbers(e,n)).private_key()
name=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'Khatt'),x509.NameAttribute(NameOID.COUNTRY_NAME,'DE')])
cert=(x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
      .serial_number((int.from_bytes(hashlib.sha256(b'khatt-serial|'+seed).digest()[:16],'big')>>1)|1)
      .not_valid_before(datetime.datetime(2026,1,1,tzinfo=datetime.timezone.utc))
      .not_valid_after(datetime.datetime(2076,1,1,tzinfo=datetime.timezone.utc))
      .sign(key,hashes.SHA256()))
out,pw=sys.argv[1],os.environ['KHATT_KEYSTORE_PASS'].encode()
open(out,'wb').write(pkcs12.serialize_key_and_certificates(b'khatt',key,cert,None,serialization.BestAvailableEncryption(pw)))
print('certificate SHA-256', cert.fingerprint(hashes.SHA256()).hex()[:16]+'…')

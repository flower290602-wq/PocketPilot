"""Generate a local, self-signed server certificate. Keep its private key private."""
import argparse
import datetime as dt
import ipaddress
from pathlib import Path
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("ip")
a = p.parse_args()
ip = ipaddress.ip_address(a.ip)
path = Path("tls")
path.mkdir(exist_ok=True)
if (path / "key.pem").exists() or (path / "cert.pem").exists():
    p.error("Existing certificate files; move them before generating new ones")
key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, str(ip))])
now = dt.datetime.now(dt.timezone.utc)
cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
        .serial_number(x509.random_serial_number()).not_valid_before(now-dt.timedelta(minutes=5))
        .not_valid_after(now+dt.timedelta(days=30)).add_extension(x509.SubjectAlternativeName([x509.IPAddress(ip)]), critical=False)
        .add_extension(x509.BasicConstraints(ca=False,path_length=None),critical=True)
        .sign(key,hashes.SHA256()))
with (path / "key.pem").open("xb") as f:
    f.write(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
try: (path / "key.pem").chmod(0o600)
except OSError: pass
(path / "cert.pem").write_bytes(cert.public_bytes(serialization.Encoding.PEM))
print("Certificate SHA-256:", cert.fingerprint(hashes.SHA256()).hex(':').upper())
print("Verify the certificate on your phone using a trusted method before connecting. Never publish tls/key.pem.")

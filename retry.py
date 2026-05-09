import subprocess
import time
import datetime
import json

# YOUR DETAILS
USER_OCID = "ocid1.user.oc1..aaaaaaaaz24igwbbq37l24c2x22tfzonaxx53pqk7ikrqurxprabvpsx7o5a"
TENANCY_OCID = "ocid1.tenancy.oc1..aaaaaaaafmkyeoeignazhoyvihrbbwr3ypqz5osxtjwhr7z2egpb3ky5y2sa"
SUBNET_ID = "ocid1.subnet.oc1.ap-hyderabad-1.aaaaaaaapb53g6fnmdtlt6vbbtbkjqq46xobj7ymtlglqvaombbaa6zvl64q"
IMAGE_ID = "ocid1.image.oc1.ap-hyderabad-1.aaaaaaaaqkushqsrkkiinw54mregtqje64j2zkfwfd75k3fi2pwksdjfqx5q"
OCPUS = 2
MEMORY = 12

ADS = [
    "Lnib:AP-HYDERABAD-1-AD-1"
]

def log(msg):
    print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}", flush=True)

def try_create(ad):
    log(f"Trying {ad}...")
    cmd = [
        "oci", "compute", "instance", "launch",
        "--availability-domain", ad,
        "--compartment-id", TENANCY_OCID,
        "--shape", "VM.Standard.A1.Flex",
        "--shape-config", json.dumps({"ocpus": OCPUS, "memoryInGBs": MEMORY}),
        "--subnet-id", SUBNET_ID,
        "--image-id", IMAGE_ID,
        "--ssh-authorized-keys", SSH_KEY,
        "--assign-public-ip", "true",
        "--display-name", "my-free-instance"
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        log("SUCCESS! Instance created!")
        log(result.stdout)
        return True
    elif "Out of capacity" in result.stderr or "Out of host capacity" in result.stderr or "InternalError" in result.stderr:
        log(f"Out of capacity - will retry in 2 minutes...")
        return False
    elif "Too many requests" in result.stderr:
        log("Rate limited! Waiting 5 minutes...")
        time.sleep(300)
        return False
    else:
        log(f"Error: {result.stderr[:500]}")
        return False

log("Starting OCI auto-retry script...")
log(f"Will try {OCPUS} OCPUs / {MEMORY} GB RAM")
log("Press Ctrl+C to stop\n")

attempt = 1
while True:
    log(f"=== Attempt #{attempt} ===")
    for ad in ADS:
        if try_create(ad):
            log("Done! Check your Oracle Cloud console.")
            exit(0)
        time.sleep(120)
    log("Waiting 2 minutes before next attempt...\n")
    time.sleep(120)
    attempt += 1
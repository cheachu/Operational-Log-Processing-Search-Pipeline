import os
import json
import random
import datetime
import pandas as pd
from faker import Faker
import uuid


fake = Faker()

# Configuration
NUM_RECORDS = 100000

SERVICES = [
    "auth-service",
    "payment-api",
    "inventory-db",
    "frontend-gateway",
    "analytics-worker"
]

LOG_LEVELS = ["INFO", "WARN", "ERROR", "CRITICAL"]

INFO_MESSAGES = [
    "User authentication successful.",
    "Database connection established.",
    "Cache refreshed successfully.",
    "API request processed.",
    "Background job completed."
]

WARN_MESSAGES = [
    "CPU threshold exceeded 80%.",
    "Database pool reaching max capacity, latency increasing.",
    "API rate limit approaching for user_id_{id}.",
    "Disk space low on /dev/sda1."
]

ERROR_MESSAGES = [
    "Failed to connect to database at host: {ip}.",
    "User authentication failed: Invalid token.",
    "Payment gateway timed out after 5000ms.",
    "InternalServerError: NullReferenceException in request controller.",
    "FileSystemError: Permission denied for writing to /var/log."
]

CRITICAL_MESSAGES = [
    "Database cluster unavailable.",
    "Service outage detected.",
    "Memory exhaustion causing worker termination.",
    "Critical dependency unreachable.",
    "System-wide failure impacting all requests."
]


def generate_timestamp():
    end = datetime.datetime.now()
    start = end - datetime.timedelta(days=30)

    random_seconds = random.randint(
        0,
        int((end - start).total_seconds())
    )

    timestamp = start + datetime.timedelta(seconds=random_seconds)

    return timestamp.strftime("%Y-%m-%dT%H:%M:%SZ")


def generate_log_entry():
    
    level = random.choices(
        LOG_LEVELS,
        weights=[90, 7, 2.5, 0.5],
        k=1
    )[0]

    service = random.choice(SERVICES)

    client_ip = fake.ipv4()

    entry = {
        "timestamp": generate_timestamp(),
        "request_id": str(uuid.uuid4()),
        "user_id": random.randint(1000, 99999),
        "level": level,
        "service": service,
        "client_ip": client_ip,
    }

    if level == "INFO":
        entry.update({
            "status_code": 200,
            "response_time_ms": random.randint(20, 300),
            "message": random.choice(INFO_MESSAGES)
        })

    elif level == "WARN":
        entry.update({
            "status_code": random.choice([200, 429]),
            "response_time_ms": random.randint(200, 1200),
            "message": random.choice(WARN_MESSAGES).format(
                id=random.randint(1000, 9999)
            )
        })

    elif level == "ERROR":
        entry.update({
            "status_code": random.choice([401, 404, 500, 503]),
            "response_time_ms": random.randint(1000, 5000),
            "message": random.choice(ERROR_MESSAGES).format(
                ip=fake.ipv4()
            )
        })

    else:  
        entry.update({
            "status_code": random.choice([500, 503]),
            "response_time_ms": random.randint(3000, 10000),
            "message": random.choice(CRITICAL_MESSAGES)
        })

    return entry


def main():
    os.makedirs("data", exist_ok=True)

    print(f"Generating {NUM_RECORDS:,} log records...")

    logs = [generate_log_entry() for _ in range(NUM_RECORDS)]

    df = pd.DataFrame(logs)

    # Sort chronologically
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    df = df.sort_values("timestamp").reset_index(drop=True)

    # Convert back to string format
    df["timestamp"] = (
        df["timestamp"]
        .dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    )

    csv_path = "data/operational_logs.csv"
    json_path = "data/operational_logs.json"

    df.to_csv(csv_path, index=False)

    with open(json_path, "w") as f:
        for record in df.to_dict(orient="records"):
            f.write(json.dumps(record) + "\n")

    print(f"CSV saved to: {csv_path}")
    print(f"JSON saved to: {json_path}")

    print("\nLog Level Distribution:")
    print(df["level"].value_counts())


if __name__ == "__main__":
    main()
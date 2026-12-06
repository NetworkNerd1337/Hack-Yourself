# The topology

One service, one database, one port — on purpose. The
attacks in this series are all against the one app,
so the topology is the app.

```mermaid
flowchart LR
    classDef charcoal fill:#1A1A1A,stroke:#C9A86A,color:#F5F1E8
    classDef green fill:#1A1A1A,stroke:#4ADE80,color:#4ADE80
    classDef bronze fill:#1A1A1A,stroke:#C9A86A,color:#C9A86A
    classDef blue fill:#1A1A1A,stroke:#38BDF8,color:#38BDF8
    You[You, on your laptop]:::green --> Shop[VulnMart, 127.0.0.1:8000]:::blue
    Shop --> DB[(SQLite, data/vulnmart.db)]:::bronze
    class You,Shop,DB charcoal
```

## The stack

| Service | Image | Port | What it is |
| --- | --- | --- | --- |
| `web` | built from `services/Dockerfile` | 127.0.0.1:8000 | The shop: FastAPI on Python 3.13 |

The database is a file inside the container's volume,
`vulnmart-data`, mounted at `/data`. The app seeds it
from `data/seed.json` on first start. `docker compose
down -v` wipes it and starts fresh.

## The network

Everything is published on 127.0.0.1 only. The shop is
reachable from your laptop and nowhere else. That is
not an accident: the attacks in these labs are for this
shop, on your own machine, only.

## Outside Docker

You can also run the shop without Docker:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
./run.sh
```

It serves the same app on 127.0.0.1:8000, with its
database in `data/vulnmart.db`. The verify scripts and
the tests do not need Docker at all — they build the
app against an in-memory store.

Next: [Troubleshooting](Troubleshooting)

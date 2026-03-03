from fastapi import FastAPI, HTTPException
import pandas as pd

app = FastAPI(title="IQB Stats API")

# Load data once at startup
IQB_FILE = "https://storage.googleapis.com/mlab-sandbox-iqb-us-central1/cache/v1/20251201T000000Z/20260101T000000Z/downloads_by_country_asn/data.parquet"
df_d = pd.read_parquet(IQB_FILE)


@app.get("/stats/{country}/{asn}")
def get_stats(country: str, asn: int, download: float, latency: float, loss: float):
    _df = df_d[(df_d["country_code"] == country) & (df_d["asn"] == asn)]

    if _df.empty:
        raise HTTPException(status_code=404, detail=f"No data for country={country}, asn={asn}")

    percentiles = [1, 5, 10, 25, 50, 75, 90, 95, 99]
    measurements = {"download": download, "latency": latency, "loss": loss}
    rel_performance = {}

    for m, val in measurements.items():
        for p in percentiles:
            if val > _df[f"{m}_p{p}"].values[0]:
                rel_performance[m] = p

    return rel_performance
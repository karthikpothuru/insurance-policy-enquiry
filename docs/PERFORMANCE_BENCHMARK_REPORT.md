# Phase 1A performance benchmark

Measured Windows 11 and Python 3.13.7 on an Intel64 Family 6 Model 165 host with 31.74 GiB installed RAM. The follow-up observation showed 17,832,484 KiB available. The NVIDIA GeForce RTX 3080 Laptop GPU and Intel UHD Graphics were present. The installed Torch reported CUDA unavailable, so MiniLM ran on CPU. The hardware and available-memory observation was taken after the run.

The benchmark separates fixture models from Gemini 3.5 Flash-Lite and the local real MiniLM. It warms one application boot and one retrieval per backend. Warm startup reuses initialized model clients and rebuilds the index. Cold startup is the first provider initialization per backend in the benchmark process with downloaded model weights already cached. The browser exercise overlapped part of the campaign, so the shared ledger delta is used only for budget enforcement. The standalone cold download evidence is in the validation report.

| Mode | Backend | Measurement | Target ms | n | Median ms | p95 ms | Max ms | Result |
|---|---|---|---:|---:|---:|---:|---:|---|
| offline | chroma | cold application startup | — | 1 | 1374.320 | — | 1374.320 | Observed |
| offline | chroma | ingestion | 5000 | 30 | 128.911 | 149.727 | 152.715 | Pass |
| offline | chroma | semantic retrieval | 500 | 30 | 1.566 | 1.861 | 2.445 | Pass |
| offline | chroma | ordinary turn | 4000 | 40 | 2.843 | 3.739 | 5.106 | Pass |
| offline | chroma | summary turn | — | 10 | 5.890 | — | 7.068 | Observed |
| offline | chroma | sqlite write | 200 | 30 | 2.702 | 3.486 | 4.891 | Pass |
| offline | chroma | sqlite read | 100 | 30 | 0.150 | 0.198 | 0.250 | Pass |
| offline | faiss | cold application startup | — | 1 | 60.764 | — | 60.764 | Observed |
| offline | faiss | ingestion | 5000 | 30 | 18.975 | 21.339 | 28.736 | Pass |
| offline | faiss | semantic retrieval | 500 | 30 | 0.231 | 0.309 | 0.406 | Pass |
| offline | faiss | ordinary turn | 4000 | 40 | 1.219 | 1.749 | 2.632 | Pass |
| offline | faiss | summary turn | — | 10 | 4.701 | — | 5.928 | Observed |
| offline | faiss | sqlite write | 200 | 30 | 3.087 | 4.061 | 6.001 | Pass |
| offline | faiss | sqlite read | 100 | 30 | 0.198 | 0.318 | 0.334 | Pass |
| live | chroma | cold application startup | — | 1 | 14299.570 | — | 14299.570 | Observed |
| live | chroma | ingestion | 5000 | 30 | 950.475 | 1032.735 | 1095.417 | Pass |
| live | chroma | semantic retrieval | 500 | 30 | 9.410 | 12.000 | 12.282 | Pass |
| live | chroma | ordinary turn | 4000 | 8 | 2545.845 | — | 3411.141 | Pass |
| live | chroma | summary turn | — | 2 | 3648.075 | — | 3739.272 | Observed |
| live | chroma | sqlite write | 200 | 30 | 3.015 | 3.919 | 4.210 | Pass |
| live | chroma | sqlite read | 100 | 30 | 0.198 | 0.265 | 0.292 | Pass |
| live | faiss | cold application startup | — | 1 | 2556.279 | — | 2556.279 | Observed |
| live | faiss | ingestion | 5000 | 30 | 759.094 | 845.538 | 898.283 | Pass |
| live | faiss | semantic retrieval | 500 | 30 | 7.200 | 9.662 | 10.857 | Pass |
| live | faiss | ordinary turn | 4000 | 8 | 2637.820 | — | 2852.060 | Pass |
| live | faiss | summary turn | — | 2 | 3378.900 | — | 3602.649 | Observed |
| live | faiss | sqlite write | 200 | 30 | 2.622 | 3.119 | 3.261 | Pass |
| live | faiss | sqlite read | 100 | 30 | 0.144 | 0.200 | 0.232 | Pass |

p95 is reported for at least 20 samples. Small samples use their observed maximum for the target check. Eight ordinary live turns per backend and two live summary turns per backend are smoke-sized samples. All observed target checks passed with zero benchmark failures and timeouts. Live LLM round trips dominate turn time. No latency optimization was introduced that would remove model validation or SQLite persistence.

The machine-readable report contains minima, means, initialization, dataset validation, embedding, index population, query embedding, filter construction, filtered vector search, intent, rewrite, context assembly, output validation, generation and SQLite timings. Filtering inside a backend is included in its filtered-vector search duration.

[Full benchmark data](../evals/reports/performance-benchmark.json)

```powershell
.\.venv\Scripts\python.exe scripts/performance_closure.py
```

Set the approved live environment and shared budget from the [provider report](LIVE_PROVIDER_VERIFICATION_REPORT.md) to add the live configurations.

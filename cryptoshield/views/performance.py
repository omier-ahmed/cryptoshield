import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from core import benchmark
from ui.theme import BRASS, INFO, OK, how_it_works, page, section, style_axes, style_legend

page("Evaluation", "Performance",
     "Every algorithm timed on identical 1 KB, 100 KB and 1 MB inputs on this machine (median of several runs).")

how_it_works("""
* **AES-GCM** runs in hardware (AES-NI instructions) and reaches gigabytes per second.
* **RSA** is about 1,000× slower per operation, so it never encrypts bulk data. The hybrid row shows RSA wrapping one
  AES key plus AES doing the bulk work, which is why its cost barely grows with size.
* **RSA signing** first hashes the data with SHA-256, then performs one private-key operation.
* **SHA-512** can beat SHA-256 on 64-bit CPUs (64-bit words), unless the CPU has SHA-256 hardware extensions.
* **Classical ciphers** are pure Python loops: slow *and* insecure.
* **PBKDF2** is slow **on purpose**: 600,000 iterations cost the attacker the same time for every single password guess.
""")


if st.button("Run full benchmark", type="primary", icon=":material/speed:"):
    bar = st.progress(0.0, text="Starting...")
    rows = benchmark.bench_all(progress=lambda f, t: bar.progress(f, text=t))
    bar.empty()
    with st.spinner("Timing PBKDF2 and RSA operations..."):
        st.session_state["bench"] = (rows, benchmark.bench_pbkdf2(), benchmark.bench_rsa_ops())

if "bench" in st.session_state:
    rows, pbkdf2, rsa_ops = st.session_state["bench"]
    df = pd.DataFrame(rows)
    section("Time per operation", note="milliseconds, median")
    pivot = df.pivot(index="algorithm", columns="input", values="ms")[list(benchmark.SIZES)]
    st.dataframe(pivot.style.format("{:.3f}"))

    fig, ax = plt.subplots(figsize=(10, 4.6), dpi=150)
    pivot.plot.barh(ax=ax, logx=True, color=[INFO, OK, BRASS], width=0.78)
    ax.set_xlabel("milliseconds (log scale)"); ax.set_ylabel("")
    style_axes(fig, ax)
    ax.grid(axis="y", visible=False); ax.grid(axis="x", color="#1E2D45", linewidth=0.8)
    style_legend(ax)
    fig.tight_layout()
    st.pyplot(fig)

    section("Throughput on 1 MB", note="MB per second")
    st.bar_chart(df[df["input"] == "1 MB"].set_index("algorithm")["MB/s"], color=BRASS, horizontal=True)

    c1, c2 = st.columns(2)
    with c1:
        section("PBKDF2 cost")
        st.dataframe(pd.DataFrame(pbkdf2), hide_index=True)
        st.caption("At 600k iterations an attacker with one CPU core tests only ~10 passwords per second.")
    with c2:
        section("RSA-2048 operations")
        st.dataframe(pd.DataFrame(rsa_ops), hide_index=True)
        st.caption("Public-key operations (encrypt/verify) are fast because e = 65537 is small; "
                   "private-key operations use the huge exponent d.")
    st.download_button("Download results (CSV)", df.to_csv(index=False), "benchmark.csv", icon=":material/download:")
else:
    st.info("Press **Run full benchmark**. It takes a few seconds.", icon=":material/info:")

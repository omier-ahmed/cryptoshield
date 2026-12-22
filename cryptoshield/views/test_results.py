"""Run the real pytest suite from the GUI and display the results.

pytest runs in a separate process (subprocess) so a crashing test cannot take
the app down, and writes a JUnit XML report we parse into a table.
"""
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd
import streamlit as st

from ui.theme import BAD, OK, badges, page, section

ROOT = Path(__file__).resolve().parents[1]

page("Evaluation", "Test Results",
     "Runs the project's pytest suite live: known test vectors, round trips, wrong keys, tampered data, "
     "invalid input and ML quality checks.")

CATEGORY = {
    "test_classical": "Classical ciphers", "test_aes": "AES-256-GCM", "test_rsa": "RSA",
    "test_hashing": "Hashing", "test_cryptanalysis": "Cryptanalysis", "test_ai": "AI models",
}


def run_pytest() -> tuple[pd.DataFrame, float, str]:
    with tempfile.TemporaryDirectory() as tmp:
        xml_path = Path(tmp) / "report.xml"
        t0 = time.perf_counter()
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "tests", "-q", "-p", "no:cacheprovider", f"--junitxml={xml_path}"],
            cwd=ROOT, capture_output=True, text=True, timeout=600)
        elapsed = time.perf_counter() - t0
        if not xml_path.exists():
            raise RuntimeError(proc.stdout[-2000:] + proc.stderr[-2000:])
        rows = []
        for case in ET.parse(xml_path).getroot().iter("testcase"):
            module = case.get("classname", "").split(".")[-1]
            failure = case.find("failure") if case.find("failure") is not None else case.find("error")
            skipped = case.find("skipped") is not None
            rows.append({
                "status": "SKIP" if skipped else ("FAIL" if failure is not None else "PASS"),
                "area": CATEGORY.get(module, module),
                "test": case.get("name", ""),
                "seconds": round(float(case.get("time", 0)), 3),
                "detail": (failure.get("message", "")[:200] if failure is not None else ""),
            })
    return pd.DataFrame(rows), elapsed, proc.stdout[-3000:]


if st.button("Run all tests", type="primary", icon=":material/play_arrow:"):
    with st.spinner("Running pytest (about 5-20 seconds)..."):
        try:
            st.session_state["tests"] = run_pytest()
        except subprocess.TimeoutExpired:
            st.error("The test run took longer than 10 minutes and was stopped.")
        except Exception as e:  # pytest missing, collection error, ...
            st.error("Could not run pytest. Is it installed (`pip install -r requirements.txt`)?")
            with st.expander("Details"):
                st.code(str(e)[-3000:], language=None)

if "tests" in st.session_state:
    df, elapsed, log = st.session_state["tests"]
    passed, failed = int((df.status == "PASS").sum()), int((df.status == "FAIL").sum())
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Tests", len(df))
    c2.metric("Passed", passed)
    c3.metric("Failed", failed)
    c4.metric("Duration", f"{elapsed:.1f} s")
    badges((f"{passed / len(df):.0%} pass rate", "ok" if failed == 0 else "bad"))

    summary = df.groupby("area").status.value_counts().unstack(fill_value=0)
    section("By area")
    st.dataframe(summary)

    only_fail = st.toggle("Show failures only", value=False)
    view = df[df.status != "PASS"] if only_fail else df
    st.dataframe(
        view.style.map(lambda s: f"color:{OK}; font-weight:600" if s == "PASS" else f"color:{BAD}; font-weight:600",
                       subset=["status"]),
        hide_index=True, height=520)
    with st.expander("Raw pytest output"):
        st.code(log, language=None)
else:
    st.info("Press **Run all tests**. You can also run them in a terminal with `python -m pytest -v`.",
            icon=":material/info:")

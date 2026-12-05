"""Exercise a real Streamlit server and reproduce Windows file-sharing errors."""

import argparse
from contextlib import contextmanager
import ctypes
from ctypes import wintypes
from html import unescape
import json
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
from tempfile import NamedTemporaryFile, TemporaryDirectory
import time
from urllib.error import URLError
from urllib.request import urlopen

from streamlit.proto.BackMsg_pb2 import BackMsg
from streamlit.proto.ForwardMsg_pb2 import ForwardMsg
from websockets.sync.client import connect


ROOT = Path(__file__).resolve().parents[1]
CONFIG = "configs/creative_story_canonical.json"
CSV = "data/derived/creative_story_long.csv"


def html_text(markup):
    markup = re.sub(r"<(style|script)\b[^>]*>.*?</\1>", "", markup, flags=re.DOTALL)
    return unescape(re.sub(r"<[^>]*>", "", markup))


@contextmanager
def streamlit_server():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    origin = f"http://localhost:{port}"
    server = subprocess.Popen(
        [sys.executable, "-B", "-X", "utf8", "-m", "streamlit", "run", "app/app.py",
         "--server.headless", "true", "--server.port", str(port)],
        cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline and server.poll() is None:
            try:
                with urlopen(f"{origin}/_stcore/health", timeout=1) as reply:
                    if reply.status == 200:
                        break
            except (URLError, TimeoutError):
                time.sleep(0.2)
        else:
            raise RuntimeError("The Streamlit smoke server did not become ready.")
        yield origin
    finally:
        if server.poll() is None:
            server.terminate()
            server.wait(timeout=10)


@contextmanager
def exclusive_read_handle(path):
    """Open an existing Windows file without sharing and without reading bytes."""
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateFileW.argtypes = [
        wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
        wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
    ]
    kernel.CreateFileW.restype = wintypes.HANDLE
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel.CloseHandle.restype = wintypes.BOOL
    generic_read, no_sharing, open_existing, normal = 0x80000000, 0, 3, 0x80
    handle = kernel.CreateFileW(
        str(path), generic_read, no_sharing, None, open_existing, normal, None,
    )
    if handle == wintypes.HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        yield
    finally:
        kernel.CloseHandle(handle)


@contextmanager
def temporary_inputs():
    """Make disposable inputs inside the app's allowed selection directories."""
    with TemporaryDirectory(dir=ROOT / "data" / "derived", prefix=".ratings-smoke-") as folder:
        csv_copy = Path(folder) / Path(CSV).name
        shutil.copyfile(ROOT / CSV, csv_copy)
        csv_name = csv_copy.relative_to(ROOT).as_posix()
        settings = json.loads((ROOT / CONFIG).read_bytes())
        settings["input_csv"] = csv_name
        with NamedTemporaryFile(
            dir=ROOT / "configs", prefix="ratings_smoke_", suffix=".json",
            mode="w", encoding="utf-8", delete=False,
        ) as stream:
            config_copy = Path(stream.name)
            try:
                json.dump(settings, stream)
                stream.close()
                yield config_copy.relative_to(ROOT).as_posix(), csv_name
            finally:
                stream.close()
                config_copy.unlink(missing_ok=True)


def render(connection, previous=None, selections=()):
    request = BackMsg()
    request.rerun_script.SetInParent()
    for label, field, value in selections:
        widget = request.rerun_script.widget_states.widgets.add(id=previous[label].id)
        setattr(widget, field, value)
    connection.send(request.SerializeToString())
    widgets, alerts, metrics, details = {}, [], {}, []
    deadline = time.monotonic() + 120
    while time.monotonic() < deadline:
        try:
            reply = ForwardMsg.FromString(connection.recv(timeout=25))
        except TimeoutError:
            continue
        kind = reply.WhichOneof("type")
        if kind == "script_finished":
            if reply.script_finished == ForwardMsg.FINISHED_EARLY_FOR_RERUN:
                widgets, alerts, metrics, details = {}, [], {}, []
                continue
            return widgets, alerts, metrics, details
        if kind != "delta" or not reply.delta.HasField("new_element"):
            continue
        element = reply.delta.new_element
        kind = element.WhichOneof("type")
        if kind in {"selectbox", "button", "text_input", "download_button", "radio"}:
            control = getattr(element, kind)
            widgets[control.label] = control
        elif kind == "alert":
            alerts.append(element.alert.body)
        elif kind == "metric":
            metrics[element.metric.label] = element.metric.body
        elif kind == "text":
            details.append(element.text.body)
        elif kind == "html":
            details.append(html_text(element.html.body))
        elif kind == "exception":
            raise AssertionError(f"Unexpected Streamlit exception type {element.exception.type}.")
    raise TimeoutError("Streamlit did not finish rendering the smoke-test page.")


def check_file_error(alerts, details, operation, path, kind):
    assert len(alerts) == 1 and "Check that the file is available" in alerts[0]
    assert any(line.startswith(f"Could not {operation} {path} ({kind}") for line in details), (
        f"Expected a {kind} for the {operation} operation on {path}."
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", type=Path, help="Save the live canonical PDF as verification evidence.")
    args = parser.parse_args()
    with temporary_inputs() as (config_copy, csv_copy), streamlit_server() as origin:
        with connect(origin.replace("http://", "ws://", 1) + "/_stcore/stream",
                     subprotocols=["streamlit"], origin=origin, open_timeout=10) as connection:
            config_selection = ("Config", "string_value", CONFIG)
            csv_selection = ("Derived CSV", "string_value", CSV)
            widgets, alerts, metrics, _ = render(connection)
            assert not alerts and metrics.get("CSV rows") == "1911" and "Run" in widgets
            widgets, alerts, metrics, _ = render(connection, widgets, (config_selection, csv_selection))
            assert not alerts and metrics.get("CSV rows") == "1911"
            print("PASS. The canonical config is applied on startup and displays the 1,911-row summary.")

            copy_selection = ("Config", "string_value", config_copy)
            csv_selection = ("Derived CSV", "string_value", csv_copy)
            if sys.platform == "win32":
                with exclusive_read_handle(ROOT / csv_copy):
                    widgets, alerts, metrics, details = render(
                        connection, widgets, (config_selection, csv_selection),
                    )
                    check_file_error(alerts, details, "read", csv_copy, "PermissionError")
                    assert "CSV rows" not in metrics
                with exclusive_read_handle(ROOT / config_copy):
                    widgets, alerts, _, details = render(connection, widgets, (copy_selection,))
                    check_file_error(alerts, details, "read", config_copy, "PermissionError")
                print("PASS. Locked temporary CSV and config report the read operation, path and error type.")

            widgets, alerts, metrics, _ = render(connection, widgets, (copy_selection,))
            assert not alerts and metrics.get("CSV rows") == "1911" and "Run" in widgets
            print("PASS. Temporary copies are readable after their locks are released.")
            widgets, alerts, _, details = render(connection, widgets, (
                copy_selection, csv_selection,
                ("Config filename", "string_value", Path(config_copy).name),
                ("Save config", "trigger_value", True),
            ))
            check_file_error(alerts, details, "write", config_copy, "FileExistsError")
            print("PASS. Existing temporary config reports the write operation, path and error type.")

            widgets, alerts, metrics, _ = render(connection, widgets, (config_selection,))
            assert not alerts and not widgets["Run"].disabled and metrics.get("CSV rows") == "1911"
            widgets, alerts, _, details = render(connection, widgets, (("Run", "trigger_value", True),))
            assert not alerts and "Download PDF report" in widgets
            result_text = "\n".join(details)
            for phrase in ("Experts scored AI-written items lower than Human-written items",
                           "Non-experts scored AI-written items higher than Human-written items",
                           "Difference between gaps: the gap for Experts was 2.42 points lower",
                           "Expert results are based on only 2 raters.",
                           "using 2 ratings per item", "using 5 ratings per item", "45.7%",
                           "2 were below zero, 0 at zero, and 0 above zero",
                           "3 were below zero, 0 at zero, and 73 above zero"):
                assert phrase in result_text, phrase
            path = widgets["Download PDF report"].url
            assert path.startswith("/media/")
            with urlopen(origin + path, timeout=10) as response:
                report = response.read()
            assert report.startswith(b"%PDF-") and report.rstrip().endswith(b"%%EOF")
            if args.pdf:
                pdf_path = args.pdf.resolve()
                assert pdf_path.is_relative_to(ROOT / "verification")
                with pdf_path.open("xb") as file:
                    file.write(report)
            print("PASS. The real server ran the canonical config and served a complete PDF download.")


if __name__ == "__main__":
    main()

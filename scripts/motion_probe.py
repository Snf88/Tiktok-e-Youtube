"""Probe free Hugging Face Spaces (ZeroGPU) that turn a still into a short video clip.
Prints each space's API so the right call can be written; free, anonymous quota is a few minutes of GPU a day."""
import sys
from gradio_client import Client

SPACES = sys.argv[1:] or ["Lightricks/ltx-video-distilled", "Wan-AI/Wan-2.2-5B", "zerogpu-aoti/wan2-2-fp8da-aoti-faster",
                          "multimodalart/wan-2-2-first-last-frame", "Lightricks/LTX-2-Distilled"]
for s in SPACES:
    print("=" * 30, s)
    try:
        c = Client(s, verbose=False)
        info = c.view_api(return_format="dict", print_info=False)
        for name, ep in (info.get("named_endpoints") or {}).items():
            params = [(p.get("parameter_name"), p.get("python_type", {}).get("type"), p.get("parameter_default")) for p in ep["parameters"]]
            print(name, params)
    except Exception as e:
        print("ERR", str(e)[:300])

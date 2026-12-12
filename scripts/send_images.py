"""Send every PNG in a folder (default branding/v2) to the owner's Telegram as an album-style series."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from shorts import notify  # noqa: E402

folder = Path(sys.argv[1] if len(sys.argv) > 1 else "branding/v2")
intro = sys.argv[2] if len(sys.argv) > 2 else "Novos logótipos Lost Ledger. Responde com o número (1, 2, 3 ou 4)."
notify.send_text(intro)
for f in sorted(folder.glob("*.png")):
    notify.send_photo(str(f), f.stem.replace("-", " "))
    print("sent", f.name)

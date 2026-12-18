# %%
import sys
from pathlib import Path

import nest_asyncio

root = Path(__file__).resolve().parents[1] if "__file__" in globals() else Path.cwd()
if root.name == "playground":
    root = root.parent
if str(root) not in sys.path:
    sys.path.insert(0, str(root))

nest_asyncio.apply()

from app.ai.decide import decide  # noqa: E402

# %%
question = "I want my money back, this is ridiculous."
decision = decide(question)
print(decision.model_dump_json(indent=2))

# %%

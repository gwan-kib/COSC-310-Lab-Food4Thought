"""Launch the existing demo application on the private Compose network.
Keep all mutable demo stores in the mounted volume and use one API worker.
"""

from pathlib import Path

import uvicorn

from app.scripts.run_demo import create_demo_app


if __name__ == "__main__":
    uvicorn.run(create_demo_app(Path("/demo-data")), host="0.0.0.0", port=8000, workers=1)

"""``python -m pypex …``: lo mismo que el comando ``pypex`` (desde 0.4)."""

import sys

from .cli import main

sys.exit(main())

# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""``python -m pypex …``: lo mismo que el comando ``pypex`` (desde 0.4)."""

import sys

from .cli import main

sys.exit(main())

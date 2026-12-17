"""What each simulated fault means for the people on shift.

The simulator uses the codes to break things. The incident writer and the
``dcops explain`` command use the rest: what you will see, what it could be,
what evidence is still missing, what to do now and how to stop it happening
again. A guard-rail test makes sure no fault is missing a part.
"""

from __future__ import annotations

from dataclasses import dataclass

import logging
from pathlib import Path

from xcore.sdk import AutoDispatchMixin, action, ok

from .ipc import IPCCommands

logger = logging.getLogger(__name__)


class Plugin(IPCCommands):
    pass

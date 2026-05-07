"""In-process job queue used by FastAPI BackgroundTasks for slightly heavier work.

This is intentionally minimal — for production-grade fan-out swap this for Celery/Arq.
"""
from __future__ import annotations

import threading
from collections.abc import Callable
from queue import Empty, Queue
from typing import Any

from app.core.logging import logger

_q: "Queue[tuple[Callable[..., Any], tuple, dict]]" = Queue()
_stop = threading.Event()


def submit(fn: Callable[..., Any], *args: Any, **kwargs: Any) -> None:
    _q.put((fn, args, kwargs))


def _worker() -> None:
    while not _stop.is_set():
        try:
            fn, args, kwargs = _q.get(timeout=0.5)
        except Empty:
            continue
        try:
            fn(*args, **kwargs)
        except Exception as e:
            logger.exception("worker task failed: {}", e)
        finally:
            _q.task_done()


def start_worker(daemon: bool = True) -> threading.Thread:
    t = threading.Thread(target=_worker, daemon=daemon, name="wsmo-worker")
    t.start()
    return t


def stop_worker() -> None:
    _stop.set()

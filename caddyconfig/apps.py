"""
Apps container – https://caddyserver.com/docs/json/apps/

``Apps`` maps directly to the ``apps`` key in the Caddy JSON, making the
Python object hierarchy mirror the JSON structure exactly:

    config.apps.http.get_server("main")
    ↕
    { "apps": { "http": { "servers": { "main": { ... } } } } }

Adding support for other Caddy apps (tls, pki, layer4 …) only requires
extending ``Apps`` without touching ``CaddyConfig``.
"""
from __future__ import annotations

from typing import Any, Optional

from .base import CaddyModel
from .server import HttpApp, Server


class Apps(CaddyModel):
    """
    ``apps`` block of the Caddy configuration.

    Attributes
    ----------
    http : HttpApp | None
        HTTP application (``apps.http``).
    """

    http: Optional[HttpApp] = None

    # ------------------------------------------------------------------
    # Server lookup by ports
    # ------------------------------------------------------------------

    def find_server_by_ports(
        self,
        ports: list[int | str],
        *,
        strict: bool = False,
    ) -> Optional[Server]:
        """Returns the first server whose listen addresses contain the given ports.

        Delegates to ``self.http.find_server_by_ports()`` when ``self.http``
        is present.

        Parameters
        ----------
        ports : list[int | str]
            Ports to look for.  Each item may be a plain integer (``80``)
            or a Caddy listen address fragment (``":80"``,
            ``"127.0.0.1:80"`` …).
        strict : bool
            If True, the server must contain *exactly* the given ports.
            If False, the server must contain at least the given ports.
        """
        if self.http is None:
            return None
        return self.http.find_server_by_ports(ports, strict=strict)

    # ------------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------------

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {}
        if self.http is not None:
            d["http"] = self.http.to_dict()
        return d

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Apps":  # type: ignore[override]
        http_data = data.get("http")
        return cls(
            http=HttpApp.from_dict(http_data) if http_data is not None else None,
        )

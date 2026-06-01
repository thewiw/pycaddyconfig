"""Tests – Apps container and server lookup by ports."""
import pytest

from caddyconfig import Apps, HttpApp, Server


class TestAppsFindServerByPorts:
    # ------------------------------------------------------------------
    # Non-strict mode
    # ------------------------------------------------------------------

    def test_find_server_by_ports_non_strict(self):
        apps = Apps(
            http=HttpApp(
                servers={"main": Server(name="main", listen=[":80", ":443"])}
            )
        )
        result = apps.find_server_by_ports([80])
        assert result is not None
        assert result.name == "main"

    def test_find_server_by_ports_accepts_string_addresses(self):
        apps = Apps(
            http=HttpApp(
                servers={"main": Server(name="main", listen=[":80", ":443"])}
            )
        )
        result = apps.find_server_by_ports([":80", ":443"])
        assert result is not None
        assert result.name == "main"

    def test_find_server_by_ports_non_strict_multiple(self):
        apps = Apps(
            http=HttpApp(
                servers={"main": Server(name="main", listen=[":80", ":443"])}
            )
        )
        result = apps.find_server_by_ports([80, 443])
        assert result is not None
        assert result.name == "main"

    def test_find_server_by_ports_non_strict_extra_ports_ok(self):
        apps = Apps(
            http=HttpApp(
                servers={"main": Server(name="main", listen=[":80", ":443", ":8443"])}
            )
        )
        result = apps.find_server_by_ports([80, 443])
        assert result is not None
        assert result.name == "main"

    def test_find_server_by_ports_not_found(self):
        apps = Apps(
            http=HttpApp(
                servers={"main": Server(name="main", listen=[":80"])}
            )
        )
        assert apps.find_server_by_ports([443]) is None

    def test_find_server_by_ports_no_http(self):
        apps = Apps()
        assert apps.find_server_by_ports([80]) is None

    def test_find_server_by_ports_first_match(self):
        apps = Apps(
            http=HttpApp(
                servers={
                    "first": Server(name="first", listen=[":80"]),
                    "second": Server(name="second", listen=[":80"]),
                }
            )
        )
        result = apps.find_server_by_ports([80])
        assert result is not None
        assert result.name == "first"

    def test_find_server_by_ports_empty_ports_non_strict(self):
        apps = Apps(
            http=HttpApp(
                servers={"main": Server(name="main", listen=[":80"])}
            )
        )
        result = apps.find_server_by_ports([])
        assert result is not None
        assert result.name == "main"

    # ------------------------------------------------------------------
    # Strict mode
    # ------------------------------------------------------------------

    def test_find_server_by_ports_strict(self):
        apps = Apps(
            http=HttpApp(
                servers={"main": Server(name="main", listen=[":80", ":443"])}
            )
        )
        result = apps.find_server_by_ports([80, 443], strict=True)
        assert result is not None
        assert result.name == "main"

    def test_find_server_by_ports_strict_extra_ports_returns_none(self):
        apps = Apps(
            http=HttpApp(
                servers={"main": Server(name="main", listen=[":80", ":443", ":8443"])}
            )
        )
        assert apps.find_server_by_ports([80, 443], strict=True) is None

    def test_find_server_by_ports_strict_missing_ports_returns_none(self):
        apps = Apps(
            http=HttpApp(
                servers={"main": Server(name="main", listen=[":80"])}
            )
        )
        assert apps.find_server_by_ports([80, 443], strict=True) is None

    def test_find_server_by_ports_empty_ports_strict(self):
        apps = Apps(
            http=HttpApp(
                servers={
                    "empty": Server(name="empty", listen=[]),
                    "nonempty": Server(name="nonempty", listen=[":80"]),
                }
            )
        )
        result = apps.find_server_by_ports([], strict=True)
        assert result is not None
        assert result.name == "empty"

    # ------------------------------------------------------------------
    # Address formats
    # ------------------------------------------------------------------

    @pytest.mark.parametrize(
        "address,port",
        [
            (":80", 80),
            ("80", 80),
            ("127.0.0.1:80", 80),
            ("[::1]:80", 80),
            ("tcp/:80", 80),
        ],
    )
    def test_find_server_by_ports_various_address_formats(self, address, port):
        apps = Apps(
            http=HttpApp(
                servers={"main": Server(name="main", listen=[address])}
            )
        )
        result = apps.find_server_by_ports([port])
        assert result is not None
        assert result.name == "main"

    def test_find_server_by_ports_ignores_non_numeric_trailing_part(self):
        apps = Apps(
            http=HttpApp(
                servers={"main": Server(name="main", listen=["unix//var/run/socket"])}
            )
        )
        assert apps.find_server_by_ports([80]) is None

    # ------------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------------

    def test_roundtrip(self):
        apps = Apps(
            http=HttpApp(
                servers={"main": Server(name="main", listen=[":443"])},
                http_port=80,
            )
        )
        assert Apps.from_dict(apps.to_dict()).to_dict() == apps.to_dict()

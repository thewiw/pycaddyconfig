"""Tests – Apps container and delegation to HttpApp."""
from caddyconfig import Apps, HttpApp, Server


class TestAppsFindServerByPorts:
    def test_delegates_to_http_app(self):
        app = HttpApp(
            servers={"main": Server(name="main", listen=[":80", ":443"])}
        )
        apps = Apps(http=app)
        result = apps.find_server_by_ports([80, 443], strict=True)
        assert result is not None
        assert result.name == "main"

    def test_returns_none_when_no_http(self):
        apps = Apps()
        assert apps.find_server_by_ports([80]) is None


class TestAppsSerialization:
    def test_roundtrip(self):
        apps = Apps(
            http=HttpApp(
                servers={"main": Server(name="main", listen=[":443"])},
                http_port=80,
            )
        )
        assert Apps.from_dict(apps.to_dict()).to_dict() == apps.to_dict()

from dunkcoach import __version__


def test_package_version() -> None:
    """Verify that the package has the correct version string."""
    assert __version__ == "0.1.0"

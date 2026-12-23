import ast
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).parent.parent / "custom_components/yealink"

spec = importlib.util.spec_from_file_location("yealink_const", ROOT / "const.py")
const = importlib.util.module_from_spec(spec)
spec.loader.exec_module(const)


def _action_url_config():
    """Load only action_url_config, so Home Assistant is not needed."""
    tree = ast.parse((ROOT / "__init__.py").read_text(encoding="utf-8"))
    tree.body = [
        n
        for n in tree.body
        if isinstance(n, ast.FunctionDef) and n.name == "action_url_config"
    ]
    namespace = dict(vars(const))
    exec(compile(tree, "__init__.py", "exec"), namespace)
    return namespace["action_url_config"]


def test_provisioning_lines():
    url = "http://192.168.1.10:8123/api/webhook/" + "a" * 64
    lines = _action_url_config()(url).splitlines()
    config = dict(line.split(" = ", 1) for line in lines)

    assert len(config) == len(const.ACTION_URL_EVENTS)
    assert "?event=open_dnd&" in config["action_url.dnd_on"]
    assert "?event=incoming_call&" in config["action_url.incoming_call"]
    assert "action_url.open_dnd" not in config
    # Yealink limits each URL to 511 characters.
    assert all(len(value) <= 511 for value in config.values())


def test_overrides_match_known_events():
    assert set(const.ACTION_URL_PARAMETERS) <= set(const.ACTION_URL_EVENTS)

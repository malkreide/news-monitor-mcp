"""Ein Fehler muss am Flag erkennbar sein, nicht nur am Wortlaut.

Bis 0.4.0 kamen fehlender API-Key, Transportfehler und Formfehler der Quelle
als gewoehnliches Ergebnis zurueck (`isError: false`). Ein Client, der nur das
Flag liest — eine Shell-Pipeline ueber mcpfs, eine Wiederholungsschleife —,
hielt «Kein API-Key» fuer eine Antwort und reichte sie weiter.

Geprueft ueber einen echten `Client` statt durch direkten Funktionsaufruf:
nur dort ist `is_error` ueberhaupt zu sehen.
"""

from __future__ import annotations

from unittest.mock import patch

from mcp import Client

from news_monitor_mcp.server import mcp


async def test_fehlender_key_kommt_als_fehler() -> None:
    with patch.dict("os.environ", {}, clear=True):
        async with Client(mcp) as client:
            result = await client.call_tool("news_search", {"params": {"query": "Zürich"}})

    assert result.is_error is True, "ein fehlender Key ist keine Auskunft ueber die Nachrichtenlage"
    assert "WORLD_NEWS_API_KEY" in result.content[0].text


async def test_unbekannte_alert_id_kommt_als_fehler(tmp_path, monkeypatch) -> None:
    import news_monitor_mcp.app as _app
    import news_monitor_mcp.tools.alerts_tools as _tools_alerts
    from news_monitor_mcp.server import AlertManager

    mgr = AlertManager(file_path=str(tmp_path / "alerts.json"))
    monkeypatch.setattr(_app, "_alert_manager", mgr)
    monkeypatch.setattr(_tools_alerts, "_alert_manager", mgr)
    async with Client(mcp) as client:
        result = await client.call_tool("news_alert_delete", {"params": {"alert_id": "alert_doesnotexist"}})

    assert result.is_error is True
    assert "nicht gefunden" in result.content[0].text


async def test_leere_alert_liste_bleibt_ein_ergebnis(tmp_path, monkeypatch) -> None:
    """Positivkontrolle: «nichts da» ist eine Auskunft, kein Fehler."""
    import news_monitor_mcp.app as _app
    import news_monitor_mcp.tools.alerts_tools as _tools_alerts
    from news_monitor_mcp.server import AlertManager

    mgr = AlertManager(file_path=str(tmp_path / "alerts.json"))
    monkeypatch.setattr(_app, "_alert_manager", mgr)
    monkeypatch.setattr(_tools_alerts, "_alert_manager", mgr)
    async with Client(mcp) as client:
        result = await client.call_tool("news_alert_list", {"params": {}})

    assert result.is_error is False

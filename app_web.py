"""
Interfaz web local (localhost) para presentar el agente conversacional
basado en reglas sobre licencia de conducir por primera vez en el SEGIP (Bolivia).

Reutiliza la lógica de `agente_licencia.py` sin duplicar reglas.
"""

from __future__ import annotations

import argparse
import json
import socket
import sys
import threading
import webbrowser
from typing import Optional

from flask import Flask, jsonify, render_template_string, request

import agente_licencia

app = Flask(__name__)

HTML_TEMPLATE = """<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Agente SEGIP — Licencia por Primera Vez</title>
  <style>
    :root {
      --bg: #eef2f6;
      --card: #ffffff;
      --ink: #0f172a;
      --muted: #475569;
      --primary: #1d4ed8;
      --primary-hover: #1e40af;
      --accent-bg: #e0e7ff;
      --accent-ink: #1e3a8a;
      --warn-bg: #fffbeb;
      --warn-border: #d97706;
      --warn-ink: #78350f;
      --info-bg: #f0f9ff;
      --info-border: #0284c7;
      --info-ink: #0c4a6e;
      --border: #cbd5e1;
    }
    * { box-sizing: border-box; }
    body {
      font-family: "Segoe UI", system-ui, Arial, sans-serif;
      background: var(--bg);
      color: var(--ink);
      margin: 0;
      padding: 18px;
    }
    .topbar {
      max-width: 1240px;
      margin: 0 auto 14px;
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px 20px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
    }
    .topbar h1 { margin: 0; font-size: 1.25rem; }
    .topbar p { margin: 3px 0 0; color: var(--muted); font-size: 0.85rem; }
    .kpis { display: flex; gap: 10px; }
    .kpi {
      background: #f8fafc;
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 6px 12px;
      text-align: center;
      min-width: 80px;
    }
    .kpi strong { display: block; font-size: 1.05rem; color: var(--primary); }
    .kpi span { font-size: 0.72rem; color: var(--muted); }
    .guia-docente {
      max-width: 1240px;
      margin: 0 auto 14px;
      background: var(--info-bg);
      border: 1px solid #bae6fd;
      border-left: 4px solid var(--info-border);
      color: var(--info-ink);
      border-radius: 10px;
      padding: 12px 16px;
      font-size: 0.86rem;
      display: none;
    }
    .guia-docente.visible { display: block; }
    .guia-docente ul { margin: 6px 0 0; padding-left: 20px; }
    .layout {
      max-width: 1240px;
      margin: 0 auto;
      display: grid;
      grid-template-columns: 1.75fr 1fr;
      gap: 16px;
      align-items: start;
    }
    @media (max-width: 920px) {
      .layout { grid-template-columns: 1fr; }
    }
    .panel {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px;
    }
    .aviso {
      background: var(--warn-bg);
      border-left: 4px solid var(--warn-border);
      color: var(--warn-ink);
      padding: 10px 13px;
      border-radius: 8px;
      font-size: 0.84rem;
      margin-bottom: 12px;
    }
    .toolbar {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
      margin-bottom: 10px;
    }
    .toggle-pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: #f8fafc;
      border: 1px solid var(--border);
      padding: 6px 11px;
      border-radius: 8px;
      font-size: 0.84rem;
      cursor: pointer;
    }
    button {
      cursor: pointer;
      border: none;
      border-radius: 8px;
      padding: 8px 13px;
      background: var(--primary);
      color: #fff;
      font-weight: 600;
      font-size: 0.84rem;
    }
    button:hover { background: var(--primary-hover); }
    button.sec { background: #e2e8f0; color: var(--ink); }
    button.sec:hover { background: #cbd5e1; }
    button.info-btn { background: #e0f2fe; color: #0369a1; border: 1px solid #7dd3fc; }
    .chips { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
    .chip {
      background: #f8fafc;
      border: 1px solid var(--border);
      color: var(--ink);
      border-radius: 999px;
      padding: 5px 11px;
      font-size: 0.79rem;
    }
    .chip:hover { background: var(--accent-bg); border-color: #6366f1; color: var(--accent-ink); }
    .chat-box {
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px;
      height: 390px;
      overflow-y: auto;
      background: #f8fafc;
      margin-bottom: 12px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .msg {
      padding: 10px 14px;
      border-radius: 10px;
      white-space: pre-line;
      line-height: 1.45;
      font-size: 0.91rem;
    }
    .msg.usuario { background: #dbeafe; color: #1e3a8a; align-self: flex-end; max-width: 82%; }
    .msg.agente { background: #ffffff; border: 1px solid var(--border); align-self: flex-start; max-width: 92%; }
    .badge {
      display: inline-block;
      margin-top: 8px;
      font-size: 0.75rem;
      background: var(--accent-bg);
      color: var(--accent-ink);
      padding: 3px 9px;
      border-radius: 999px;
      font-weight: 600;
    }
    .badge.respaldo { background: #fee2e2; color: #991b1b; }
    form { display: flex; gap: 8px; }
    input[type="text"] {
      flex: 1;
      padding: 10px 13px;
      border: 1px solid var(--border);
      border-radius: 8px;
      font-size: 0.94rem;
    }
    .inspector h2 { margin: 0 0 4px; font-size: 1.05rem; }
    .inspector .sub { margin: 0 0 12px; font-size: 0.82rem; color: var(--muted); }
    .trace-card {
      background: #f8fafc;
      border: 1px solid var(--border);
      border-radius: 9px;
      padding: 12px;
      font-size: 0.84rem;
      margin-bottom: 14px;
    }
    .trace-row { margin-bottom: 6px; }
    .regla-lista { max-height: 310px; overflow-y: auto; display: flex; flex-direction: column; gap: 6px; }
    .regla-item {
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 8px 10px;
      font-size: 0.8rem;
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: #fff;
    }
    .regla-item.activa { border-color: var(--primary); background: var(--accent-bg); color: var(--accent-ink); font-weight: 700; }
    .prio { font-size: 0.73rem; background: #e2e8f0; padding: 2px 8px; border-radius: 999px; font-weight: 600; }
  </style>
</head>
<body>
  <header class="topbar">
    <div>
      <h1>Agente Orientador SEGIP — Licencia por Primera Vez</h1>
      <p>Bolivia · Agente conversacional basado en reglas (sin LLM externo)</p>
    </div>
    <div class="kpis">
      <div class="kpi"><strong id="kpi-turnos">0</strong><span>Turnos</span></div>
      <div class="kpi"><strong id="kpi-reglas">0</strong><span>Reglas</span></div>
      <div class="kpi"><strong id="kpi-respaldos">0</strong><span>Respaldos</span></div>
    </div>
  </header>

  <section id="guia-docente" class="guia-docente">
    <strong>Nota técnica para revisión del proyecto:</strong>
    <ul>
      <li><strong>Sin modelo de lenguaje externo:</strong> respuestas generadas por reglas deterministas en <code>agente_licencia.py</code>.</li>
      <li><strong>Normalización y prioridad:</strong> texto en minúsculas y sin tildes; compiten por <code>prioridad * 10 + coincidencias</code> y orden de definición.</li>
      <li><strong>Respaldo:</strong> si ninguna regla coincide, se activa <code>RESPUESTA_RESPALDO</code> con recordatorio de verificar en el SEGIP.</li>
    </ul>
  </section>

  <main class="layout">
    <section class="panel">
      <div class="aviso">
        <strong>Nota orientativa:</strong> Información referencial. Confirma siempre requisitos, aranceles y horarios en canales o ventanillas oficiales del SEGIP.
      </div>

      <div class="toolbar">
        <label class="toggle-pill"><input type="checkbox" id="explicar" checked /> Mostrar regla (--explicar)</label>
        <button type="button" class="info-btn" onclick="alternarGuia()">Guía técnica</button>
        <button type="button" class="sec" onclick="cargarDemo(0)">Demo 1</button>
        <button type="button" class="sec" onclick="cargarDemo(1)">Demo 2</button>
        <button type="button" class="sec" onclick="limpiarChat()">Limpiar</button>
      </div>

      <div class="chips">
        <button type="button" class="chip" onclick="enviarRapido('¿Cuáles son los requisitos para primera vez?')">Requisitos</button>
        <button type="button" class="chip" onclick="enviarRapido('¿Qué documentos necesito llevar?')">Documentos</button>
        <button type="button" class="chip" onclick="enviarRapido('¿Cuáles son los pasos del trámite?')">Pasos</button>
        <button type="button" class="chip" onclick="enviarRapido('¿Cuánto cuesta en bolivianos?')">Costos</button>
        <button type="button" class="chip" onclick="enviarRapido('¿A qué hora atienden?')">Horarios</button>
        <button type="button" class="chip" onclick="enviarRapido('¿Qué exámenes me toman?')">Exámenes</button>
        <button type="button" class="chip" onclick="enviarRapido('¿Cómo preparo un pastel?')">Respaldo</button>
      </div>

      <div id="chat" class="chat-box"></div>

      <form id="form-chat" onsubmit="enviarMensaje(event)">
        <input id="entrada" type="text" placeholder="Escribe tu consulta sobre licencia por primera vez..." autocomplete="off" />
        <button type="submit">Enviar</button>
      </form>
    </section>

    <aside class="panel inspector">
      <h2>Inspector de Reglas</h2>
      <p class="sub">Trazabilidad en tiempo real</p>
      <div class="trace-card">
        <div class="trace-row"><strong>Última regla:</strong> <span id="tr-regla">Ninguna aún</span></div>
        <div class="trace-row"><strong>Prioridad:</strong> <span id="tr-prio">-</span></div>
        <div class="trace-row"><strong>Texto normalizado:</strong> <code id="tr-norm">-</code></div>
      </div>
      <h2>Base de Conocimiento ({{ reglas_info | length }} reglas)</h2>
      <div class="regla-lista">
        {% for r in reglas_info %}
          <div class="regla-item" data-regla="{{ r.id }}">
            <span>{{ r.id }}</span>
            <span class="prio">Prio {{ r.prioridad }}</span>
          </div>
        {% endfor %}
      </div>
    </aside>
  </main>

  <script>
    const DEMOS = {{ demos_json | safe }};
    let totalTurnos = 0, totalReglas = 0, totalRespaldos = 0;

    function alternarGuia() {
      document.getElementById("guia-docente").classList.toggle("visible");
    }

    function actualizarKPIs() {
      document.getElementById("kpi-turnos").textContent = totalTurnos;
      document.getElementById("kpi-reglas").textContent = totalReglas;
      document.getElementById("kpi-respaldos").textContent = totalRespaldos;
    }

    function resaltarRegla(reglaId) {
      document.querySelectorAll(".regla-item").forEach(el => {
        el.classList.toggle("activa", Boolean(reglaId) && el.dataset.regla === reglaId);
      });
    }

    function actualizarInspector(data) {
      const esRespaldo = Boolean(data.es_respaldo);
      document.getElementById("tr-regla").textContent = esRespaldo ? "RESPALDO_SIN_COINCIDENCIA" : data.regla_id;
      document.getElementById("tr-prio").textContent = (data.prioridad !== null && data.prioridad !== undefined) ? data.prioridad : "N/A";
      document.getElementById("tr-norm").textContent = data.texto_normalizado || "";
      resaltarRegla(esRespaldo ? null : data.regla_id);
    }

    function agregarMensaje(autor, texto, meta, esRespaldo = false) {
      const chat = document.getElementById("chat");
      const div = document.createElement("div");
      div.className = "msg " + (autor === "Tú" ? "usuario" : "agente");
      const strong = document.createElement("strong");
      strong.textContent = autor + ": ";
      div.appendChild(strong);
      div.appendChild(document.createTextNode(texto));
      if (meta && document.getElementById("explicar").checked) {
        const badge = document.createElement("div");
        badge.className = "badge" + (esRespaldo ? " respaldo" : "");
        badge.textContent = meta;
        div.appendChild(badge);
      }
      chat.appendChild(div);
      chat.scrollTop = chat.scrollHeight;
    }

    async function procesarTurno(texto) {
      agregarMensaje("Tú", texto, null);
      const resp = await fetch("/api/preguntar", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mensaje: texto })
      });
      const data = await resp.json();
      totalTurnos += 1;
      if (data.es_respaldo) totalRespaldos += 1; else totalReglas += 1;
      actualizarKPIs();
      actualizarInspector(data);
      agregarMensaje("Agente", data.respuesta, data.explicacion, Boolean(data.es_respaldo));
    }

    async function enviarMensaje(e) {
      e.preventDefault();
      const input = document.getElementById("entrada");
      const texto = input.value.trim();
      if (!texto) return;
      input.value = "";
      await procesarTurno(texto);
    }

    async function enviarRapido(texto) {
      await procesarTurno(texto);
    }

    async function cargarDemo(indice) {
      limpiarChat();
      for (const turno of (DEMOS[indice]?.turnos || [])) {
        await procesarTurno(turno);
      }
    }

    function limpiarChat() {
      document.getElementById("chat").innerHTML = "";
      totalTurnos = 0; totalReglas = 0; totalRespaldos = 0;
      actualizarKPIs();
      resaltarRegla(null);
      document.getElementById("tr-regla").textContent = "Ninguna aún";
      document.getElementById("tr-prio").textContent = "-";
      document.getElementById("tr-norm").textContent = "-";
    }

    agregarMensaje(
      "Agente",
      "¡Hola! Pregúntame sobre requisitos, documentos, pasos, costos orientativos u horarios para licencia por primera vez en el SEGIP.",
      "Listo para evaluar reglas",
      false
    );
  </script>
</body>
</html>
"""


def _buscar_puerto_libre(puerto_inicial: int, host: str = "127.0.0.1") -> int:
    for puerto in range(puerto_inicial, puerto_inicial + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.2)
            if sock.connect_ex((host, puerto)) != 0:
                return puerto
    return puerto_inicial


@app.get("/")
def inicio():
    reglas_info = [{"id": r.identificador, "prioridad": r.prioridad} for r in agente_licencia.REGLAS]
    demos_json = json.dumps(agente_licencia.CONVERSACIONES_DEMO, ensure_ascii=False)
    return render_template_string(HTML_TEMPLATE, demos_json=demos_json, reglas_info=reglas_info)


@app.post("/api/preguntar")
def preguntar():
    payload = request.get_json(silent=True) or {}
    mensaje = str(payload.get("mensaje", "")).strip()
    if not mensaje:
        return jsonify({
            "respuesta": "Por favor escribe una consulta para orientarte.",
            "explicacion": "ENTRADA_VACIA",
            "regla_id": None,
            "prioridad": None,
            "texto_normalizado": "",
            "es_respaldo": True,
        })

    resultado = agente_licencia.evaluar_mensaje(mensaje)
    explicacion = (
        f"Regla: {resultado['regla_id']} | prioridad={resultado['prioridad']} | norm='{resultado['texto_normalizado']}'"
        if resultado["regla_id"]
        else f"RESPALDO_SIN_COINCIDENCIA | norm='{resultado['texto_normalizado']}'"
    )
    return jsonify({
        "respuesta": resultado["respuesta"],
        "explicacion": explicacion,
        "regla_id": resultado["regla_id"],
        "prioridad": resultado["prioridad"],
        "texto_normalizado": resultado["texto_normalizado"],
        "es_respaldo": resultado["es_respaldo"],
    })


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Servidor web local para el agente SEGIP.")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args(argv)

    host = "127.0.0.1"
    puerto = _buscar_puerto_libre(args.port, host=host)
    url = f"http://{host}:{puerto}"

    if not args.no_browser:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()

    print(f"Servidor corriendo en {url} (Ctrl + C para detener)")
    app.run(host=host, port=puerto, debug=False, use_reloader=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
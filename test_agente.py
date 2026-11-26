"""
Pruebas unitarias con unittest para agente_licencia.py.
Ejecutar con: python test_agente.py
"""

import unittest

import agente_licencia


class TestNormalizacion(unittest.TestCase):
    def test_minusculas_sin_tildes_y_puntuacion(self) -> None:
        self.assertEqual(
            agente_licencia.normalizar_texto("¿Cuáles son los REQUISITOS y HORARIOS?"),
            "cuales son los requisitos y horarios",
        )

    def test_espacios_y_vacio(self) -> None:
        self.assertEqual(agente_licencia.normalizar_texto("   hola   mundo  "), "hola mundo")
        self.assertEqual(agente_licencia.normalizar_texto(""), "")


class TestSeleccionReglasYRespaldo(unittest.TestCase):
    def test_seleccion_regla_documentos(self) -> None:
        res = agente_licencia.evaluar_mensaje("¿Qué documentos necesito llevar?")
        self.assertEqual(res["regla_id"], "R04_DOCUMENTOS")
        self.assertFalse(res["es_respaldo"])
        self.assertIn("segip", str(res["respuesta"]).lower())

    def test_prioridad_entre_reglas(self) -> None:
        # R06_COSTOS_ARANCEL (prioridad 70) supera a R03_REQUISITOS_GENERALES (prioridad 50)
        res = agente_licencia.evaluar_mensaje("Requisitos y cuánto cuesta en bolivianos")
        self.assertEqual(res["regla_id"], "R06_COSTOS_ARANCEL")

    def test_respuesta_de_respaldo(self) -> None:
        res = agente_licencia.evaluar_mensaje("¿Cómo se hornea una pizza?")
        self.assertIsNone(res["regla_id"])
        self.assertTrue(res["es_respaldo"])
        self.assertIn("no encontre una regla especifica", agente_licencia.normalizar_texto(str(res["respuesta"])))


class TestModoExplicar(unittest.TestCase):
    def test_explicar_muestra_regla(self) -> None:
        salida = agente_licencia.responder("¿A qué hora atienden?", explicar=True)
        self.assertIn("R07_HORARIOS_ATENCION", salida)
        self.assertIn("[Explicación de regla]", salida)

    def test_explicar_muestra_respaldo(self) -> None:
        salida = agente_licencia.responder("consulta fuera de dominio", explicar=True)
        self.assertIn("RESPALDO_SIN_COINCIDENCIA", salida)


if __name__ == "__main__":
    unittest.main(verbosity=2)
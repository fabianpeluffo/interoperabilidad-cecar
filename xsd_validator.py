from lxml import etree


def validar_xsd(xml_data):

    try:

        schema_doc = etree.parse("estudiante.xsd")

        schema = etree.XMLSchema(schema_doc)

        xml_doc = etree.fromstring(
            xml_data.encode("utf-8")
        )

        valido = schema.validate(xml_doc)

        if valido:
            return {
                "valido": True,
                "errores": []
            }

        return {
            "valido": False,
            "errores": [
                error.message
                for error in schema.error_log
            ]
        }

    except Exception as e:

        return {
            "valido": False,
            "errores": [str(e)]
        }
python <- if (.Platform$OS.type == "windows") ".venv/Scripts/python.exe" else ".venv/bin/python"
reticulate::use_python(normalizePath(python, mustWork = TRUE), required = TRUE)
predictor <- reticulate::import_from_path("predictor", path = ".", convert = TRUE)

#* Estima la probabilidad de informalidad para un trabajador
#* @post /predecir
#* @serializer unboxedJSON list(digits = 15)
function(req, res) {
  resultado <- predictor$consultar(req$postBody)
  if (!is.null(resultado$error)) res$status <- 400L
  resultado
}

#* Verifica que el servicio y el modelo están activos
#* @get /salud
#* @serializer unboxedJSON
function() {
  predictor$salud()
}

python <- if (.Platform$OS.type == "windows") ".venv/Scripts/python.exe" else ".venv/bin/python"
python <- file.path(getwd(), python)  # ruta completa sin resolver enlaces (en Linux el .venv usa un enlace)
if (!file.exists(python)) stop("No existe el entorno de Python: ", python)
reticulate::use_python(python, required = TRUE)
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

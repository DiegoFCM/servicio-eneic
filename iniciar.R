plumber::pr_run(plumber::pr("plumber.R"),
                host = Sys.getenv("HOST", "127.0.0.1"),
                port = as.integer(Sys.getenv("PORT", "8000")))

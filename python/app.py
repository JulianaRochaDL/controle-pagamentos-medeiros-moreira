
import sys
import runpy

if len(sys.argv) >= 3 and sys.argv[1] == "--tela":
    modulo = sys.argv[2]
    runpy.run_module(modulo, run_name="__main__")

else:
    from interface.interface import SistemaGestao

    app = SistemaGestao()
    app.mainloop()

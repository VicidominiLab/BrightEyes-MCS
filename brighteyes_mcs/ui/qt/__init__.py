from .qt_locale import install_scientific_locale

install_scientific_locale()

__all__ = ["MainWindow", "install_scientific_locale"]


def __getattr__(name):
    if name != "MainWindow":
        raise AttributeError(name)
    from .main_window import MainWindow

    globals()[name] = MainWindow
    return MainWindow


def __dir__():
    return sorted(set(globals()) | set(__all__))

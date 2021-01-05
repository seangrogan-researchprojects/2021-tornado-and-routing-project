import logging

from grogies_toolbox.auto_mkdir import auto_mkdir
from grogies_toolbox.time_for_filename import time_for_files


def setup_logging(log_path=None, level=logging.DEBUG, out_to_log_and_console=True, console_level=logging.INFO):
    """
    Sets up my logging files
    """
    [logging.root.removeHandler(handler) for handler in logging.root.handlers[:]]
    log_path = './output/logs' if log_path is None else log_path
    fn = f'{log_path}/prj_anthony_{time_for_files()}.log'
    auto_mkdir(fn)
    fmt_log = '%(asctime)s %(levelname)-9s [%(funcName)-24s] %(message)-120s [%(module)s : %(lineno)d]'
    logging.basicConfig(filename=fn, format=fmt_log, level=level)
    if out_to_log_and_console:
        console = logging.StreamHandler()
        console.setLevel(console_level)
        fmt_out = '%(asctime)s %(levelname).6s [%(funcName).12s] %(message)-60s (Module:%(module)s Line:%(lineno)d)'
        console.setFormatter(logging.Formatter(fmt_out, datefmt='%Y-%m-%d %H:%M:%S'))
        logging.getLogger('').addHandler(console)
    print(f'Completed Setting up log in {fn}')
    logging.debug(f'Completed Setting up log in {fn}')

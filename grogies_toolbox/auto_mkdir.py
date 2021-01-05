import os


def auto_mkdir(path):
    """Makes sure the folder for the file :param path: exists, creating it if it does not."""
    folder = os.path.dirname(os.path.abspath(path))
    if not os.path.exists(folder):
        os.makedirs(folder)

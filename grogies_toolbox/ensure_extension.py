import os


def ensure_extension(file, extension):
    """
    Ensures the file in the :param file: has the extension :param extension:.  If it does not, append the extension.
    :return: Fixed file
    """
    root, ext = os.path.splitext(file)
    extension = f".{extension}" if not extension.startswith('.') else extension
    if ext.lower() == extension.lower():
        return file
    return root + extension

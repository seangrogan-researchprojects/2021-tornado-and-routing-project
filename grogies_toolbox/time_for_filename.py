import datetime


def time_for_files(time=None):
    """
    Gets a time string for file names that I like.
    """
    time = datetime.datetime.now() if time is None else time
    return time.strftime("%Y%m%d_%H%M%S")

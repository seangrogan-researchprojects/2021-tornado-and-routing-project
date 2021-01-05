"""
Reads either an ESRI shape file or a csv file into a list of dicts.

Every entry gets a ``shape`` key that looks like a pyshp shape (it has ``points``, ``parts``, ``shapeType``, and
``shapeTypeName``), so the rest of the code doesn't care which kind of file it came from.  All field names are
lower case.
"""
import csv
import logging
import os
from collections import namedtuple

import shapefile
from tqdm import tqdm

TempShape = namedtuple("Shape", ("bbox", "parts", "points", "shapeType", "shapeTypeName"))


def generic_geospatial_reader(file, encoding='ISO-8859-1'):
    if _is_shp(file):
        return generic_esri_reader(file, encoding)
    elif _is_csv(file):
        return generic_csv_reader(file, encoding)
    else:
        raise TypeError(f"File {file} is not in the shapefile form or the csv form")


def generic_esri_reader(shape_file, encoding='ISO-8859-1'):
    """Reads and parses the shape file into a more usable format"""
    print(f'Reading Shapefile : {os.path.basename(shape_file)}')
    logging.info(f'Reading Shapefile : {shape_file}')
    file = []
    with shapefile.Reader(shape_file, encoding=encoding) as sf:
        shapes, fields, records = sf.shapes(), sf.fields, sf.records()
        # Takes the field names, [1:] drops the deletion flag field, and makes everything lower case
        heading = [h.lower() for h in list(zip(*fields)).pop(0)[1:]]
        for record, shape in zip(tqdm(records, desc=f"Processing Shape File : {os.path.basename(shape_file)}"),
                                 shapes):
            item = dict(zip(heading, list(record)))
            item['shape'] = shape
            file.append(item)
    return file


def generic_csv_reader(csv_file, encoding='ISO-8859-1'):
    """Reads and parses the csv file into a more usable format.  Needs either x/y or lon/lat columns."""
    print(f'Reading file {csv_file}')
    logging.debug(f'Reading file: {csv_file}')
    file = []
    with open(csv_file, encoding=encoding) as csvfile:
        reader = csv.DictReader(csvfile)
        for entry in reader:
            entry = {k.lower(): to_numeric(v) for k, v in entry.items()}
            if 'x' in entry:
                x, y = entry['x'], entry['y']
            elif 'lon' in entry:
                x, y = entry['lon'], entry['lat']
            else:
                file.append(entry)
                continue
            entry["shape"] = TempShape([x, y, x, y], [], [(x, y)], 1, "POINT")
            entry['coordinate'] = entry['location'] = entry['point'] = (x, y)
            file.append(entry)
    return file


def to_numeric(value):
    """
    Attempts to convert :param value: to a int or float, if applicable.
    :return: value as type int or type float
    """
    try:
        return int(value)
    except (TypeError, ValueError):
        pass
    try:
        return float(value)
    except (TypeError, ValueError):
        return value


def _is_csv(file):
    root, ext = os.path.splitext(file)
    return ext.replace('.', '').lower() in {"csv"}


def _is_shp(file):
    root, ext = os.path.splitext(file)
    return ext.replace('.', '').lower() in {"shp", "dbf", "shx", "prj"}

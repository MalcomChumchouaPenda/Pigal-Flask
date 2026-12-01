import os
import re
import inspect
import importlib
from pathlib import Path
from functools import partial, wraps
from abc import ABC, abstractmethod

from flask import Blueprint, render_template
from flask_restx import Namespace



class API(Namespace):

    def __init__(self, import_name):
        self.import_name = import_name
        name = self._generate_name(import_name)
        super().__init__(name, description=f"{name} Rest-Full API")

    def _generate_name(self, import_name):
        name = re.findall(r"\.([A-Za-z0-9_]+)\.resources$", import_name)[-1]
        name += "_v0"
        return name

    def model(self, model_name, *args, **kwargs):
        args = list(args)
        args.insert(0, f"{self.name}.{model_name}")
        return super().model(*args, **kwargs)



"""Make jobs/<slug>/render_colab.ipynb: python3 tools/colab_nb.py <slug>"""
import json, os, sys
job = sys.argv[1]
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
assert os.path.exists(f"{root}/jobs/{job}/story.py"), "no story.py for that job"
code = open(f"{root}/tools/colab_render.py").read().replace("__JOB__", job)
compile(code, job, "exec")
nb = {"nbformat": 4, "nbformat_minor": 0,
      "metadata": {"accelerator": "GPU", "colab": {"gpuType": "L4"}, "kernelspec": {"name": "python3", "display_name": "Python 3"}},
      "cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": code.splitlines(True)}]}
json.dump(nb, open(f"{root}/jobs/{job}/render_colab.ipynb", "w"))
print(f"https://colab.research.google.com/github/wattsupcit/Komatsu-Blender-Workshop/blob/main/jobs/{job}/render_colab.ipynb")

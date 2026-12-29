import shutil,pathlib
shutil.copy(pathlib.Path(__file__).with_name('PREDICTED.json'),'/output/PREDICTED.json')
